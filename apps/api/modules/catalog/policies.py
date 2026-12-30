from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied

from modules.catalog.models import Course, Offering, State


def authorize_write(actor: User, obj: Course | Offering, previous: Course | Offering | None) -> None:
    model = obj._meta.model_name
    operation = "change" if previous else "add"
    if not actor.is_active or not actor.is_staff or not actor.has_perm(f"catalog.{operation}_{model}"):
        raise PermissionDenied("Active staff editing permission is required.")
    if obj.state == State.PUBLISHED or (previous and previous.ever_published):
        if not actor.has_perm(f"catalog.publish_{model}"):
            raise PermissionDenied("Explicit publication permission is required.")
