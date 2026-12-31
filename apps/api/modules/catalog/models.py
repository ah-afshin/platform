import uuid
from typing import Any

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q


class TeachingAssignment(models.Model):
    account = models.ForeignKey("accounts.Account", on_delete=models.PROTECT)
    offering = models.ForeignKey("Offering", on_delete=models.PROTECT)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["account", "offering"], name="teaching_assignment_unique")
        ]


class State(models.TextChoices):
    DRAFT = "draft", "Draft"
    PUBLISHED = "published", "Published"
    CLOSED = "closed", "Closed"
    CANCELLED = "cancelled", "Cancelled"
    COMPLETED = "completed", "Completed"


class Course(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=200)
    summary = models.TextField()
    prerequisites = models.TextField(blank=True)
    syllabus = models.TextField(blank=True)
    state = models.CharField(max_length=16, choices=State.choices, default=State.DRAFT)
    ever_published = models.BooleanField(default=False, editable=False)

    class Meta:
        permissions = [("publish_course", "Can publish and revise published courses")]
        constraints = [models.CheckConstraint(condition=Q(state__in=State.values), name="course_state_valid")]

    def clean(self) -> None:
        if self.state == State.PUBLISHED and any(
            not value.strip() for value in (self.title, self.summary, self.prerequisites, self.syllabus)
        ):
            raise ValidationError("Publication requires title, summary, prerequisites and syllabus.")

    def delete(self, *args: Any, **kwargs: Any) -> tuple[int, dict[str, int]]:
        raise ValidationError("Preserve catalog history; withdraw content instead of deleting it.")

    def __str__(self) -> str:
        return self.title


class Offering(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.PROTECT, related_name="offerings")
    instructor_label = models.CharField(max_length=200)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    enrollment_deadline = models.DateTimeField()
    capacity = models.PositiveIntegerField()
    price_irr = models.PositiveBigIntegerField()
    state = models.CharField(max_length=16, choices=State.choices, default=State.DRAFT)
    ever_published = models.BooleanField(default=False, editable=False)

    class Meta:
        permissions = [("publish_offering", "Can publish and revise published offerings")]
        ordering = ["starts_at", "id"]
        constraints = [
            models.CheckConstraint(condition=Q(capacity__gt=0), name="offering_capacity_positive"),
            models.CheckConstraint(condition=Q(price_irr__gt=0), name="offering_price_positive"),
            models.CheckConstraint(
                condition=Q(enrollment_deadline__lt=F("starts_at")), name="deadline_before_start"
            ),
            models.CheckConstraint(condition=Q(starts_at__lt=F("ends_at")), name="start_before_end"),
            models.CheckConstraint(condition=Q(state__in=State.values), name="offering_state_valid"),
        ]
        indexes = [models.Index(fields=["state", "starts_at", "id"], name="offering_public_order")]

    def clean(self) -> None:
        if self.state == State.PUBLISHED:
            if not self.instructor_label.strip():
                raise ValidationError({"instructor_label": "Publication requires an instructor label."})
            if self.course_id and self.course.state != State.PUBLISHED:
                raise ValidationError({"course": "Publish the course before its offering."})

    def delete(self, *args: Any, **kwargs: Any) -> tuple[int, dict[str, int]]:
        raise ValidationError("Preserve catalog history; withdraw content instead of deleting it.")

    def __str__(self) -> str:
        return f"{self.course} — {self.starts_at.isoformat()}"


class CatalogEvent(models.Model):
    actor = models.CharField(max_length=100)
    action = models.CharField(max_length=40)
    object_type = models.CharField(max_length=20)
    object_id = models.UUIDField()
    target_account = models.UUIDField(null=True, editable=False)
    occurred_at = models.DateTimeField(auto_now_add=True)
