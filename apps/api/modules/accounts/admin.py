from __future__ import annotations

from typing import Any

from django.conf import settings
from django.contrib import admin
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.db import transaction
from django.forms import ModelForm
from django.http import HttpRequest

from modules.accounts.models import Account, AccountEvent, Invitation
from modules.accounts.services import cancel_invitation, issue_invitation, set_account_status


@admin.register(Invitation)
class InvitationAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    actions = None
    fields = ("email", "expires_at", "cancelled", "accepted_at")
    readonly_fields = ("expires_at", "accepted_at")
    list_display = ("id", "expires_at", "cancelled", "accepted_at")

    def get_readonly_fields(self, request: HttpRequest, obj: Any = None) -> tuple[str, ...]:
        return self.readonly_fields + (("email",) if obj else ("cancelled",))

    def has_delete_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return False

    def save_model(self, request: HttpRequest, obj: Any, form: ModelForm[Any], change: bool) -> None:
        assert isinstance(request.user, User)
        if change:
            cancel_invitation(actor=request.user, invitation_id=str(obj.pk))
        else:
            if not settings.IDENTITY_ENABLED:
                raise ValueError("Local identity must be explicitly enabled")
            invitation, secret = issue_invitation(actor=request.user, email=obj.email)
            obj.__dict__.update(invitation.__dict__)
            link = settings.IDENTITY_ORIGIN + "/account#invite=" + secret
            transaction.on_commit(
                lambda: send_mail(
                    "دعوت به تدریس",
                    "پس از ورود با ایمیل تأییدشده، دعوت را بپذیرید: " + link,
                    "no-reply@example.test",
                    [invitation.email],
                    fail_silently=False,
                )
            )


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    actions = None
    readonly_fields = ("id", "issuer", "subject", "email", "instructor_eligible", "created_at")
    list_display = ("id", "is_active", "instructor_eligible")

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    def has_delete_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return False

    def save_model(self, request: HttpRequest, obj: Any, form: ModelForm[Any], change: bool) -> None:
        assert isinstance(request.user, User)
        saved = set_account_status(actor=request.user, account_id=obj.pk, is_active=obj.is_active)
        obj.__dict__.update(saved.__dict__)


@admin.register(AccountEvent)
class EventAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    actions = None
    list_display = ("actor", "action", "object_id", "outcome", "occurred_at")

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    def has_change_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return False

    def has_delete_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return False
