from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from queue import Queue
from threading import Event
from time import monotonic

import pytest
from django import forms
from django.contrib import admin
from django.contrib.auth.models import Permission, User
from django.core.exceptions import PermissionDenied
from django.db import connection, connections, transaction
from django.test import RequestFactory
from django.utils import timezone

from modules.accounts.admin import AccountAdmin
from modules.accounts.models import Account, AccountEvent, Invitation
from modules.accounts.services import (
    accept_invitation,
    issue_invitation,
    resolve_verified_identity,
    set_account_status,
)

pytestmark = pytest.mark.django_db(transaction=True)


class StatusForm(forms.ModelForm):  # type: ignore[type-arg]
    class Meta:
        model = Account
        fields = ["is_active"]


def test_admin_status_save_preserves_new_verified_contact_and_eligibility() -> None:
    actor = User.objects.create_superuser(username="synthetic-review-admin", password="test-only")
    account = resolve_verified_identity(
        issuer="https://id.example.test", subject="status-race", email="old@example.test", verified=True
    )
    stale = Account.objects.get(pk=account.pk)
    updated = resolve_verified_identity(
        issuer=account.issuer, subject=account.subject, email="new@example.test", verified=True
    )
    _, secret = issue_invitation(actor=actor, email=updated.email)
    accept_invitation(account_id=str(account.pk), secret=secret)
    form = StatusForm({"is_active": False}, instance=stale)
    assert form.is_valid()
    obj = form.save(commit=False)
    request = RequestFactory().post("/admin/accounts/account/")
    request.user = actor
    AccountAdmin(Account, admin.site).save_model(request, obj, form, True)
    updated.refresh_from_db()
    assert updated.email == "new@example.test"
    assert updated.instructor_eligible
    assert not updated.is_active
    assert AccountEvent.objects.filter(action="account_status", object_id=account.pk).count() == 1


@pytest.mark.parametrize("authorized,active", [(False, True), (True, False)])
def test_status_service_requires_active_authorized_staff(authorized: bool, active: bool) -> None:
    actor = User.objects.create_user(username="synthetic-limited-status", is_staff=True, is_active=active)
    if authorized:
        actor.user_permissions.add(
            Permission.objects.get(content_type__app_label="accounts", codename="change_account")
        )
    account = resolve_verified_identity(
        issuer="https://id.example.test",
        subject="limited-status",
        email="limited@example.test",
        verified=True,
    )
    with pytest.raises(PermissionDenied):
        set_account_status(actor=actor, account_id=account.pk, is_active=False)
    account.refresh_from_db()
    assert account.is_active
    assert not AccountEvent.objects.filter(action="account_status").exists()


def test_status_and_audit_roll_back_together() -> None:
    actor = User.objects.create_superuser(username="synthetic-status-rollback", password="test-only")
    account = resolve_verified_identity(
        issuer="https://id.example.test",
        subject="rollback-status",
        email="rollback@example.test",
        verified=True,
    )
    with pytest.raises(RuntimeError), transaction.atomic():
        set_account_status(actor=actor, account_id=account.pk, is_active=False)
        raise RuntimeError("synthetic transaction rollback")
    account.refresh_from_db()
    assert account.is_active
    assert not AccountEvent.objects.filter(action="account_status").exists()


def test_invitation_expiry_is_rechecked_after_a_real_row_lock_wait() -> None:
    actor = User.objects.create_superuser(username="synthetic-expiry-admin", password="test-only")
    account = resolve_verified_identity(
        issuer="https://id.example.test", subject="expiry-race", email="expiry@example.test", verified=True
    )
    invitation, secret = issue_invitation(actor=actor, email=account.email)
    pid_queue: Queue[int] = Queue()

    def accept() -> str:
        connections.close_all()
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_backend_pid()")
                pid_queue.put(cursor.fetchone()[0])
            try:
                accept_invitation(account_id=str(account.pk), secret=secret)
                return "accepted"
            except PermissionDenied:
                return "denied"
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=1) as pool:
        with transaction.atomic():
            locked = Invitation.objects.select_for_update().get(pk=invitation.pk)
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_backend_pid()")
                blocker = cursor.fetchone()[0]
            future = pool.submit(accept)
            pid = pid_queue.get(timeout=5)
            limit = monotonic() + 1.2
            observed = False
            while monotonic() < limit:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_blocking_pids(%s)", [pid])
                    observed = blocker in cursor.fetchone()[0]
                if observed:
                    break
                Event().wait(0.01)
            assert observed, "Accepter never waited on the actual Invitation row lock"
            # Set expiry only after observing the wait: the old SQL cutoff is
            # definitely earlier, and PostgreSQL must re-read this committed row.
            locked.expires_at = timezone.now() + timedelta(seconds=0.2)
            locked.save(update_fields=["expires_at"])
            Event().wait(max(0, (locked.expires_at - timezone.now()).total_seconds()) + 0.05)
        assert future.result(timeout=5) == "denied"
    invitation.refresh_from_db()
    account.refresh_from_db()
    assert invitation.accepted_at is None
    assert not account.instructor_eligible
    assert not AccountEvent.objects.filter(action="accept_invitation").exists()
