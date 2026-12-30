from datetime import timedelta
from typing import Any

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from modules.catalog.models import CatalogEvent, Course, Offering, State


class Command(BaseCommand):
    help = "Explicit local synthetic catalog seed. Existing rows and staff edits are never updated."

    @transaction.atomic
    def handle(self, *args: Any, **options: Any) -> None:
        course, created = Course.objects.get_or_create(
            slug="embedded-linux",
            defaults={
                "title": "آموزش Embedded Linux",
                "summary": "یادگیری عملی لینوکس نهفته و راه‌اندازی برد ARM.",
                "prerequisites": "آشنایی با زبان C و خط فرمان لینوکس",
                "syllabus": "ساخت کرنل، راه‌اندازی ARM و کار با /dev/ttyUSB0",
                "state": State.PUBLISHED,
                "ever_published": True,
            },
        )
        # Only populate offerings when creating the parent; reruns never repair or replace authored data.
        if created:
            now = timezone.now().replace(hour=20, minute=45, second=0, microsecond=0)
            for days, price, state in (
                (30, 12500000, State.PUBLISHED),
                (60, 18000000, State.PUBLISHED),
                (90, 21000000, State.DRAFT),
                (-10, 11000000, State.PUBLISHED),
            ):
                start = now + timedelta(days=days)
                offering = Offering(
                    course=course,
                    instructor_label="مدرس نمونه",
                    starts_at=start,
                    ends_at=start + timedelta(days=14),
                    enrollment_deadline=start - timedelta(days=2),
                    capacity=20,
                    price_irr=price,
                    state=state,
                    ever_published=state == State.PUBLISHED,
                )
                offering.full_clean()
                offering.save()
                CatalogEvent.objects.create(
                    actor="local:seed_catalog", action="seed", object_type="offering", object_id=offering.pk
                )
            CatalogEvent.objects.create(
                actor="local:seed_catalog", action="seed", object_type="course", object_id=course.pk
            )
        Course.objects.get_or_create(
            slug="draft-parent", defaults={"title": "پیش‌نویس خصوصی", "summary": "محتوای خصوصی"}
        )
        self.stdout.write("Synthetic catalog seed complete; existing records preserved.")
