from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.db import connections

from modules.accounts.models import Account, AccountEvent
from modules.accounts.services import accept_invitation, issue_invitation, resolve_verified_identity

pytestmark = pytest.mark.django_db(transaction=True)


def test_concurrent_first_login_has_one_domain_identity() -> None:
    barrier = Barrier(2)

    def login() -> str:
        connections.close_all()
        try:
            barrier.wait(timeout=5)
            return str(
                resolve_verified_identity(
                    issuer="https://identity.example.test",
                    subject="concurrent",
                    email="same@example.test",
                    verified=True,
                ).pk
            )
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        ids = list(pool.map(lambda _: login(), range(2)))
    assert len(set(ids)) == 1
    assert Account.objects.count() == 1
    assert User.objects.count() == 0


def test_concurrent_acceptance_consumes_invitation_once() -> None:
    account = resolve_verified_identity(
        issuer="https://identity.example.test", subject="recipient", email="same@example.test", verified=True
    )
    actor = User.objects.create_superuser(username="synthetic-concurrency-staff", password="test-only")
    _, secret = issue_invitation(actor=actor, email=account.email)
    barrier = Barrier(2)

    def accept() -> str:
        connections.close_all()
        try:
            barrier.wait(timeout=5)
            try:
                accept_invitation(account_id=str(account.pk), secret=secret)
                return "accepted"
            except PermissionDenied:
                return "denied"
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: accept(), range(2)))
    assert sorted(results) == ["accepted", "denied"]
    assert AccountEvent.objects.filter(action="accept_invitation").count() == 1
