import logging
import time

import pytest
from django.contrib.auth.models import User
from django.contrib.sessions.backends.db import SessionStore
from django.test import Client, override_settings

from modules.accounts.logging import RedactAuthQuery
from modules.accounts.services import resolve_verified_identity

pytestmark = [pytest.mark.django_db, pytest.mark.usefixtures("local_identity")]


def public_client() -> Client:
    account = resolve_verified_identity(
        issuer="https://identity.example.test",
        subject="synthetic",
        email="learner@example.test",
        verified=True,
    )
    session = SessionStore()
    session["account_id"] = str(account.pk)
    session["identity_expires"] = int(time.time()) + 300
    session.save()
    client = Client(enforce_csrf_checks=True)
    assert session.session_key is not None
    client.cookies["public_sessionid"] = session.session_key
    return client


def test_public_identity_never_authenticates_admin() -> None:
    client = public_client()
    assert client.get("/api/v1/me/").status_code == 200
    assert client.get("/admin/").status_code == 302
    assert client.get("/auth/logout/").status_code == 405
    assert client.post("/auth/logout/").status_code == 403


def test_staff_cookie_never_authenticates_public_account() -> None:
    staff = User.objects.create_superuser(username="isolated-staff", password="synthetic-only")
    client = Client()
    client.force_login(staff)
    response = client.get("/api/v1/me/")
    assert response.status_code == 401
    assert response["Cache-Control"] == "private, no-store"
    assert client.get("/admin/").status_code == 200


@override_settings(IDENTITY_ENABLED=True)
def test_csrf_logout_invalidates_public_session() -> None:
    client = public_client()
    response = client.get("/api/v1/me/")
    assert client.post("/auth/logout/", {"csrfmiddlewaretoken": response.json()["csrf"]}).status_code == 302
    assert client.get("/api/v1/me/").status_code == 401


def test_expiry_and_suspension_deny_existing_session() -> None:
    from modules.accounts.models import Account

    client = public_client()
    Account.objects.update(is_active=False)
    assert client.get("/api/v1/me/").status_code == 401
    Account.objects.update(is_active=True)
    session = SessionStore(session_key=client.cookies["public_sessionid"].value)
    session["identity_expires"] = 0
    session.save()
    assert client.get("/api/v1/me/").status_code == 401


@override_settings(IDENTITY_ENABLED=False)
def test_callback_error_and_disabled_provider_never_succeed() -> None:
    client = Client()
    assert client.get("/auth/login/").status_code == 503
    assert client.get("/auth/callback/?code=synthetic&state=invalid").status_code == 401
    assert client.get("/api/v1/me/").status_code == 401


def test_disabling_identity_denies_preexisting_public_session() -> None:
    client = public_client()
    assert client.get("/api/v1/me/").status_code == 200
    with override_settings(IDENTITY_ENABLED=False):
        assert client.get("/api/v1/me/").status_code == 401


@override_settings(CSRF_TRUSTED_ORIGINS=["http://localhost:3033"])
def test_csrf_origin_allowlist_ignores_forged_forwarded_host() -> None:
    client = public_client()
    token = client.get("/api/v1/me/").json()["csrf"]
    assert (
        client.post(
            "/auth/logout/", {"csrfmiddlewaretoken": token}, HTTP_ORIGIN="http://evil.example.test"
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/auth/logout/",
            {"csrfmiddlewaretoken": token},
            HTTP_ORIGIN="http://localhost:3033",
            HTTP_X_FORWARDED_HOST="evil.example.test",
        ).status_code
        == 302
    )


def test_callback_query_is_redacted_from_development_logs() -> None:
    record = logging.LogRecord(
        "django.server",
        logging.INFO,
        "",
        0,
        '"GET %s HTTP/1.1"',
        ("/auth/callback/?code=secret&state=secret",),
        None,
    )
    assert RedactAuthQuery().filter(record)
    assert "secret" not in record.getMessage()
