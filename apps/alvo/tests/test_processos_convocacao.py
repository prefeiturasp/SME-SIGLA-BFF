"""Testes das rotas de processos de convocação do BFF."""

import json
import re
from unittest.mock import MagicMock, patch

import pytest
import requests
from alvo.processos_convocacao.views import ProcessosConvocacaoViewSet
from django.test import Client, override_settings
from drf_spectacular.generators import SchemaGenerator

URL_LISTA = "/api/v1/alvo/processos-convocacao/processos-convocacao/"
URL_FILTROS = f"{URL_LISTA}filtros/"
URL_MS_LISTA = "http://convocacao.test/api/v1/processos-convocacao/"
URL_MS_FILTROS = f"{URL_MS_LISTA}filtros/"
PATCH_GET = "alvo.services.http_client.get"
PATCH_SERVICE = "alvo.processos_convocacao.views.ProcessosConvocacaoService"
UUID_PROCESSO = "3f1c2a9e-8b7d-4c6e-9f10-2a3b4c5d6e7f"

PAGINA = {
    "links": {"next": None, "previous": None},
    "count": 1,
    "page": 1,
    "page_size": 10,
    "results": [{"uuid": UUID_PROCESSO, "descricao": "Convocação 1"}],
}
FILTROS = {
    "concursos": [{"value": "c1", "label": "Concurso 1"}],
    "cargos": [{"value": "g1", "label": "Professor"}],
    "tipos_escolha": [{"value": "PRESENCIAL", "label": "Presencial"}],
}

CONVOCACAO = override_settings(
    PROCESSOS_CONVOCACAO_API_URL="http://convocacao.test",
    PROCESSOS_CONVOCACAO_API_KEY="chave-convocacao",
)
SEM_CONVOCACAO = override_settings(
    PROCESSOS_CONVOCACAO_API_URL="", PROCESSOS_CONVOCACAO_API_KEY=""
)


def _mock_resp(mock_http, *, status_code=200, corpo=None):
    mock_resp = MagicMock()
    mock_resp.status_code = status_code
    mock_resp.content = json.dumps(corpo).encode()
    mock_resp.json.return_value = corpo
    mock_resp.text = json.dumps(corpo)
    mock_http.return_value = mock_resp
    return mock_resp


@CONVOCACAO
@patch(PATCH_GET)
def test_listagem_repassa_params_e_devolve_corpo_do_ms(mock_get):
    _mock_resp(mock_get, corpo=PAGINA)

    response = Client().get(
        URL_LISTA,
        {
            "page": "1",
            "page_size": "10",
            "status": "EM_ANDAMENTO",
            "concurso_uuid": "c1",
        },
    )

    assert response.status_code == 200
    assert response.json() == PAGINA
    args, kwargs = mock_get.call_args
    assert args[0] == URL_MS_LISTA
    assert kwargs["params"] == {
        "page": "1",
        "page_size": "10",
        "status": "EM_ANDAMENTO",
        "concurso_uuid": "c1",
    }
    assert kwargs["headers"]["X-API-Key"] == "chave-convocacao"


@CONVOCACAO
@patch(PATCH_GET)
def test_listagem_formato_select_devolve_lista_do_ms(mock_get):
    opcoes = [{"value": UUID_PROCESSO, "label": "Convocação 1"}]
    _mock_resp(mock_get, corpo=opcoes)

    response = Client().get(URL_LISTA, {"formato": "select"})

    assert response.status_code == 200
    assert response.json() == opcoes


@CONVOCACAO
@patch(PATCH_GET)
def test_filtros_chama_ms_e_devolve_corpo(mock_get):
    _mock_resp(mock_get, corpo=FILTROS)

    response = Client().get(URL_FILTROS)

    assert response.status_code == 200
    assert response.json() == FILTROS
    args, kwargs = mock_get.call_args
    assert args[0] == URL_MS_FILTROS
    assert kwargs["headers"]["X-API-Key"] == "chave-convocacao"


