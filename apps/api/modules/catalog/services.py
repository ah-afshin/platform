from typing import TypeVar
from uuid import UUID

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import transaction

from modules.accounts.interfaces import authorize_staff, instructor_eligible
from modules.catalog.models import CatalogEvent, Course, Offering, State, TeachingAssignment
from modules.catalog.policies import authorize_write

CatalogObject = TypeVar("CatalogObject", Course, Offering)


@transaction.atomic
def set_teaching_assignment(
    *, actor: User, account_id: UUID, offering_id: UUID, active: bool
) -> TeachingAssignment:
    authorize_staff(actor, "catalog.change_teachingassignment", target=str(offering_id))
    offering = Offering.objects.select_for_update().get(pk=offering_id)
    if active and not instructor_eligible(account_id):
        raise ValidationError("Active eligible instructor required.")
    assignment, _ = TeachingAssignment.objects.update_or_create(
        account_id=account_id, offering=offering, defaults={"is_active": active}
    )
    CatalogEvent.objects.create(
        actor=f"staff:{actor.pk}",
        action="assign" if active else "revoke_assignment",
        object_type="offering",
        object_id=offering.pk,
        target_account=account_id,
    )
    return assignment


@transaction.atomic
def save_content(*, actor: User, obj: CatalogObject) -> CatalogObject:
    previous = type(obj).objects.select_for_update().filter(pk=obj.pk).first()
    authorize_write(actor, obj, previous)
    if previous:
        if isinstance(obj, Course) and isinstance(previous, Course) and obj.slug != previous.slug:
            raise ValidationError({"slug": "The public URL is stable after creation."})
        if (
            isinstance(obj, Offering)
            and isinstance(previous, Offering)
            and obj.course_id != previous.course_id
        ):
            raise ValidationError({"course": "An offering cannot move to a different course."})
    if isinstance(obj, Offering):
        # Serialize publication with concurrent parent withdrawal.
        obj.course = Course.objects.select_for_update().get(pk=obj.course_id)
    obj.ever_published = bool(previous and previous.ever_published) or obj.state == State.PUBLISHED
    obj.full_clean()
    obj.save()
    CatalogEvent.objects.create(
        actor=f"staff:{actor.pk}",
        action="publish" if obj.state == State.PUBLISHED else "save",
        object_type=str(obj._meta.model_name),
        object_id=obj.pk,
    )
    return obj
