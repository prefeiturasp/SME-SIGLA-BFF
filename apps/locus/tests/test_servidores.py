"""Testes das rotas de servidores do BFF."""

import json
from unittest.mock import MagicMock, patch

import pytest
import requests
from django.test import Client, override_settings
from locus.servidores.exceptions import LocusServiceError
from locus.servidores.services import ServidoresService

RF = "1234567"
URL_SERVIDORES = "/api/v1/locus/servidores/"
URL_HISTORICO = f"{URL_SERVIDORES}{RF}/historico-atualizacoes/"
URL_LOCUS_SERVIDORES = "http://locus.test/api/v1/servidores/"
URL_LOCUS_HISTORICO = f"{URL_LOCUS_SERVIDORES}{RF}/historico-atualizacoes/"
PAYLOAD_HISTORICO = {
    "motivo": "Atualização de lotação",
    "data_documento": "2026-03-10",
    "documento": "Ofício nº 123/2026",
}

LOCUS = override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
SEM_LOCUS = override_settings(LOCUS_API_URL="", LOCUS_API_KEY="")
PATCH_GET = "locus.servidores.services.http_client.get"
PATCH_POST = "locus.servidores.services.http_client.post"


def _mock_resp(mock_http, *, status_code=200, corpo=None, content=None):
    mock_resp = MagicMock()
    mock_resp.status_code = status_code
    if corpo is None:
        corpo = {"results": []}
    if content is None:
        content = json.dumps(corpo).encode()
    mock_resp.content = content
    mock_resp.json.return_value = corpo
    mock_resp.text = (
        content.decode() if isinstance(content, bytes) else str(content)
    )
    mock_http.return_value = mock_resp
    return mock_resp


def _get_servidores(**params):
    return Client().get(URL_SERVIDORES, params)


def _get_historico():
    return Client().get(URL_HISTORICO)


def _post_historico(payload=None):
    return Client().post(
        URL_HISTORICO,
        data=json.dumps(payload or PAYLOAD_HISTORICO),
        content_type="application/json",
    )


def _aplicar_erro(mock_http, tipo: str, status_code: int = 500) -> None:
    if tipo == "http":
        _mock_resp(mock_http, status_code=status_code, corpo={"detail": "erro"})
    elif tipo == "conn":
        mock_http.side_effect = requests.ConnectionError("offline")
    elif tipo == "timeout":
        mock_http.side_effect = requests.Timeout("timeout")
    else:
        mock_http.side_effect = RuntimeError("boom")


# ---------------------------------------------------------------------------
# Service — validação de URL e parsing
# ---------------------------------------------------------------------------


@SEM_LOCUS
@pytest.mark.parametrize(
    "acao",
    [
        lambda: ServidoresService().listar("ATIVO", {"search": "x"}),
        lambda: ServidoresService().listar_historico_atualizacoes(RF),
        lambda: ServidoresService().criar_historico_atualizacao(
            RF, PAYLOAD_HISTORICO
        ),
    ],
    ids=["listar", "listar_historico", "criar_historico"],
)
def test_service_sem_url_levanta_erro(acao):
    with pytest.raises(LocusServiceError, match="LOCUS_API_URL"):
        acao()


@LOCUS
@pytest.mark.parametrize(
    "acao,patch_path,corpo,content,esperado",
    [
        (
            lambda svc: svc.listar("ATIVO", {"status": "ATIVO"}),
            PATCH_GET,
            {},
            b"",
            {},
        ),
        (
            lambda svc: svc.listar("ATIVO", {"status": "ATIVO"}),
            PATCH_GET,
            ["item"],
            b'["item"]',
            {},
        ),
        (
            lambda svc: svc.listar_historico_atualizacoes(RF),
            PATCH_GET,
            [],
            b"",
            [],
        ),
        (
            lambda svc: svc.criar_historico_atualizacao(RF, PAYLOAD_HISTORICO),
            PATCH_POST,
            {},
            b"",
            {},
        ),
        (
            lambda svc: svc.criar_historico_atualizacao(RF, PAYLOAD_HISTORICO),
            PATCH_POST,
            ["x"],
            b'["x"]',
            {},
        ),
    ],
    ids=[
        "listar_vazio",
        "listar_nao_dict",
        "historico_vazio",
        "criar_vazio",
        "criar_nao_dict",
    ],
)
def test_service_resposta_default(acao, patch_path, corpo, content, esperado):
    with patch(patch_path) as mock_http:
        _mock_resp(mock_http, status_code=201, corpo=corpo, content=content)
        assert acao(ServidoresService()) == esperado


@LOCUS
@patch(PATCH_GET)
def test_servidores_params_multivalor(mock_get):
    _mock_resp(mock_get)
    params = MagicMock()
    params.lists.return_value = [
        ("status", ["ATIVO"]),
        ("cargo", ["A", "B"]),
    ]

    ServidoresService().listar("ATIVO", params)

    _, kwargs = mock_get.call_args
    assert kwargs["params"] == {"status": "ATIVO", "cargo": ["A", "B"]}


@override_settings(LOCUS_API_URL="http://locus.test/", LOCUS_API_KEY="chave")
@patch(PATCH_GET)
def test_servidores_base_url_com_barra_final(mock_get):
    _mock_resp(mock_get)

    ServidoresService().listar("ATIVO", {"status": "ATIVO"})

    args, _ = mock_get.call_args
    assert args[0] == URL_LOCUS_SERVIDORES


