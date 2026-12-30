"""Run via manage.py shell ONLY on an explicitly authorized, seeded synthetic test project."""

import os
import uuid
from urllib.error import HTTPError
from urllib.request import urlopen

from django.contrib.auth.models import Permission, User

from modules.catalog.models import Course, State
from modules.catalog.selectors import public_offerings
from modules.catalog.services import save_content

if os.environ.get("CATALOG_TEST_ALLOW_SYNTHETIC") != "1":
    raise RuntimeError("This probe requires an explicitly disposable synthetic catalog.")

course = Course.objects.get(slug="embedded-linux", title="آموزش Embedded Linux")
offering = public_offerings().filter(course=course).first()
assert offering is not None
old_price, old_state, course_state = offering.price_irr, offering.state, course.state
actor = User.objects.create_user(username=f"probe-{uuid.uuid4()}", is_staff=True)
actor.user_permissions.add(
    *Permission.objects.filter(
        content_type__app_label="catalog",
        codename__in=["change_course", "publish_course", "change_offering", "publish_offering"],
    )
)


def page(path: str) -> str:
    try:
        response = urlopen(f"http://web:3000{path}", timeout=10)
    except HTTPError as error:
        if error.code != 404:
            raise
        response = error
    with response:
        assert "no-store" in response.headers["Cache-Control"]
        return response.read().decode("utf-8")


try:
    offering.price_irr = 987654321
    save_content(actor=actor, obj=offering)
    assert "۹۸۷٬۶۵۴٬۳۲۱ ریال" in page("/courses")
    assert "۹۸۷٬۶۵۴٬۳۲۱ ریال" in page("/courses/embedded-linux")
    offering.state = State.CLOSED
    save_content(actor=actor, obj=offering)
    assert "۹۸۷٬۶۵۴٬۳۲۱ ریال" not in page("/courses")
    assert "۹۸۷٬۶۵۴٬۳۲۱ ریال" not in page("/courses/embedded-linux")
    course.state = State.DRAFT
    save_content(actor=actor, obj=course)
    hidden = page("/courses/embedded-linux")
    assert "دوره پیدا نشد" in hidden
    assert course.title not in hidden
    print("Fresh SSR requests reflect price changes, withdrawal and concealment without cached metadata.")
finally:
    course.state = course_state
    save_content(actor=actor, obj=course)
    offering.price_irr, offering.state = old_price, old_state
    save_content(actor=actor, obj=offering)
    actor.delete()  # Only the synthetic principal created by this probe; audited history stays.
