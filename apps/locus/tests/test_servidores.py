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
URL_OPCOES = f"{URL_SERVIDORES}opcoes/"
URL_DETALHE = f"{URL_SERVIDORES}{RF}/"
URL_HISTORICO = f"{URL_SERVIDORES}{RF}/historico-atualizacoes/"
URL_REATIVAR = f"{URL_SERVIDORES}{RF}/reativar/"
URL_LOCUS_SERVIDORES = "http://locus.test/api/v1/servidores/"
URL_LOCUS_OPCOES = f"{URL_LOCUS_SERVIDORES}opcoes/"
URL_LOCUS_DETALHE = f"{URL_LOCUS_SERVIDORES}{RF}/"
URL_LOCUS_HISTORICO = f"{URL_LOCUS_SERVIDORES}{RF}/historico-atualizacoes/"
URL_LOCUS_REATIVAR = f"{URL_LOCUS_DETALHE}reativar/"
SERVIDOR_DETALHE = {
    "registro_funcional": RF,
    "nome": "Maria Silva",
    "cpf": "12345678901",
}
PAYLOAD_HISTORICO = {
    "motivo": "Atualização de lotação",
    "data_documento": "2026-03-10",
    "documento": "Ofício nº 123/2026",
}

LOCUS = override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
SEM_LOCUS = override_settings(LOCUS_API_URL="", LOCUS_API_KEY="")
PATCH_GET = "locus.servidores.services.http_client.get"
PATCH_POST = "locus.servidores.services.http_client.post"
PATCH_PATCH = "locus.servidores.services.http_client.patch"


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


def _get_opcoes():
    return Client().get(URL_OPCOES)


def _get_detalhe():
    return Client().get(URL_DETALHE)


def _patch_detalhe(payload=None):
    return Client().patch(
        URL_DETALHE,
        data=json.dumps(payload or {"nome": "Maria Atualizada"}),
        content_type="application/json",
    )


def _get_historico():
    return Client().get(URL_HISTORICO)


def _post_historico(payload=None):
    return Client().post(
        URL_HISTORICO,
        data=json.dumps(payload or PAYLOAD_HISTORICO),
        content_type="application/json",
    )


def _post_reativar():
    return Client().post(URL_REATIVAR)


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
        lambda: ServidoresService().listar_opcoes(),
        lambda: ServidoresService().buscar_por_rf(RF),
        lambda: ServidoresService().atualizar_por_rf(RF, {"nome": "Ana"}),
        lambda: ServidoresService().listar_historico_atualizacoes(RF),
        lambda: ServidoresService().criar_historico_atualizacao(
            RF, PAYLOAD_HISTORICO
        ),
        lambda: ServidoresService().reativar_por_rf(RF),
    ],
    ids=[
        "listar",
        "listar_opcoes",
        "buscar_por_rf",
        "atualizar_por_rf",
        "listar_historico",
        "criar_historico",
        "reativar_por_rf",
    ],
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


@LOCUS
@patch(PATCH_GET)
def test_detalhe_corpo_vazio_e_json_invalido(mock_get):
    _mock_resp(mock_get, corpo={}, content=b"")
    status_code, dados = ServidoresService().buscar_por_rf(RF)
    assert status_code == 200
    assert dados == {}

    mock_resp = _mock_resp(mock_get, corpo={}, content=b"nao-json")
    mock_resp.json.side_effect = ValueError("invalid")
    status_code, dados = ServidoresService().buscar_por_rf(RF)
    assert status_code == 200
    assert dados == {"detail": "nao-json"}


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
def test_opcoes_get_ok(mock_get):
    corpo = {"status": [{"value": "ATIVO", "label": "Ativo"}]}
    _mock_resp(mock_get, corpo=corpo)

    response = _get_opcoes()

    assert response.status_code == 200
    assert response.json() == corpo
    args, kwargs = mock_get.call_args
    assert args[0] == URL_LOCUS_OPCOES
    assert kwargs["headers"]["X-API-Key"] == "chave"


@LOCUS
@patch(PATCH_GET)
def test_detalhe_get_ok(mock_get):
    _mock_resp(mock_get, corpo=SERVIDOR_DETALHE)

    response = _get_detalhe()

    assert response.status_code == 200
    assert response.json() == SERVIDOR_DETALHE
    args, kwargs = mock_get.call_args
    assert args[0] == URL_LOCUS_DETALHE
    assert kwargs["headers"]["X-API-Key"] == "chave"


@LOCUS
@patch(PATCH_GET)
def test_detalhe_get_repassa_404_do_locus(mock_get):
    corpo = {"detail": "Não encontrado."}
    _mock_resp(mock_get, status_code=404, corpo=corpo)

    response = _get_detalhe()

    assert response.status_code == 404
    assert response.json() == corpo


@LOCUS
@patch(PATCH_PATCH)
def test_detalhe_patch_ok(mock_patch):
    corpo = {**SERVIDOR_DETALHE, "nome": "Maria Atualizada"}
    _mock_resp(mock_patch, corpo=corpo)
    payload = {"nome": "Maria Atualizada"}

    response = _patch_detalhe(payload)

    assert response.status_code == 200
    assert response.json() == corpo
    args, kwargs = mock_patch.call_args
    assert args[0] == URL_LOCUS_DETALHE
    assert kwargs["json"] == payload
    assert kwargs["headers"]["X-API-Key"] == "chave"


