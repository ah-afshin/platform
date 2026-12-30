from datetime import timedelta
from typing import Any
from unittest.mock import patch

import pytest
from django.contrib.auth.models import Permission, User
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import Client
from django.utils import timezone

from modules.catalog.models import CatalogEvent, Course, Offering, State
from modules.catalog.selectors import public_courses, public_offerings
from modules.catalog.services import save_content

pytestmark = pytest.mark.django_db


@pytest.fixture
def publisher() -> User:
    return User.objects.create_superuser(username="synthetic-publisher", password="test-only")


@pytest.fixture
def course(publisher: User) -> Course:
    return save_content(
        actor=publisher,
        obj=Course(
            slug="test-linux",
            title="Embedded Linux",
            summary="ARM summary",
            prerequisites="C",
            syllabus="/dev/ttyUSB0",
            state=State.PUBLISHED,
        ),
    )


def offering(course: Course, **changes: object) -> Offering:
    now = timezone.now()
    values: dict[str, Any] = dict(
        course=course,
        instructor_label="Synthetic instructor",
        starts_at=now + timedelta(days=10),
        ends_at=now + timedelta(days=20),
        enrollment_deadline=now + timedelta(days=5),
        capacity=10,
        price_irr=9007199254740993,
        state=State.PUBLISHED,
    )
    values.update(changes)
    return Offering(**values)


@pytest.mark.parametrize("field,value", [("capacity", 0), ("price_irr", 0), ("state", "unknown")])
def test_database_constraints(course: Course, field: str, value: object) -> None:
    obj = offering(course, **{field: value})
    with pytest.raises(IntegrityError), transaction.atomic():
        obj.save()


@pytest.mark.parametrize("field", ["starts_at", "enrollment_deadline"])
def test_database_time_constraints(course: Course, field: str) -> None:
    obj = offering(course)
    setattr(obj, field, obj.ends_at)
    with pytest.raises(IntegrityError), transaction.atomic():
        obj.save()


def test_shared_validation_audit_and_stability(publisher: User, course: Course) -> None:
    obj = save_content(actor=publisher, obj=offering(course))
    assert CatalogEvent.objects.filter(object_id=obj.pk, actor=f"staff:{publisher.pk}").exists()
    obj.capacity = 0
    with pytest.raises(ValidationError):
        save_content(actor=publisher, obj=obj)
    assert Offering.objects.get(pk=obj.pk).capacity == 10
    course.slug = "changed"
    with pytest.raises(ValidationError):
        save_content(actor=publisher, obj=course)
    with pytest.raises(ValidationError):
        course.delete()


def test_publication_prerequisites(publisher: User, course: Course) -> None:
    course.syllabus = " "
    with pytest.raises(ValidationError):
        save_content(actor=publisher, obj=course)
    course.refresh_from_db()
    course.state = State.DRAFT
    save_content(actor=publisher, obj=course)
    with pytest.raises(ValidationError):
        save_content(actor=publisher, obj=offering(course))


def test_permission_boundary(publisher: User, course: Course) -> None:
    editor = User.objects.create_user(username="synthetic-editor", is_staff=True)
    editor.user_permissions.add(*Permission.objects.filter(codename__in=["add_course", "change_course"]))
    draft = save_content(actor=editor, obj=Course(slug="draft", title="Draft", summary="draft"))
    draft.state = State.PUBLISHED
    draft.prerequisites = draft.syllabus = "Complete"
    with pytest.raises(PermissionDenied):
        save_content(actor=editor, obj=draft)
    with pytest.raises(PermissionDenied):
        save_content(actor=editor, obj=course)
    course.state = State.DRAFT
    save_content(actor=publisher, obj=course)
    with pytest.raises(PermissionDenied):
        save_content(actor=editor, obj=course)
    editor.is_active = False
    with pytest.raises(PermissionDenied):
        save_content(actor=editor, obj=Course(slug="inactive", title="Draft", summary="draft"))


def test_visibility_boundaries(publisher: User, course: Course) -> None:
    now = timezone.now()
    visible = save_content(
        actor=publisher, obj=offering(course, enrollment_deadline=now + timedelta(seconds=1))
    )
    save_content(actor=publisher, obj=offering(course, enrollment_deadline=now))
    save_content(actor=publisher, obj=offering(course, state=State.DRAFT))
    assert list(public_offerings(at=now)) == [visible]
    assert list(public_courses(at=now)) == [course]
    assert not public_offerings(at=visible.enrollment_deadline).exists()
    course.state = State.DRAFT
    save_content(actor=publisher, obj=course)
    assert not public_courses(at=now).exists()


