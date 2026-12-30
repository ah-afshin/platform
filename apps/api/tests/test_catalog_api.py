from unittest.mock import patch

import pytest
from django.contrib.auth.models import User
from django.db import OperationalError
from django.test import Client
from django.utils import timezone

from modules.catalog.models import Course, State
from modules.catalog.services import save_content
from tests.test_catalog import course, offering, publisher  # noqa: F401

pytestmark = pytest.mark.django_db
LIST = "/api/v1/offerings/"


@pytest.mark.parametrize("state", [State.DRAFT, State.CLOSED, State.CANCELLED, State.COMPLETED])
def test_nonpublic_states(client: Client, publisher: User, course: Course, state: str) -> None:  # noqa: F811
    save_content(actor=publisher, obj=offering(course, state=state))
    assert client.get(LIST).json()["count"] == 0
    assert client.get(f"/api/v1/courses/{course.slug}/").status_code == 404


def test_empty_and_errors(client: Client) -> None:
    response = client.get(LIST)
    assert response.json() == {"count": 0, "next": None, "previous": None, "results": []}
    assert response["Cache-Control"] == "no-store"
    for method in (client.post, client.put, client.patch, client.delete):
        assert method(LIST).status_code == 405
    assert client.get(LIST, {"page": "0"}).status_code == 400
    assert client.get(LIST, {"page": "2"}).status_code == 404
    with patch("modules.catalog.api.public_offerings", side_effect=OperationalError("private")):
        error = client.get(LIST)
    assert error.status_code == 503
    assert set(error.json()) == {"code", "message", "request_id"}
    assert b"private" not in error.content


def test_visibility_and_money(client: Client, publisher: User, course: Course) -> None:  # noqa: F811
    visible = save_content(actor=publisher, obj=offering(course))
    save_content(actor=publisher, obj=offering(course, state=State.DRAFT))
    now = timezone.now()
    save_content(actor=publisher, obj=offering(course, enrollment_deadline=now))
    with patch("modules.catalog.api.timezone.now", return_value=now):
        rows = client.get(LIST).json()
        detail = client.get(f"/api/v1/courses/{course.slug}/").json()
    assert rows["count"] == 1
    assert detail["offerings"] == rows["results"]
    row = rows["results"][0]
    assert row["price_irr"] == "9007199254740993"
    assert row["currency"] == "IRR"
    assert row["starts_at"].endswith("Z") or "+00:00" in row["starts_at"]
    assert set(row) == {
        "id",
        "course_slug",
        "course_title",
        "course_summary",
        "instructor_label",
        "starts_at",
        "ends_at",
        "enrollment_deadline",
        "price_irr",
        "currency",
    }
    visible.price_irr = 12345
    save_content(actor=publisher, obj=visible)
    assert client.get(LIST).json()["results"][0]["price_irr"] == "12345"
    visible.state = State.CLOSED
    save_content(actor=publisher, obj=visible)
    assert client.get(LIST).json()["count"] == 0
    concealed = client.get(f"/api/v1/courses/{course.slug}/")
    absent = client.get("/api/v1/courses/absent/")
    assert concealed.status_code == absent.status_code == 404
    assert concealed.json()["code"] == absent.json()["code"]


def test_pagination_order_and_query_bound(client: Client, publisher: User, course: Course) -> None:  # noqa: F811
    start = offering(course).starts_at
    for _ in range(21):
        save_content(actor=publisher, obj=offering(course, starts_at=start))
    # Exactly one count and one joined result query regardless of page size.
    from django.db import connection
    from django.test.utils import CaptureQueriesContext

    with CaptureQueriesContext(connection) as queries:
        first = client.get(LIST).json()
    assert len(queries) == 2
    second = client.get(LIST, {"page": 2}).json()
    assert (first["count"], first["next"], first["previous"]) == (21, 2, None)
    assert (second["next"], second["previous"], len(second["results"])) == (None, 1, 1)
    ids = [row["id"] for row in first["results"] + second["results"]]
    assert ids == sorted(ids)
    detail = client.get(f"/api/v1/courses/{course.slug}/").json()
    assert [row["id"] for row in detail["offerings"]] == ids
    course.state = State.DRAFT
    save_content(actor=publisher, obj=course)
    assert client.get(LIST).json()["count"] == 0
    assert client.get(f"/api/v1/courses/{course.slug}/").status_code == 404
