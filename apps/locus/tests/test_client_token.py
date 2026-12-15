"""Testes do repasse do JWT do usuário ao LOCUS."""

from unittest.mock import MagicMock, patch

from django.test import Client, override_settings
from locus.clients import LocusClient
from locus.token_usuario import (
    definir_autorizacao_usuario,
    obter_autorizacao_usuario,
    restaurar_autorizacao_usuario,
)
from rest_framework_simplejwt.tokens import AccessToken

CHAVE_JWT_TESTE = "chave-jwt-teste-bff-com-32-chars!!"
SIMPLE_JWT_TESTE = {
    "SIGNING_KEY": CHAVE_JWT_TESTE,
    "ALGORITHM": "HS256",
    "AUTH_HEADER_TYPES": ("Bearer",),
}


def _bearer_valido() -> str:
    token = AccessToken()
    token["user_id"] = 1
    return f"Bearer {token}"


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.clients.requests.get")
def test_client_inclui_jwt_e_api_key_quando_ha_autorizacao(mock_get):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.content = b"{}"
    mock_resp.json.return_value = {}
    mock_get.return_value = mock_resp

    token = definir_autorizacao_usuario("Bearer jwt-do-usuario")
    try:
        LocusClient().get("/api/v1/servidores-ativos/")
    finally:
        restaurar_autorizacao_usuario(token)

    headers = mock_get.call_args.kwargs["headers"]
    assert headers["X-API-Key"] == "chave"
    assert headers["Authorization"] == "Bearer jwt-do-usuario"


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.clients.requests.get")
def test_client_so_envia_api_key_sem_autorizacao(mock_get):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.content = b"{}"
    mock_resp.json.return_value = {}
    mock_get.return_value = mock_resp

    assert obter_autorizacao_usuario() is None
    LocusClient().get("/api/v1/servidores-ativos/")

    headers = mock_get.call_args.kwargs["headers"]
    assert headers["X-API-Key"] == "chave"
    assert "Authorization" not in headers


@override_settings(
    LOCUS_API_URL="http://locus.test",
    LOCUS_API_KEY="chave",
    SIMPLE_JWT=SIMPLE_JWT_TESTE,
)
@patch("locus.clients.requests.get")
def test_rota_repassa_authorization_bearer_ao_locus(mock_get):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.content = b'{"results":[]}'
    mock_resp.json.return_value = {"results": []}
    mock_get.return_value = mock_resp

    autorizacao = _bearer_valido()
    response = Client().get(
        "/api/v1/locus/servidores-ativos/",
        HTTP_AUTHORIZATION=autorizacao,
    )

    assert response.status_code == 200
    headers = mock_get.call_args.kwargs["headers"]
    assert headers["Authorization"] == autorizacao
    assert headers["X-API-Key"] == "chave"


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.clients.requests.get")
def test_rota_ignora_authorization_que_nao_e_bearer(mock_get):
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.content = b"{}"
    mock_resp.json.return_value = {}
    mock_get.return_value = mock_resp

    response = Client().get(
        "/api/v1/locus/servidores-ativos/",
        HTTP_AUTHORIZATION="Basic abc123",
    )

    assert response.status_code == 200
    headers = mock_get.call_args.kwargs["headers"]
    assert "Authorization" not in headers
    assert headers["X-API-Key"] == "chave"