# ---------------------------------------------------------------------------
# Views — validação e listagem
# ---------------------------------------------------------------------------


def test_servidores_sem_status_retorna_400():
    response = _get_servidores(search="x")
    assert response.status_code == 400
    assert "status" in response.json()["detail"].lower()


def test_servidores_status_invalido_retorna_400():
    response = _get_servidores(status="AFASTADO")
    assert response.status_code == 400
    assert "ATIVO" in response.json()["detail"]


@LOCUS
@pytest.mark.parametrize(
    "status_servidor,extras,params_esperados",
    [
        (
            "ATIVO",
            {"search": "candidato", "page": "1"},
            {"status": "ATIVO", "search": "candidato", "page": "1"},
        ),
        (
            "VACANCIADO",
            {"search": "maria"},
            {"status": "VACANCIADO", "search": "maria"},
        ),
    ],
    ids=["ativo", "vacanciado"],
)
@patch(PATCH_GET)
def test_servidores_lista_ok(
    mock_get, status_servidor, extras, params_esperados
):
    _mock_resp(mock_get)

    response = _get_servidores(status=status_servidor, **extras)

    assert response.status_code == 200
    assert response.json() == {"results": []}
    args, kwargs = mock_get.call_args
    assert args[0] == URL_LOCUS_SERVIDORES
    assert kwargs["params"] == params_esperados
    assert kwargs["headers"]["X-API-Key"] == "chave"


@LOCUS
@patch(PATCH_GET)
def test_historico_get_lista_ok(mock_get):
    corpo = [PAYLOAD_HISTORICO]
    _mock_resp(mock_get, corpo=corpo)

    response = _get_historico()

    assert response.status_code == 200
    assert response.json() == corpo
    args, kwargs = mock_get.call_args
    assert args[0] == URL_LOCUS_HISTORICO
    assert kwargs["headers"]["X-API-Key"] == "chave"


@LOCUS
@patch(PATCH_POST)
def test_historico_post_cria_ok(mock_post):
    corpo = {
        "uuid": "11111111-1111-1111-1111-111111111111",
        **PAYLOAD_HISTORICO,
        "servidor_registro_funcional": RF,
    }
    _mock_resp(mock_post, status_code=201, corpo=corpo)

    response = _post_historico()

    assert response.status_code == 201
    assert response.json()["motivo"] == PAYLOAD_HISTORICO["motivo"]
    args, kwargs = mock_post.call_args
    assert args[0] == URL_LOCUS_HISTORICO
    assert kwargs["json"] == PAYLOAD_HISTORICO
    assert kwargs["headers"]["Content-Type"] == "application/json"
    assert kwargs["headers"]["X-API-Key"] == "chave"


# ---------------------------------------------------------------------------
# Views — erros do LOCUS e exceções genéricas
# ---------------------------------------------------------------------------


@LOCUS
@pytest.mark.parametrize(
    "endpoint,erro,status_http,detail_contains",
    [
        ("servidores", "http", 500, "Erro"),
        ("servidores", "conn", None, None),
        ("servidores", "runtime", None, "Erro"),
        ("historico_get", "http", 404, "histórico"),
        ("historico_get", "conn", None, None),
        ("historico_get", "runtime", None, "histórico"),
        ("historico_post", "http", 400, "histórico"),
        ("historico_post", "timeout", None, None),
        ("historico_post", "runtime", None, "histórico"),
    ],
    ids=[
        "servidores_http",
        "servidores_conn",
        "servidores_runtime",
        "historico_get_http",
        "historico_get_conn",
        "historico_get_runtime",
        "historico_post_http",
        "historico_post_timeout",
        "historico_post_runtime",
    ],
)
def test_proxy_erros_locus_retornam_400(
    endpoint, erro, status_http, detail_contains
):
    patch_path = PATCH_POST if endpoint == "historico_post" else PATCH_GET
    with patch(patch_path) as mock_http:
        _aplicar_erro(mock_http, erro, status_code=status_http or 500)

        if endpoint == "servidores":
            response = _get_servidores(status="ATIVO")
        elif endpoint == "historico_get":
            response = _get_historico()
        else:
            response = _post_historico()

    assert response.status_code == 400
    if detail_contains:
        assert detail_contains.lower() in response.json()["detail"].lower()


@LOCUS
@pytest.mark.parametrize(
    "method,url,patch_target,payload",
    [
        (
            "get",
            f"{URL_SERVIDORES}?status=ATIVO",
            "locus.servidores.views.ServidoresService.listar",
            None,
        ),
        (
            "get",
            URL_HISTORICO,
            "locus.servidores.views.ServidoresService."
            "listar_historico_atualizacoes",
            None,
        ),
        (
            "post",
            URL_HISTORICO,
            "locus.servidores.views.ServidoresService."
            "criar_historico_atualizacao",
            PAYLOAD_HISTORICO,
        ),
    ],
    ids=["listar", "historico_get", "historico_post"],
)
def test_view_exception_generica_retorna_400(
    method, url, patch_target, payload
):
    with patch(patch_target) as mock_metodo:
        mock_metodo.side_effect = ValueError("falha interna")
        if method == "get":
            response = Client().get(url)
        else:
            response = Client().post(
                url,
                data=json.dumps(payload),
                content_type="application/json",
            )

    assert response.status_code == 400
    assert "inesperado" in response.json()["detail"].lower()
