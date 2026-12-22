from django.db import DatabaseError, connection
from django.utils.translation import gettext
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.request import Request
from rest_framework.response import Response


@api_view(["GET"])
def live(request: Request) -> Response:
    return Response({"status": "ok"}, headers={"Cache-Control": "no-store"})


@api_view(["GET"])
def ready(request: Request) -> Response:
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except DatabaseError:
        return Response(
            {
                "code": "database_unavailable",
                "message": gettext("The database is temporarily unavailable."),
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
            headers={"Cache-Control": "no-store"},
        )
    return Response({"status": "ready"}, headers={"Cache-Control": "no-store"})
