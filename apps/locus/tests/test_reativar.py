"""Testes unitários da view e do service de reativação de servidor."""

import json
from unittest.mock import MagicMock, patch

import pytest
import requests
from django.test import Client, override_settings
from locus.servidores.exceptions import LocusServiceError
from locus.servidores.services import ServidoresService

RF = "048830"
URL_BFF = f"/api/v1/locus/servidores/{RF}/reativar/"
URL_LOCUS = f"http://locus.test/api/v1/servidores/{RF}/reativar/"
SERVIDOR_REATIVADO = {
    "registro_funcional": RF,
    "nome": "Servidor Reativado",
    "status": "ATIVO",
    "data_encerramento_vinculo": None,
}

LOCUS = override_settings(
    LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave"
)
SEM_LOCUS = override_settings(LOCUS_API_URL="", LOCUS_API_KEY="")
PATCH_POST = "locus.servidores.services.http_client.post"
PATCH_SERVICE = (
    "locus.servidores.views.ServidoresService.reativar_por_rf"
)


def _mock_resp(mock_post, *, status_code=200, corpo=None, content=None):
    mock_resp = MagicMock()
    mock_resp.status_code = status_code
    if corpo is None:
        corpo = SERVIDOR_REATIVADO
    if content is None:
        content = json.dumps(corpo).encode()
    mock_resp.content = content
    mock_resp.json.return_value = corpo
    mock_resp.text = (
        content.decode() if isinstance(content, bytes) else str(content)
    )
    mock_post.return_value = mock_resp
    return mock_resp


def _post_reativar():
    return Client().post(URL_BFF)


# ---------------------------------------------------------------------------
# Service
# ---------------------------------------------------------------------------


@SEM_LOCUS
def test_service_reativar_sem_url_levanta_erro():
    with pytest.raises(LocusServiceError, match="LOCUS_API_URL"):
        ServidoresService().reativar_por_rf(RF)


@LOCUS
@patch(PATCH_POST)
def test_service_reativar_chama_locus_e_devolve_status_e_corpo(mock_post):
    _mock_resp(mock_post)

    status_code, dados = ServidoresService().reativar_por_rf(RF)

    assert status_code == 200
    assert dados == SERVIDOR_REATIVADO
    args, kwargs = mock_post.call_args
    assert args[0] == URL_LOCUS
    assert kwargs["headers"]["X-API-Key"] == "chave"
    assert kwargs["timeout"] == 30
    assert "json" not in kwargs


@LOCUS
@patch(PATCH_POST)
def test_service_reativar_remove_barra_do_rf(mock_post):
    _mock_resp(mock_post)

    ServidoresService().reativar_por_rf(f"{RF}/")

    args, _ = mock_post.call_args
    assert args[0] == URL_LOCUS


@LOCUS
@patch(PATCH_POST)
def test_service_reativar_repassa_400_do_locus(mock_post):
    corpo = {"detail": "Servidor já está ativo."}
    _mock_resp(mock_post, status_code=400, corpo=corpo)

    status_code, dados = ServidoresService().reativar_por_rf(RF)

    assert status_code == 400
    assert dados == corpo


@LOCUS
@patch(PATCH_POST)
def test_service_reativar_repassa_404_do_locus(mock_post):
    corpo = {"detail": "Não encontrado."}
    _mock_resp(mock_post, status_code=404, corpo=corpo)

    status_code, dados = ServidoresService().reativar_por_rf(RF)

    assert status_code == 404
    assert dados == corpo


@LOCUS
@patch(PATCH_POST)
def test_service_reativar_corpo_vazio_vira_dict(mock_post):
    _mock_resp(mock_post, corpo={}, content=b"")

    status_code, dados = ServidoresService().reativar_por_rf(RF)

    assert status_code == 200
    assert dados == {}


@LOCUS
@patch(PATCH_POST)
def test_service_reativar_json_invalido_vira_detail(mock_post):
    mock_resp = _mock_resp(mock_post, corpo={}, content=b"nao-json")
    mock_resp.json.side_effect = ValueError("invalid")

    status_code, dados = ServidoresService().reativar_por_rf(RF)

    assert status_code == 200
    assert dados == {"detail": "nao-json"}


@LOCUS
@patch(PATCH_POST)
def test_service_reativar_erro_de_conexao(mock_post):
    mock_post.side_effect = requests.ConnectionError("offline")

    with pytest.raises(LocusServiceError, match="conectar"):
        ServidoresService().reativar_por_rf(RF)


@LOCUS
@patch(PATCH_POST)
def test_service_reativar_erro_inesperado(mock_post):
    mock_post.side_effect = RuntimeError("boom")

    with pytest.raises(LocusServiceError, match="inesperado"):
        ServidoresService().reativar_por_rf(RF)


@override_settings(LOCUS_API_URL="http://locus.test/", LOCUS_API_KEY="chave")
@patch(PATCH_POST)
def test_service_reativar_base_url_com_barra_final(mock_post):
    _mock_resp(mock_post)

    ServidoresService().reativar_por_rf(RF)

    args, _ = mock_post.call_args
    assert args[0] == URL_LOCUS


# ---------------------------------------------------------------------------
# View
# ---------------------------------------------------------------------------


@LOCUS
@patch(PATCH_POST)
def test_view_reativar_post_ok(mock_post):
    _mock_resp(mock_post)

    response = _post_reativar()

    assert response.status_code == 200
    assert response.json() == SERVIDOR_REATIVADO
    args, kwargs = mock_post.call_args
    assert args[0] == URL_LOCUS
    assert kwargs["headers"]["X-API-Key"] == "chave"


@LOCUS
@patch(PATCH_POST)
def test_view_reativar_post_sem_payload(mock_post):
    _mock_resp(mock_post)

    response = Client().post(URL_BFF)

    assert response.status_code == 200
    mock_post.assert_called_once()


@LOCUS
@pytest.mark.parametrize(
    "status_http,corpo",
    [
        (400, {"detail": "Servidor já está ativo."}),
        (404, {"detail": "Não encontrado."}),
    ],
    ids=["ja_ativo", "inexistente"],
)
@patch(PATCH_POST)
def test_view_reativar_repassa_status_do_locus(
    mock_post, status_http, corpo
):
    _mock_resp(mock_post, status_code=status_http, corpo=corpo)

    response = _post_reativar()

    assert response.status_code == status_http
    assert response.json() == corpo


@LOCUS
@patch(PATCH_POST)
def test_view_reativar_erro_conexao_retorna_400(mock_post):
    mock_post.side_effect = requests.ConnectionError("offline")

    response = _post_reativar()

    assert response.status_code == 400
    assert "reativar servidor" in response.json()["detail"].lower()


@LOCUS
@patch(PATCH_SERVICE)
def test_view_reativar_locus_service_error_retorna_400(mock_reativar):
    mock_reativar.side_effect = LocusServiceError("falha locus")

    response = _post_reativar()

    assert response.status_code == 400
    assert response.json()["detail"] == "Erro ao reativar servidor no LOCUS"


@LOCUS
@patch(PATCH_SERVICE)
def test_view_reativar_exception_generica_retorna_400(mock_reativar):
    mock_reativar.side_effect = ValueError("falha interna")

    response = _post_reativar()

    assert response.status_code == 400
    assert "inesperado" in response.json()["detail"].lower()


def test_view_reativar_nao_aceita_get():
    response = Client().get(URL_BFF)
    assert response.status_code == 405
