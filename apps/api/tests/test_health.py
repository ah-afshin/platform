from unittest.mock import patch

import pytest
from django.db import OperationalError
from django.test import Client


def test_liveness_does_not_open_database(client: Client) -> None:
    with patch("config.health.connection.cursor", side_effect=AssertionError):
        response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert response.headers["Cache-Control"] == "no-store"


@pytest.mark.django_db
def test_readiness_queries_postgresql(client: Client) -> None:
    response = client.get("/health/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_readiness_hides_connection_details(client: Client) -> None:
    with patch("config.health.connection.cursor", side_effect=OperationalError("private connection detail")):
        response = client.get("/health/ready")
    assert response.status_code == 503
    assert response.json()["code"] == "database_unavailable"
    assert b"private connection detail" not in response.content
    assert response.headers["Cache-Control"] == "no-store"
