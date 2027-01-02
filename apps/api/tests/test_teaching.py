from datetime import timedelta

import pytest
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied, ValidationError
from django.utils import timezone

from modules.accounts.models import Account, Invitation
from modules.accounts.services import accept_invitation, cancel_invitation, issue_invitation
from modules.catalog.models import Course, Offering
from modules.catalog.services import set_teaching_assignment
from tests.test_account_sessions import public_client

pytestmark = [pytest.mark.django_db, pytest.mark.usefixtures("local_identity")]


def staff() -> User:
    return User.objects.create_superuser(username="synthetic-inviter", password="test-only")


def test_invitation_is_single_use_intended_recipient_and_digest_only(
    caplog: pytest.LogCaptureFixture,
) -> None:
    client = public_client()
    account = Account.objects.get()
    invitation, secret = issue_invitation(actor=staff(), email=account.email)
    assert secret not in invitation.digest
    account.email = "wrong@example.test"
    account.save()
    with pytest.raises(PermissionDenied):
        accept_invitation(account_id=str(account.pk), secret=secret)
    assert "outcome=denied" in caplog.text
    assert secret not in caplog.text
    assert account.email not in caplog.text
    account.email = invitation.email
    account.save()
    assert client.get("/auth/invitations/accept/").status_code == 405
    accept_invitation(account_id=str(account.pk), secret=secret)
    account.refresh_from_db()
    assert account.instructor_eligible
    with pytest.raises(PermissionDenied):
        accept_invitation(account_id=str(account.pk), secret=secret)


@pytest.mark.parametrize("state", ["expired", "cancelled"])
def test_unavailable_invitation_denied(state: str) -> None:
    public_client()
    account = Account.objects.get()
    actor = staff()
    invitation, secret = issue_invitation(actor=actor, email=account.email)
    if state == "expired":
        Invitation.objects.filter(pk=invitation.pk).update(expires_at=timezone.now() - timedelta(seconds=1))
    else:
        cancel_invitation(actor=actor, invitation_id=str(invitation.pk))
    with pytest.raises(PermissionDenied):
        accept_invitation(account_id=str(account.pk), secret=secret)


def test_inactive_or_unprivileged_staff_cannot_invite() -> None:
    actor = staff()
    actor.is_active = False
    with pytest.raises(PermissionDenied):
        issue_invitation(actor=actor, email="learner@example.test")
    actor = User.objects.create_user(username="ordinary", is_staff=True)
    with pytest.raises(PermissionDenied):
        issue_invitation(actor=actor, email="learner@example.test")


def test_assignment_scope_detail_and_immediate_revocation() -> None:
    client = public_client()
    account = Account.objects.get()
    actor = staff()
    parent = Course.objects.create(slug="synthetic", title="Course")
    now = timezone.now()
    offering = Offering.objects.create(
        course=parent,
        instructor_label="Display only",
        starts_at=now + timedelta(days=2),
        ends_at=now + timedelta(days=3),
        enrollment_deadline=now + timedelta(days=1),
        capacity=5,
        price_irr=100,
    )
    assert client.get("/api/v1/teaching/").json()["results"] == []
    assert client.get(f"/api/v1/teaching/{offering.pk}/").status_code == 404
    with pytest.raises(ValidationError):
        set_teaching_assignment(actor=actor, account_id=account.pk, offering_id=offering.pk, active=True)
    _, secret = issue_invitation(actor=actor, email=account.email)
    accept_invitation(account_id=str(account.pk), secret=secret)
    set_teaching_assignment(actor=actor, account_id=account.pk, offering_id=offering.pk, active=True)
    assert len(client.get("/api/v1/teaching/").json()["results"]) == 1
    assert client.get(f"/api/v1/teaching/{offering.pk}/").status_code == 200
    assert client.get("/api/v1/me/").status_code == 200
    set_teaching_assignment(actor=actor, account_id=account.pk, offering_id=offering.pk, active=False)
    assert client.get("/api/v1/teaching/").json()["results"] == []
    assert client.get(f"/api/v1/teaching/{offering.pk}/").status_code == 404
