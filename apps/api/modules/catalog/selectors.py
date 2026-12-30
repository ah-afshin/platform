from datetime import datetime

from django.db.models import Prefetch, QuerySet
from django.utils import timezone

from modules.catalog.models import Course, Offering, State


def public_offerings(*, at: datetime | None = None) -> QuerySet[Offering]:
    return (
        Offering.objects.filter(
            state=State.PUBLISHED,
            course__state=State.PUBLISHED,
            enrollment_deadline__gt=at if at is not None else timezone.now(),
        )
        .select_related("course")
        .order_by("starts_at", "id")
    )


def public_courses(*, at: datetime | None = None) -> QuerySet[Course]:
    eligible = public_offerings(at=at)
    return Course.objects.filter(pk__in=eligible.values("course_id")).prefetch_related(
        Prefetch("offerings", queryset=eligible, to_attr="public_offerings")
    )
