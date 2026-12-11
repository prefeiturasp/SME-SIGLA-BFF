"""Testes do health check."""

from importlib import reload

from django.test import Client, override_settings
from django.urls import clear_url_caches

from config import urls as urls_module


def test_health_retorna_200():
    response = Client().get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_com_prefixo_ms_path():
    with override_settings(DJANGO_ENVIRONMENT="qa", MS_PATH="/sme-sigla-bff"):
        reload(urls_module)
        clear_url_caches()
        response = Client().get("/sme-sigla-bff/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
    reload(urls_module)
    clear_url_caches()
