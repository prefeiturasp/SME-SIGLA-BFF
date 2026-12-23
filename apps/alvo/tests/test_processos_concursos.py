"""Testes das rotas de concursos do BFF."""

import json
from unittest.mock import MagicMock, patch

import pytest
import requests
from django.test import Client, override_settings
from drf_spectacular.generators import SchemaGenerator

URL_LISTA = "/api/v1/alvo/processos-concursos/concursos/"
URL_MS_LISTA = "http://concursos.test/api/v1/concursos/"
PATCH_GET = "alvo.services.http_client.get"
PATCH_SERVICE = "alvo.processos_concursos.views.ProcessosConcursosService"
DETALHE_ERRO = "Erro ao listar concursos no MS-ProcessosConcursos"

OPCOES = [
    {
        "value": "6a1b2c3d-4e5f-4a6b-8c9d-0e1f2a3b4c5d",
        "label": "Concurso 1",
        "cargos": [],
    }
]

CONCURSOS = override_settings(
    CONCURSOS_API_URL="http://concursos.test",
    CONCURSOS_API_KEY="chave-concursos",
)
SEM_CONCURSOS = override_settings(CONCURSOS_API_URL="", CONCURSOS_API_KEY="")


def _mock_resp(mock_http, *, status_code=200, corpo=None):
    mock_resp = MagicMock()
    mock_resp.status_code = status_code
    mock_resp.content = json.dumps(corpo).encode()
    mock_resp.json.return_value = corpo
    mock_resp.text = json.dumps(corpo)
    mock_http.return_value = mock_resp
    return mock_resp


@CONCURSOS
@patch(PATCH_GET)
def test_listagem_repassa_filtros_da_tela_e_devolve_corpo_do_ms(mock_get):
    _mock_resp(mock_get, corpo=OPCOES)
    params = {
        "formato": "select",
        "status": "ATIVO",
        "situacao__in": "EM_ANDAMENTO,COMPLETO",
    }

    response = Client().get(URL_LISTA, params)

    assert response.status_code == 200
    assert response.json() == OPCOES
    args, kwargs = mock_get.call_args
    assert args[0] == URL_MS_LISTA
    assert kwargs["params"] == params
    assert kwargs["headers"]["X-API-Key"] == "chave-concursos"


@CONCURSOS
@pytest.mark.parametrize(
    "status_code,corpo",
    [
        (401, {"detail": "Token inválido."}),
        (404, {"detail": "Página inválida."}),
        (500, {"detail": "Erro interno."}),
    ],
    ids=["nao_autenticado", "pagina_invalida", "erro"],
)
@patch(PATCH_GET)
def test_repassa_status_e_corpo_de_erro_do_ms(mock_get, status_code, corpo):
    _mock_resp(mock_get, status_code=status_code, corpo=corpo)

    response = Client().get(URL_LISTA)

    assert response.status_code == status_code
    assert response.json() == corpo


@CONCURSOS
@patch(PATCH_GET)
def test_falha_de_conexao_retorna_400(mock_get):
    mock_get.side_effect = requests.ConnectionError("offline")

    response = Client().get(URL_LISTA)

    assert response.status_code == 400
    assert response.json() == {"detail": DETALHE_ERRO}


@SEM_CONCURSOS
def test_sem_url_do_ms_retorna_400():
    response = Client().get(URL_LISTA)

    assert response.status_code == 400
    assert response.json() == {"detail": DETALHE_ERRO}


@CONCURSOS
def test_excecao_generica_retorna_400():
    with patch(f"{PATCH_SERVICE}.listar") as mock_listar:
        mock_listar.side_effect = ValueError("falha interna")
        response = Client().get(URL_LISTA)

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Erro inesperado ao listar concursos."
    }


def test_schema_documenta_a_listagem():
    schema = SchemaGenerator().get_schema(request=None, public=True)

    lista = schema["paths"][URL_LISTA]["get"]

    assert lista["operationId"] == "alvo_processos_concursos_listar"
    assert lista["tags"] == ["Concursos"]
    nomes = {parametro["name"] for parametro in lista["parameters"]}
    assert {"formato", "status", "situacao__in"} <= nomes