@CONVOCACAO
@pytest.mark.parametrize(
    "url", [URL_LISTA, URL_FILTROS], ids=["lista", "filtros"]
)
@pytest.mark.parametrize(
    "status_code,corpo",
    [
        (400, {"status": ["Faça uma escolha válida."]}),
        (
            403,
            {"detail": "As credenciais de autenticação não foram fornecidas."},
        ),
        (404, {"detail": "Página inválida."}),
    ],
    ids=["validacao", "proibido", "pagina_invalida"],
)
@patch(PATCH_GET)
def test_repassa_status_e_corpo_de_erro_do_ms(
    mock_get, status_code, corpo, url
):
    _mock_resp(mock_get, status_code=status_code, corpo=corpo)

    response = Client().get(url)

    assert response.status_code == status_code
    assert response.json() == corpo


@CONVOCACAO
@pytest.mark.parametrize(
    "url,detail",
    [
        (URL_LISTA, "Erro ao listar processos de convocação"),
        (URL_FILTROS, "Erro ao listar filtros de processos de convocação"),
    ],
    ids=["lista", "filtros"],
)
@pytest.mark.parametrize(
    "excecao",
    [
        requests.ConnectionError("offline"),
        requests.Timeout("timeout"),
        RuntimeError("boom"),
    ],
    ids=["conexao", "timeout", "runtime"],
)
@patch(PATCH_GET)
def test_falha_de_integracao_retorna_400(mock_get, excecao, url, detail):
    mock_get.side_effect = excecao

    response = Client().get(url)

    assert response.status_code == 400
    assert response.json() == {"detail": f"{detail} no MS-ProcessosConvocacao"}


@SEM_CONVOCACAO
@pytest.mark.parametrize(
    "url", [URL_LISTA, URL_FILTROS], ids=["lista", "filtros"]
)
def test_sem_url_do_ms_retorna_400(url):
    response = Client().get(url)

    assert response.status_code == 400
    assert "MS-ProcessosConvocacao" in response.json()["detail"]


@CONVOCACAO
@pytest.mark.parametrize(
    "url,metodo,detail",
    [
        (
            URL_LISTA,
            "listar",
            "Erro inesperado ao listar processos de convocação.",
        ),
        (
            URL_FILTROS,
            "listar_filtros",
            "Erro inesperado ao listar filtros de processos de convocação.",
        ),
    ],
    ids=["lista", "filtros"],
)
def test_excecao_generica_na_view_retorna_400(url, metodo, detail):
    with patch(f"{PATCH_SERVICE}.{metodo}") as mock_metodo:
        mock_metodo.side_effect = ValueError("falha interna")
        response = Client().get(url)

    assert response.status_code == 400
    assert response.json() == {"detail": detail}


@pytest.mark.parametrize(
    "valor,casa",
    [
        (UUID_PROCESSO, True),
        (UUID_PROCESSO.upper(), True),
        ("1234567", False),
        ("filtros", False),
    ],
    ids=["uuid", "uuid_maiusculo", "rf", "texto"],
)
def test_lookup_aceita_somente_uuid(valor, casa):
    viewset = ProcessosConvocacaoViewSet

    assert viewset.lookup_field == "uuid"
    assert bool(re.fullmatch(viewset.lookup_value_regex, valor)) is casa


def test_schema_documenta_listagem_e_filtros():
    schema = SchemaGenerator().get_schema(request=None, public=True)

    lista = schema["paths"][URL_LISTA]["get"]
    filtros = schema["paths"][URL_FILTROS]["get"]
    assert lista["operationId"] == "alvo_processos_convocacao_listar"
    assert filtros["operationId"] == "alvo_processos_convocacao_filtros"
    assert lista["tags"] == ["Processos de convocação"]
    assert filtros["tags"] == ["Processos de convocação"]
    nomes = {parametro["name"] for parametro in lista["parameters"]}
    assert {"page", "page_size"} <= nomes
    assert "X-Correlation-ID" not in nomes
