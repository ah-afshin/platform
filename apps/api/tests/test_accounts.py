import pytest
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction

from modules.accounts.models import Account
from modules.accounts.services import resolve_verified_identity

pytestmark = pytest.mark.django_db


def resolve(
    subject: str = "one", email: str = "learner@example.test", issuer: str = "https://id.example.test"
) -> Account:
    return resolve_verified_identity(issuer=issuer, subject=subject, email=email, verified=True)


def test_identity_survives_contact_change_without_staff_creation() -> None:
    initial_staff = User.objects.count()
    account = resolve()
    assert resolve().pk == account.pk
    assert resolve(email="changed@example.test").pk == account.pk
    assert User.objects.count() == initial_staff
    account.refresh_from_db()
    assert account.email == "changed@example.test"


def test_same_email_never_links_different_subjects_or_issuers() -> None:
    assert (
        len({resolve().pk, resolve(subject="two").pk, resolve(issuer="https://other.example.test").pk}) == 3
    )


def test_unverified_and_suspended_identities_are_denied() -> None:
    with pytest.raises(PermissionDenied):
        resolve_verified_identity(
            issuer="https://id.example.test", subject="one", email="x@example.test", verified=False
        )
    assert not Account.objects.exists()
    account = resolve()
    account.is_active = False
    account.save(update_fields=["is_active"])
    with pytest.raises(PermissionDenied):
        resolve()


def test_database_enforces_unique_external_identity() -> None:
    account = resolve()
    with pytest.raises(IntegrityError), transaction.atomic():
        Account.objects.create(issuer=account.issuer, subject=account.subject, email="other@example.test")
