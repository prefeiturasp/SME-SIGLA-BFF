"""Testes do health check."""

from django.test import Client


def test_health_retorna_200():
    response = Client().get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
