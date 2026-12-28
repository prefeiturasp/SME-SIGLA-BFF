"""Testes das rotas de processos de convocação do BFF."""

import json
import re
from unittest.mock import MagicMock, patch

import pytest
import requests
from alvo.processos_convocacao.views import ProcessosConvocacaoViewSet
from django.test import Client, override_settings
from drf_spectacular.generators import SchemaGenerator

URL_LISTA = "/api/v1/alvo/processos-convocacao/"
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


URL_DETALHE = f"{URL_LISTA}{UUID_PROCESSO}/"
URL_PASSO = f"{URL_DETALHE}passo/"
URL_MS_DETALHE = f"{URL_MS_LISTA}{UUID_PROCESSO}/"
URL_MS_PASSO = f"{URL_MS_DETALHE}passo/"

PROCESSO = {"uuid": UUID_PROCESSO, "descricao": "Convocação 1", "passo": 1}
NOVO_PROCESSO = {
    "concurso_uuid": "6a1b2c3d-4e5f-4a6b-8c9d-0e1f2a3b4c5d",
    "concurso_nome": "Concurso 1",
    "tipo_escolha": "NOVA_AUTORIZACAO",
    "descricao": "Convocação 1",
    "data_convocacao": "2026-12-23T10:00:00-03:00",
    "data_corte_vagas": "2026-12-20T10:00:00-03:00",
}

# nome, método HTTP, URL no BFF, URL no MS, corpo enviado, status de sucesso
OPERACOES = [
    ("detalhar", "get", URL_DETALHE, URL_MS_DETALHE, None, 200),
    ("criar", "post", URL_LISTA, URL_MS_LISTA, NOVO_PROCESSO, 201),
    (
        "atualizar",
        "patch",
        URL_DETALHE,
        URL_MS_DETALHE,
        {"descricao": "Nova descrição"},
        200,
    ),
    ("atualizar_passo", "patch", URL_PASSO, URL_MS_PASSO, {"passo": 2}, 200),
]
IDS_OPERACOES = [nome for nome, *_ in OPERACOES]
ACOES = {
    "detalhar": "consultar processo de convocação",
    "criar": "criar processo de convocação",
    "atualizar": "atualizar processo de convocação",
    "atualizar_passo": "atualizar o passo do processo de convocação",
}


def _chamar(metodo, url, corpo):
    if corpo is None:
        return getattr(Client(), metodo)(url)
    return getattr(Client(), metodo)(
        url, data=json.dumps(corpo), content_type="application/json"
    )


@CONVOCACAO
@pytest.mark.parametrize(
    "_nome,metodo,url,url_ms,corpo,status_code",
    OPERACOES,
    ids=IDS_OPERACOES,
)
def test_operacao_repassa_url_credencial_e_corpo(
    _nome, metodo, url, url_ms, corpo, status_code
):
    with patch(f"alvo.services.http_client.{metodo}") as mock_http:
        _mock_resp(mock_http, status_code=status_code, corpo=PROCESSO)
        response = _chamar(metodo, url, corpo)

    assert response.status_code == status_code
    assert response.json() == PROCESSO
    args, kwargs = mock_http.call_args
    assert args[0] == url_ms
    assert kwargs["headers"]["X-API-Key"] == "chave-convocacao"
    assert kwargs.get("json") == corpo


@CONVOCACAO
@pytest.mark.parametrize(
    "_nome,metodo,url,_url_ms,corpo,_status_code",
    OPERACOES,
    ids=IDS_OPERACOES,
)
@pytest.mark.parametrize(
    "status_erro,corpo_erro",
    [
        (400, {"descricao": ["Este campo é obrigatório."]}),
        (401, {"detail": "Token inválido."}),
        (404, {"detail": "Não encontrado."}),
    ],
    ids=["validacao", "nao_autenticado", "nao_encontrado"],
)
def test_operacao_repassa_status_e_corpo_de_erro(
    status_erro,
    corpo_erro,
    _nome,
    metodo,
    url,
    _url_ms,
    corpo,
    _status_code,
):
    with patch(f"alvo.services.http_client.{metodo}") as mock_http:
        _mock_resp(mock_http, status_code=status_erro, corpo=corpo_erro)
        response = _chamar(metodo, url, corpo)

    assert response.status_code == status_erro
    assert response.json() == corpo_erro


