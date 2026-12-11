"""Testes das rotas de servidores do BFF."""

from unittest.mock import MagicMock, patch

from django.test import Client, override_settings


@override_settings(LOCUS_API_URL="", LOCUS_API_KEY="")
def test_servidores_ativos_sem_url_retorna_503():
    response = Client().get("/api/v1/locus/servidores-ativos/")

    assert response.status_code == 503
    assert "LOCUS_API_URL" in response.json()["detail"]


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.clients.requests.get")
def test_servidores_ativos_repassa_query_params(mock_get):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.content = b'{"results":[]}'
    mock_resp.json.return_value = {"results": []}
    mock_get.return_value = mock_resp

    response = Client().get(
        "/api/v1/locus/servidores-ativos/", {"dre": "1", "page": "2"}
    )

    assert response.status_code == 200
    assert response.json() == {"results": []}
    mock_get.assert_called_once()
    args, kwargs = mock_get.call_args
    assert args[0] == "http://locus.test/api/v1/servidores-ativos/"
    assert kwargs["params"] == {"dre": "1", "page": "2"}
    assert kwargs["headers"]["X-API-Key"] == "chave"


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.clients.requests.get")
def test_servidores_vacanciados_get(mock_get):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.content = b"{}"
    mock_resp.json.return_value = {}
    mock_get.return_value = mock_resp

    response = Client().get(
        "/api/v1/locus/servidores-vacanciados/", {"rf": "123"}
    )

    assert response.status_code == 200
    args, kwargs = mock_get.call_args
    assert args[0] == "http://locus.test/api/v1/servidores-vacanciados/"
    assert kwargs["params"] == {"rf": "123"}
