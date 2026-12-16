"""Testes das rotas de servidores do BFF."""

from unittest.mock import MagicMock, patch

import pytest
import requests
from django.test import Client, override_settings
from locus.servidores.exceptions import LocusServiceError
from locus.servidores.services import ServidoresService


def _mock_get_ok(mock_get, corpo=None):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.content = b'{"results":[]}'
    mock_resp.json.return_value = (
        corpo if corpo is not None else {"results": []}
    )
    mock_resp.text = mock_resp.content.decode()
    mock_get.return_value = mock_resp


@override_settings(LOCUS_API_URL="", LOCUS_API_KEY="")
def test_servidores_sem_url_levanta_locus_service_error():
    with pytest.raises(LocusServiceError, match="LOCUS_API_URL"):
        ServidoresService().listar("ATIVO", {"search": "x"})


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.get")
def test_servidores_status_ativo_chama_locus_servidores(mock_get):
    _mock_get_ok(mock_get)

    response = Client().get(
        "/api/v1/locus/servidores/",
        {"status": "ATIVO", "search": "candidato", "page": "1"},
    )

    assert response.status_code == 200
    assert response.json() == {"results": []}
    mock_get.assert_called_once()
    args, kwargs = mock_get.call_args
    assert args[0] == "http://locus.test/api/v1/servidores/"
    assert kwargs["params"] == {
        "status": "ATIVO",
        "search": "candidato",
        "page": "1",
    }
    assert kwargs["headers"]["X-API-Key"] == "chave"


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.get")
def test_servidores_status_vacanciado_chama_locus_servidores(mock_get):
    _mock_get_ok(mock_get)

    response = Client().get(
        "/api/v1/locus/servidores/",
        {"status": "VACANCIADO", "search": "maria"},
    )

    assert response.status_code == 200
    args, kwargs = mock_get.call_args
    assert args[0] == "http://locus.test/api/v1/servidores/"
    assert kwargs["params"] == {"status": "VACANCIADO", "search": "maria"}


def test_servidores_sem_status_retorna_400():
    response = Client().get("/api/v1/locus/servidores/", {"search": "x"})

    assert response.status_code == 400
    assert "status" in response.json()["detail"].lower()


def test_servidores_status_invalido_retorna_400():
    response = Client().get(
        "/api/v1/locus/servidores/", {"status": "AFASTADO"}
    )

    assert response.status_code == 400
    assert "ATIVO" in response.json()["detail"]


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.get")
def test_servidores_erro_http_do_locus_retorna_400(mock_get):
    mock_resp = MagicMock()
    mock_resp.status_code = 500
    mock_resp.content = b'{"detail":"erro"}'
    mock_resp.text = '{"detail":"erro"}'
    mock_get.return_value = mock_resp

    response = Client().get(
        "/api/v1/locus/servidores/", {"status": "ATIVO"}
    )

    assert response.status_code == 400


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.get")
def test_servidores_erro_de_conexao_retorna_400(mock_get):
    mock_get.side_effect = requests.ConnectionError("offline")

    response = Client().get(
        "/api/v1/locus/servidores/", {"status": "ATIVO"}
    )

    assert response.status_code == 400