def test_seed_preserves_staff_edits() -> None:
    with patch("modules.catalog.management.commands.seed_catalog.timezone.now", return_value=timezone.now()):
        call_command("seed_catalog")
        count = Offering.objects.count()
        Course.objects.filter(slug="embedded-linux").update(title="Staff edit")
        call_command("seed_catalog")
    assert Offering.objects.count() == count == 4
    assert Course.objects.get(slug="embedded-linux").title == "Staff edit"
    assert public_offerings().count() == 2


def test_admin_post_permissions(client: Client, publisher: User, course: Course) -> None:
    editor = User.objects.create_user(username="admin-editor", is_staff=True)
    editor.user_permissions.add(
        *Permission.objects.filter(codename__in=["add_course", "change_course", "view_course"])
    )
    url = f"/admin/catalog/course/{course.pk}/change/"
    assert client.post(url, {}).status_code == 302
    client.force_login(editor)
    assert client.post(url, {}).status_code == 403
    assert (
        client.post(
            "/admin/catalog/course/add/",
            {
                "slug": "unauthorized-publish",
                "title": "Title",
                "summary": "Summary",
                "prerequisites": "C",
                "syllabus": "Linux",
                "state": "published",
                "_save": "Save",
            },
        ).status_code
        == 403
    )
    assert not Course.objects.filter(slug="unauthorized-publish").exists()
    client.force_login(publisher)
    assert client.get(url).status_code == 200
    assert (
        client.post(
            "/admin/catalog/course/add/",
            {
                "slug": "admin-created",
                "title": "Title",
                "summary": "Summary",
                "prerequisites": "C",
                "syllabus": "Linux",
                "state": "published",
                "_save": "Save",
            },
        ).status_code
        == 302
    )
    assert Course.objects.get(slug="admin-created").ever_published


def test_admin_offering_create_edit_and_publish(client: Client, publisher: User, course: Course) -> None:
    client.force_login(publisher)
    start = timezone.now() + timedelta(days=30)
    values = {
        "course": str(course.pk),
        "instructor_label": "Synthetic instructor",
        "capacity": "20",
        "price_irr": "12500000",
        "state": "draft",
        "_save": "Save",
    }
    for field, instant in (
        ("starts_at", start),
        ("ends_at", start + timedelta(days=10)),
        ("enrollment_deadline", start - timedelta(days=2)),
    ):
        values[f"{field}_0"] = instant.strftime("%Y-%m-%d")
        values[f"{field}_1"] = instant.strftime("%H:%M:%S")
    assert client.post("/admin/catalog/offering/add/", values).status_code == 302
    obj = Offering.objects.get(course=course)
    url = f"/admin/catalog/offering/{obj.pk}/change/"
    values.update(state="published", price_irr="18000000")
    assert client.post(url, values).status_code == 302
    obj.refresh_from_db()
    assert obj.state == State.PUBLISHED and obj.price_irr == 18000000
    assert obj.ever_published
    assert CatalogEvent.objects.filter(object_id=obj.pk).count() == 2
    values["starts_at_0"] = (start + timedelta(days=20)).strftime("%Y-%m-%d")
    assert client.post(url, values).status_code == 200
    obj.refresh_from_db()
    assert obj.starts_at.date() == start.date()
    values["starts_at_0"] = start.strftime("%Y-%m-%d")
    values["price_irr"] = "12500000"
    assert client.post("/admin/catalog/offering/add/", values).status_code == 302
    assert Offering.objects.filter(course=course, state=State.PUBLISHED).count() == 2
    assert set(Offering.objects.filter(course=course).values_list("price_irr", flat=True)) == {
        12500000,
        18000000,
    }
    assert client.post(f"/admin/catalog/offering/{obj.pk}/delete/", {}).status_code == 403
    assert (
        client.post(
            "/admin/catalog/offering/",
            {
                "action": "delete_selected",
                "_selected_action": str(obj.pk),
                "post": "yes",
            },
        ).status_code
        == 200
    )
    assert Offering.objects.filter(pk=obj.pk).exists()
    csrf_client = Client(enforce_csrf_checks=True)
    csrf_client.force_login(publisher)
    assert csrf_client.post(url, values).status_code == 403
