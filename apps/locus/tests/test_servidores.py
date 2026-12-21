"""Testes das rotas de servidores do BFF."""

from unittest.mock import MagicMock, patch

import pytest
import requests
from django.test import Client, override_settings
from locus.servidores.exceptions import LocusServiceError
from locus.servidores.services import ServidoresService

<<<<<<< Updated upstream

def _mock_get_ok(mock_get, corpo=None):
=======
RF = "1234567"
URL_SERVIDORES = "/api/v1/locus/servidores/"
URL_DETALHE = f"{URL_SERVIDORES}{RF}/"
URL_HISTORICO = f"{URL_SERVIDORES}{RF}/historico-atualizacoes/"
URL_LOCUS_SERVIDORES = "http://locus.test/api/v1/servidores/"
URL_LOCUS_DETALHE = f"{URL_LOCUS_SERVIDORES}{RF}/"
URL_LOCUS_HISTORICO = f"{URL_LOCUS_SERVIDORES}{RF}/historico-atualizacoes/"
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
>>>>>>> Stashed changes
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.content = b'{"results":[]}'
    mock_resp.json.return_value = (
        corpo if corpo is not None else {"results": []}
    )
    mock_resp.text = mock_resp.content.decode()
    mock_get.return_value = mock_resp


<<<<<<< Updated upstream
@override_settings(LOCUS_API_URL="", LOCUS_API_KEY="")
def test_servidores_sem_url_levanta_locus_service_error():
=======
def _get_servidores(**params):
    return Client().get(URL_SERVIDORES, params)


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
        lambda: ServidoresService().buscar_por_rf(RF),
        lambda: ServidoresService().atualizar_por_rf(RF, {"nome": "Ana"}),
        lambda: ServidoresService().listar_historico_atualizacoes(RF),
        lambda: ServidoresService().criar_historico_atualizacao(
            RF, PAYLOAD_HISTORICO
        ),
    ],
    ids=[
        "listar",
        "buscar_por_rf",
        "atualizar_por_rf",
        "listar_historico",
        "criar_historico",
    ],
)
def test_service_sem_url_levanta_erro(acao):
>>>>>>> Stashed changes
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

<<<<<<< Updated upstream
    assert response.status_code == 200
    args, kwargs = mock_get.call_args
    assert args[0] == "http://locus.test/api/v1/servidores/"
    assert kwargs["params"] == {"status": "VACANCIADO", "search": "maria"}
=======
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
>>>>>>> Stashed changes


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

<<<<<<< Updated upstream
    response = Client().get(
        "/api/v1/locus/servidores/", {"status": "ATIVO"}
    )
=======
    response = _get_servidores(status=status_servidor, **extras)

    assert response.status_code == 200
    assert response.json() == {"results": []}
    args, kwargs = mock_get.call_args
    assert args[0] == URL_LOCUS_SERVIDORES
    assert kwargs["params"] == params_esperados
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
        ("detalhe_get", "conn", None, "consultar servidor"),
        ("detalhe_patch", "timeout", None, "atualizar servidor"),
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
        "detalhe_get_conn",
        "detalhe_patch_timeout",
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
    if endpoint == "historico_post":
        patch_path = PATCH_POST
    elif endpoint == "detalhe_patch":
        patch_path = PATCH_PATCH
    else:
        patch_path = PATCH_GET
    with patch(patch_path) as mock_http:
        _aplicar_erro(mock_http, erro, status_code=status_http or 500)

        if endpoint == "servidores":
            response = _get_servidores(status="ATIVO")
        elif endpoint == "detalhe_get":
            response = _get_detalhe()
        elif endpoint == "detalhe_patch":
            response = _patch_detalhe()
        elif endpoint == "historico_get":
            response = _get_historico()
        else:
            response = _post_historico()
>>>>>>> Stashed changes

    assert response.status_code == 400


<<<<<<< Updated upstream
@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.get")
def test_servidores_erro_de_conexao_retorna_400(mock_get):
    mock_get.side_effect = requests.ConnectionError("offline")

    response = Client().get(
        "/api/v1/locus/servidores/", {"status": "ATIVO"}
    )
=======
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
    ],
    ids=[
        "listar",
        "detalhe_get",
        "detalhe_patch",
        "historico_get",
        "historico_post",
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
        else:
            response = Client().post(
                url,
                data=json.dumps(payload),
                content_type="application/json",
            )
>>>>>>> Stashed changes

    assert response.status_code == 400