@LOCUS
@pytest.mark.parametrize(
    "status_http,corpo",
    [
        (400, {"nome": ["Este campo é obrigatório."]}),
        (409, {"detail": "Cadastro desatualizado."}),
    ],
    ids=["validacao", "conflito"],
)
@patch(PATCH_PATCH)
def test_detalhe_patch_repassa_status_do_locus(mock_patch, status_http, corpo):
    _mock_resp(mock_patch, status_code=status_http, corpo=corpo)

    response = _patch_detalhe()

    assert response.status_code == status_http
    assert response.json() == corpo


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


@LOCUS
@patch(PATCH_POST)
def test_reativar_post_ok(mock_post):
    corpo = {**SERVIDOR_DETALHE, "status": "ATIVO"}
    _mock_resp(mock_post, corpo=corpo)

    response = _post_reativar()

    assert response.status_code == 200
    assert response.json() == corpo
    args, kwargs = mock_post.call_args
    assert args[0] == URL_LOCUS_REATIVAR
    assert kwargs["headers"]["X-API-Key"] == "chave"


@LOCUS
@patch(PATCH_POST)
def test_reativar_repassa_400_do_locus(mock_post):
    corpo = {"detail": "Servidor já está ativo."}
    _mock_resp(mock_post, status_code=400, corpo=corpo)

    response = _post_reativar()

    assert response.status_code == 400
    assert response.json() == corpo


@LOCUS
@patch(PATCH_POST)
def test_reativar_erro_inesperado_no_service(mock_post):
    mock_post.side_effect = RuntimeError("boom")

    with pytest.raises(LocusServiceError, match="inesperado"):
        ServidoresService().reativar_por_rf(RF)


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
        ("opcoes", "http", 500, "opções"),
        ("opcoes", "conn", None, "opções"),
        ("detalhe_get", "conn", None, "consultar servidor"),
        ("detalhe_patch", "timeout", None, "atualizar servidor"),
        ("historico_get", "http", 404, "histórico"),
        ("historico_get", "conn", None, None),
        ("historico_get", "runtime", None, "histórico"),
        ("historico_post", "http", 400, "histórico"),
        ("historico_post", "timeout", None, None),
        ("historico_post", "runtime", None, "histórico"),
        ("reativar", "conn", None, "reativar servidor"),
        ("reativar", "timeout", None, "reativar servidor"),
    ],
    ids=[
        "servidores_http",
        "servidores_conn",
        "servidores_runtime",
        "opcoes_http",
        "opcoes_conn",
        "detalhe_get_conn",
        "detalhe_patch_timeout",
        "historico_get_http",
        "historico_get_conn",
        "historico_get_runtime",
        "historico_post_http",
        "historico_post_timeout",
        "historico_post_runtime",
        "reativar_conn",
        "reativar_timeout",
    ],
)
def test_proxy_erros_locus_retornam_400(
    endpoint, erro, status_http, detail_contains
):
    if endpoint in {"historico_post", "reativar"}:
        patch_path = PATCH_POST
    elif endpoint == "detalhe_patch":
        patch_path = PATCH_PATCH
    else:
        patch_path = PATCH_GET
    with patch(patch_path) as mock_http:
        _aplicar_erro(mock_http, erro, status_code=status_http or 500)

        if endpoint == "servidores":
            response = _get_servidores(status="ATIVO")
        elif endpoint == "opcoes":
            response = _get_opcoes()
        elif endpoint == "detalhe_get":
            response = _get_detalhe()
        elif endpoint == "detalhe_patch":
            response = _patch_detalhe()
        elif endpoint == "historico_get":
            response = _get_historico()
        elif endpoint == "reativar":
            response = _post_reativar()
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
            URL_DETALHE,
            "locus.servidores.views.ServidoresService.buscar_por_rf",
            None,
        ),
        (
            "patch",
            URL_DETALHE,
            "locus.servidores.views.ServidoresService.atualizar_por_rf",
            {"nome": "Maria Atualizada"},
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
        (
            "post",
            URL_REATIVAR,
            "locus.servidores.views.ServidoresService.reativar_por_rf",
            None,
        ),
    ],
    ids=[
        "listar",
        "detalhe_get",
        "detalhe_patch",
        "historico_get",
        "historico_post",
        "reativar",
    ],
)
def test_view_exception_generica_retorna_400(
    method, url, patch_target, payload
):
    with patch(patch_target) as mock_metodo:
        mock_metodo.side_effect = ValueError("falha interna")
        if method == "get":
            response = Client().get(url)
        elif method == "patch":
            response = Client().patch(
                url,
                data=json.dumps(payload),
                content_type="application/json",
            )
        elif payload is None:
            response = Client().post(url)
        else:
            response = Client().post(
                url,
                data=json.dumps(payload),
                content_type="application/json",
            )

    assert response.status_code == 400
    assert "inesperado" in response.json()["detail"].lower()