@CONVOCACAO
@pytest.mark.parametrize(
    "nome,metodo,url,_url_ms,corpo,_status_code",
    OPERACOES,
    ids=IDS_OPERACOES,
)
def test_operacao_com_falha_de_conexao_retorna_400(
    nome, metodo, url, _url_ms, corpo, _status_code
):
    with patch(f"alvo.services.http_client.{metodo}") as mock_http:
        mock_http.side_effect = requests.ConnectionError("offline")
        response = _chamar(metodo, url, corpo)

    assert response.status_code == 400
    assert response.json() == {
        "detail": f"Erro ao {ACOES[nome]} no MS-ProcessosConvocacao"
    }


@CONVOCACAO
@pytest.mark.parametrize(
    "nome,metodo,url,_url_ms,corpo,_status_code",
    OPERACOES,
    ids=IDS_OPERACOES,
)
def test_operacao_com_excecao_generica_retorna_400(
    nome, metodo, url, _url_ms, corpo, _status_code
):
    with patch(f"{PATCH_SERVICE}.{nome}") as mock_metodo:
        mock_metodo.side_effect = ValueError("falha interna")
        response = _chamar(metodo, url, corpo)

    assert response.status_code == 400
    assert response.json() == {"detail": f"Erro inesperado ao {ACOES[nome]}."}


@SEM_CONVOCACAO
@pytest.mark.parametrize(
    "_nome,metodo,url,_url_ms,corpo,_status_code",
    OPERACOES,
    ids=IDS_OPERACOES,
)
def test_operacao_sem_url_do_ms_retorna_400(
    _nome, metodo, url, _url_ms, corpo, _status_code
):
    response = _chamar(metodo, url, corpo)

    assert response.status_code == 400
    assert "MS-ProcessosConvocacao" in response.json()["detail"]


@CONVOCACAO
@pytest.mark.parametrize(
    "metodo,url",
    [("post", URL_LISTA), ("patch", URL_DETALHE), ("patch", URL_PASSO)],
    ids=["criar", "atualizar", "atualizar_passo"],
)
@pytest.mark.parametrize(
    "content_type,corpo,status_code",
    [
        ("application/x-www-form-urlencoded", "passo=2", 415),
        ("application/json", "{passo: 2}", 400),
    ],
    ids=["formulario", "json_invalido"],
)
def test_corpo_que_nao_e_json_valido_nao_chega_ao_ms(
    content_type, corpo, status_code, metodo, url
):
    with patch(f"alvo.services.http_client.{metodo}") as mock_http:
        response = getattr(Client(), metodo)(
            url, data=corpo, content_type=content_type
        )

    assert response.status_code == status_code
    mock_http.assert_not_called()


@CONVOCACAO
@patch(PATCH_GET)
def test_detalhe_com_identificador_que_nao_e_uuid_retorna_404(mock_get):
    response = Client().get(f"{URL_LISTA}1234567/")

    assert response.status_code == 404
    mock_get.assert_not_called()


@pytest.mark.parametrize(
    "caminho,metodo,operation_id",
    [
        (URL_LISTA, "post", "alvo_processos_convocacao_criar"),
        (
            f"{URL_LISTA}{{uuid}}/",
            "get",
            "alvo_processos_convocacao_detalhar",
        ),
        (
            f"{URL_LISTA}{{uuid}}/",
            "patch",
            "alvo_processos_convocacao_atualizar",
        ),
        (
            f"{URL_LISTA}{{uuid}}/passo/",
            "patch",
            "alvo_processos_convocacao_atualizar_passo",
        ),
    ],
    ids=IDS_OPERACOES[1:2] + IDS_OPERACOES[:1] + IDS_OPERACOES[2:],
)
def test_schema_documenta_escrita_e_detalhe(caminho, metodo, operation_id):
    schema = SchemaGenerator().get_schema(request=None, public=True)

    operacao = schema["paths"][caminho][metodo]

    assert operacao["operationId"] == operation_id
    assert operacao["tags"] == ["Processos de convocação"]
    assert ("requestBody" in operacao) is (metodo != "get")


def test_schema_da_edicao_nao_oferece_o_passo():
    schema = SchemaGenerator().get_schema(request=None, public=True)

    corpo = schema["paths"][f"{URL_LISTA}{{uuid}}/"]["patch"]["requestBody"]
    nome = corpo["content"]["application/json"]["schema"]["$ref"].split("/")[
        -1
    ]
    campos = schema["components"]["schemas"][nome]["properties"]

    assert "descricao" in campos
    assert "passo" not in campos
