import hashlib
import secrets
from datetime import timedelta
from uuid import UUID

from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.core.validators import validate_email
from django.db import transaction
from django.utils import timezone

from modules.accounts.logging import authorization_denied
from modules.accounts.models import Account, AccountEvent, Invitation


@transaction.atomic
def resolve_verified_identity(*, issuer: str, subject: str, email: str, verified: bool) -> Account:
    """Internal boundary: caller MUST first validate OIDC signature and all claims.

    This function is not an authentication mechanism and is never exposed as an API.
    Email is mutable contact data, never an identity key or a source of privileges.
    """
    if verified is not True or not issuer or not subject or len(subject) > 255:
        raise PermissionDenied("Verified identity required.")
    validate_email(email)
    account, _ = Account.objects.get_or_create(issuer=issuer, subject=subject, defaults={"email": email})
    account = Account.objects.select_for_update().get(pk=account.pk)
    if not account.is_active:
        raise PermissionDenied("Account inactive.")
    if account.email != email:
        account.email = email
        account.save(update_fields=["email"])
    return account


def authorize_staff(actor: User, permission: str, *, target: str = "new-resource") -> None:
    if not actor.is_active or not actor.is_staff or not actor.has_perm(permission):
        authorization_denied(actor=f"staff:{actor.pk}", action=permission, target=target)
        raise PermissionDenied("Active authorized staff required.")


@transaction.atomic
def set_account_status(*, actor: User, account_id: UUID, is_active: bool) -> Account:
    authorize_staff(actor, "accounts.change_account", target=str(account_id))
    account = Account.objects.select_for_update().get(pk=account_id)
    # Status edits must not persist a stale form's contact or eligibility fields.
    account.is_active = is_active
    account.save(update_fields=["is_active"])
    AccountEvent.objects.create(actor=f"staff:{actor.pk}", action="account_status", object_id=account.pk)
    return account


@transaction.atomic
def issue_invitation(*, actor: User, email: str) -> tuple[Invitation, str]:
    authorize_staff(actor, "accounts.add_invitation")
    validate_email(email)
    secret = secrets.token_urlsafe(32)
    invitation = Invitation.objects.create(
        email=email,
        digest=hashlib.sha256(secret.encode()).hexdigest(),
        expires_at=timezone.now() + timedelta(hours=72),
    )
    AccountEvent.objects.create(actor=f"staff:{actor.pk}", action="invite", object_id=invitation.pk)
    return invitation, secret


@transaction.atomic
def cancel_invitation(*, actor: User, invitation_id: str) -> None:
    authorize_staff(actor, "accounts.change_invitation", target=invitation_id)
    invitation = Invitation.objects.select_for_update().get(pk=invitation_id)
    if invitation.accepted_at:
        raise PermissionDenied("Invitation already accepted.")
    invitation.cancelled = True
    invitation.save(update_fields=["cancelled"])
    AccountEvent.objects.create(
        actor=f"staff:{actor.pk}", action="cancel_invitation", object_id=invitation.pk
    )


@transaction.atomic
def accept_invitation(*, account_id: str, secret: str) -> None:
    account = Account.objects.select_for_update().get(pk=account_id)
    invitation = (
        Invitation.objects.select_for_update()
        .filter(digest=hashlib.sha256(secret.encode()).hexdigest())
        .first()
    )
    # Lock acquisition may wait past expiry; evaluate eligibility on the fresh
    # locked row and use this same decision timestamp for accepted_at.
    now = timezone.now()
    if (
        not account.is_active
        or invitation is None
        or invitation.cancelled
        or invitation.accepted_at is not None
        or invitation.expires_at <= now
        or invitation.email != account.email
    ):
        authorization_denied(
            actor=f"account:{account.pk}",
            action="accept_invitation",
            target=str(invitation.pk) if invitation else str(account.pk),
        )
        raise PermissionDenied("Invitation unavailable.")
    invitation.accepted_at = now
    invitation.save(update_fields=["accepted_at"])
    account.instructor_eligible = True
    account.save(update_fields=["instructor_eligible"])
    AccountEvent.objects.create(
        actor=f"account:{account.pk}", action="accept_invitation", object_id=invitation.pk
    )
