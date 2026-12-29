"""Testes das rotas de escolha de vagas do BFF."""

from unittest.mock import patch

import pytest
import requests
from django.test import Client, override_settings
from drf_spectacular.generators import SchemaGenerator

URL_VAGAS = "/api/v1/alvo/escolha/vagas-escolas/"
URL_MS_VAGAS = "http://escolha.test/api/v1/vagas-escolas/"
PATCH_GET = "alvo.services.http_client.get"
VAGAS = {"count": 1, "total_vagas": 12, "results": [{"uuid": "v1"}]}

ESCOLHA = override_settings(
    ESCOLHAS_API_URL="http://escolha.test", ESCOLHAS_API_KEY="chave-escolha"
)


def _responder_com(mock_http, status_code, corpo):
    mock_http.return_value.status_code = status_code
    mock_http.return_value.content = b"{}"
    mock_http.return_value.json.return_value = corpo


@ESCOLHA
@patch(PATCH_GET)
def test_vagas_repassa_params_credencial_e_corpo(mock_get):
    _responder_com(mock_get, 200, VAGAS)
    params = {
        "page": "1",
        "page_size": "10",
        "processo_uuid": "p1",
        "cargo_codigo": "3310",
    }

    response = Client().get(URL_VAGAS, params)

    assert response.status_code == 200
    assert response.json() == VAGAS
    args, kwargs = mock_get.call_args
    assert args[0] == URL_MS_VAGAS
    assert kwargs["params"] == params
    assert kwargs["headers"]["X-API-Key"] == "chave-escolha"


@ESCOLHA
@pytest.mark.parametrize("status_code", [400, 403, 404, 500])
@patch(PATCH_GET)
def test_vagas_repassa_erro_do_ms(mock_get, status_code):
    _responder_com(mock_get, status_code, {"detail": "erro do MS"})

    response = Client().get(URL_VAGAS)

    assert response.status_code == status_code
    assert response.json() == {"detail": "erro do MS"}


@ESCOLHA
@patch(PATCH_GET)
def test_vagas_com_falha_de_conexao_retorna_400(mock_get):
    mock_get.side_effect = requests.ConnectionError("offline")

    response = Client().get(URL_VAGAS)

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Erro ao listar vagas das escolas no MS-Escolha"
    }


@override_settings(ESCOLHAS_API_URL="")
def test_vagas_sem_url_do_ms_retorna_400():
    response = Client().get(URL_VAGAS)

    assert response.status_code == 400
    assert "MS-Escolha" in response.json()["detail"]


def test_schema_documenta_vagas():
    schema = SchemaGenerator().get_schema(request=None, public=True)

    operacao = schema["paths"][URL_VAGAS]["get"]

    assert operacao["operationId"] == "alvo_escolha_listar_vagas_escolas"
    assert operacao["tags"] == ["Escolha de vagas"]
    nomes = {parametro["name"] for parametro in operacao["parameters"]}
    assert {"processo_uuid", "cargo_codigo"} <= nomes
