from collections.abc import Callable

from django.conf import settings
from django.http import HttpRequest, HttpResponse


class PublicSessionBoundary:
    """Select separate public cookies before Django's session/auth middleware."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        public = request.path.startswith(("/auth/", "/api/v1/me/", "/api/v1/teaching/"))
        names = (settings.SESSION_COOKIE_NAME, settings.CSRF_COOKIE_NAME)
        if public:
            for name in names:
                request.COOKIES[name] = request.COOKIES.get("public_" + name, "")
        response = self.get_response(request)
        if public:
            for name in names:
                if name in response.cookies:
                    cookie = response.cookies.pop(name)
                    response.cookies["public_" + name] = cookie.value
                    for attribute, value in cookie.items():
                        response.cookies["public_" + name][attribute] = value
                    response.cookies["public_" + name]["secure"] = not settings.IDENTITY_ENABLED
                    response.cookies["public_" + name]["samesite"] = "Lax"
                    response.cookies["public_" + name]["httponly"] = True
            response["Cache-Control"] = "private, no-store"
            response["Referrer-Policy"] = "no-referrer"
        return response
