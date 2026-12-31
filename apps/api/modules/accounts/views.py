import time
from typing import Any

from authlib.integrations.django_client import OAuth
from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import DatabaseError
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.middleware.csrf import get_token, rotate_token
from django.shortcuts import redirect
from django.views.decorators.http import require_GET, require_POST

from modules.accounts.services import accept_invitation, resolve_verified_identity
from modules.accounts.session import current_account


def provider() -> Any:
    if not settings.IDENTITY_ENABLED:
        raise ValueError("Identity is disabled")
    oauth = OAuth()
    return oauth.register(
        "keycloak",
        client_id="platform-web",
        client_secret=settings.IDENTITY_CLIENT_SECRET,
        issuer=settings.IDENTITY_ISSUER,
        server_metadata_url=settings.IDENTITY_ISSUER + "/.well-known/openid-configuration",
        client_kwargs={"scope": "openid email profile", "code_challenge_method": "S256", "timeout": 5},
    )


def unavailable() -> JsonResponse:
    return JsonResponse(
        {"code": "identity_unavailable", "message": "ورود در دسترس نیست؛ دوباره تلاش کنید."}, status=503
    )


@require_GET
def login(request: HttpRequest) -> HttpResponse:
    # Fixed return target: never trust a browser-supplied next/redirect URI.
    try:
        request.session.set_expiry(1800)
        response: HttpResponse = provider().authorize_redirect(
            request, settings.IDENTITY_ORIGIN + "/auth/callback/", ui_locales="fa"
        )
        return response
    except Exception:
        # Provider exceptions may include codes or tokens. Never log their text.
        return unavailable()


@require_GET
def callback(request: HttpRequest) -> HttpResponse:
    try:
        token = provider().authorize_access_token(request)
        claims = token["userinfo"]
        if claims["iss"] != settings.IDENTITY_ISSUER:
            raise PermissionDenied
        account = resolve_verified_identity(
            issuer=claims["iss"],
            subject=claims["sub"],
            email=claims["email"],
            verified=claims.get("email_verified") is True,
        )
    except (PermissionDenied, ValidationError, KeyError, TypeError):
        return JsonResponse({"code": "invalid_identity"}, status=401)
    except DatabaseError:
        return unavailable()
    except Exception:
        return JsonResponse(
            {"code": "login_failed", "message": "ورود انجام نشد؛ دوباره وارد شوید."}, status=401
        )
    request.session.flush()
    request.session["account_id"] = str(account.pk)
    request.session["identity_expires"] = int(time.time()) + 28800
    request.session.set_expiry(1800)
    rotate_token(request)
    return redirect("/account")


@require_GET
def me(request: HttpRequest) -> JsonResponse:
    csrf = get_token(request)
    account = current_account(request)
    if account is None:
        return JsonResponse({"code": "authentication_required", "csrf": csrf}, status=401)
    request.session.set_expiry(1800)
    return JsonResponse({"id": str(account.pk), "email": account.email, "csrf": csrf})


@require_POST
def logout(request: HttpRequest) -> HttpResponse:
    request.session.flush()
    rotate_token(request)
    # Local logout always succeeds. Provider SSO remains until its session expires.
    return redirect("/account")


@require_POST
def accept(request: HttpRequest) -> JsonResponse:
    account = current_account(request)
    if account is None:
        return JsonResponse({"code": "authentication_required"}, status=401)
    try:
        accept_invitation(account_id=str(account.pk), secret=request.POST.get("secret", ""))
    except PermissionDenied:
        return JsonResponse({"code": "invitation_unavailable"}, status=403)
    return JsonResponse({"status": "accepted"})
