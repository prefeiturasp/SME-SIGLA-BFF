"""Testes das rotas de servidores do BFF."""

import json
from unittest.mock import MagicMock, patch

import pytest
import requests
from django.test import Client, override_settings
from locus.servidores.exceptions import LocusServiceError
from locus.servidores.services import ServidoresService

RF = "1234567"
URL_HISTORICO = f"/api/v1/locus/servidores/{RF}/historico-atualizacoes/"
URL_LOCUS_HISTORICO = (
    f"http://locus.test/api/v1/servidores/{RF}/historico-atualizacoes/"
)
PAYLOAD_HISTORICO = {
    "motivo": "Atualização de lotação",
    "data_documento": "2026-03-10",
    "documento": "Ofício nº 123/2026",
}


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


# ---------------------------------------------------------------------------
# Listagem de servidores
# ---------------------------------------------------------------------------


@override_settings(LOCUS_API_URL="", LOCUS_API_KEY="")
def test_servidores_sem_url_levanta_locus_service_error():
    with pytest.raises(LocusServiceError, match="LOCUS_API_URL"):
        ServidoresService().listar("ATIVO", {"search": "x"})


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.get")
def test_servidores_status_ativo_chama_locus_servidores(mock_get):
    _mock_resp(mock_get)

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
    _mock_resp(mock_get)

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
    _mock_resp(mock_get, status_code=500, corpo={"detail": "erro"})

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


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.get")
def test_servidores_erro_inesperado_no_service_retorna_400(mock_get):
    mock_get.side_effect = RuntimeError("boom")

    response = Client().get(
        "/api/v1/locus/servidores/", {"status": "ATIVO"}
    )

    assert response.status_code == 400
    assert "Erro" in response.json()["detail"]


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.views.ServidoresService.listar")
def test_servidores_exception_generica_na_view(mock_listar):
    mock_listar.side_effect = ValueError("falha interna")

    response = Client().get(
        "/api/v1/locus/servidores/", {"status": "ATIVO"}
    )

    assert response.status_code == 400
    assert "inesperado" in response.json()["detail"].lower()


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.get")
def test_servidores_resposta_sem_conteudo_retorna_dict_vazio(mock_get):
    _mock_resp(mock_get, corpo={}, content=b"")

    dados = ServidoresService().listar("ATIVO", {"status": "ATIVO"})

    assert dados == {}


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.get")
def test_servidores_resposta_nao_dict_vira_dict_vazio(mock_get):
    _mock_resp(mock_get, corpo=["item"], content=b'["item"]')

    dados = ServidoresService().listar("ATIVO", {"status": "ATIVO"})

    assert dados == {}


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.get")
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
@patch("locus.servidores.services.http_client.get")
def test_servidores_base_url_com_barra_final(mock_get):
    _mock_resp(mock_get)

    ServidoresService().listar("ATIVO", {"status": "ATIVO"})

    args, _ = mock_get.call_args
    assert args[0] == "http://locus.test/api/v1/servidores/"


# ---------------------------------------------------------------------------
# Histórico de atualizações — GET
# ---------------------------------------------------------------------------


@override_settings(LOCUS_API_URL="", LOCUS_API_KEY="")
def test_historico_listar_sem_url_levanta_erro():
    with pytest.raises(LocusServiceError, match="LOCUS_API_URL"):
        ServidoresService().listar_historico_atualizacoes(RF)


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.get")
def test_historico_get_lista_ok(mock_get):
    corpo = [
        {
            "motivo": "Atualização de lotação",
            "data_documento": "2026-03-10",
            "documento": "Ofício nº 123/2026",
        }
    ]
    _mock_resp(mock_get, corpo=corpo)

    response = Client().get(URL_HISTORICO)

    assert response.status_code == 200
    assert response.json() == corpo
    args, kwargs = mock_get.call_args
    assert args[0] == URL_LOCUS_HISTORICO
    assert kwargs["headers"]["X-API-Key"] == "chave"


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.get")
def test_historico_get_sem_conteudo_retorna_lista_vazia(mock_get):
    _mock_resp(mock_get, corpo=[], content=b"")

    dados = ServidoresService().listar_historico_atualizacoes(RF)

    assert dados == []


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.get")
def test_historico_get_erro_http_retorna_400(mock_get):
    _mock_resp(mock_get, status_code=404, corpo={"detail": "não encontrado"})

    response = Client().get(URL_HISTORICO)

    assert response.status_code == 400
    assert "histórico" in response.json()["detail"].lower()


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.get")
def test_historico_get_erro_conexao_retorna_400(mock_get):
    mock_get.side_effect = requests.ConnectionError("offline")

    response = Client().get(URL_HISTORICO)

    assert response.status_code == 400


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.get")
def test_historico_get_erro_inesperado_no_service_retorna_400(mock_get):
    mock_get.side_effect = RuntimeError("boom")

    response = Client().get(URL_HISTORICO)

    assert response.status_code == 400
    assert "histórico" in response.json()["detail"].lower()


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.views.ServidoresService.listar_historico_atualizacoes")
def test_historico_get_exception_generica_na_view(mock_listar):
    mock_listar.side_effect = ValueError("falha interna")

    response = Client().get(URL_HISTORICO)

    assert response.status_code == 400
    assert "inesperado" in response.json()["detail"].lower()


# ---------------------------------------------------------------------------
# Histórico de atualizações — POST
# ---------------------------------------------------------------------------


@override_settings(LOCUS_API_URL="", LOCUS_API_KEY="")
def test_historico_criar_sem_url_levanta_erro():
    with pytest.raises(LocusServiceError, match="LOCUS_API_URL"):
        ServidoresService().criar_historico_atualizacao(RF, PAYLOAD_HISTORICO)


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.post")
def test_historico_post_cria_ok(mock_post):
    corpo = {
        "uuid": "11111111-1111-1111-1111-111111111111",
        **PAYLOAD_HISTORICO,
        "servidor_registro_funcional": RF,
    }
    _mock_resp(mock_post, status_code=201, corpo=corpo)

    response = Client().post(
        URL_HISTORICO,
        data=json.dumps(PAYLOAD_HISTORICO),
        content_type="application/json",
    )

    assert response.status_code == 201
    assert response.json()["motivo"] == PAYLOAD_HISTORICO["motivo"]
    args, kwargs = mock_post.call_args
    assert args[0] == URL_LOCUS_HISTORICO
    assert kwargs["json"] == PAYLOAD_HISTORICO
    assert kwargs["headers"]["Content-Type"] == "application/json"
    assert kwargs["headers"]["X-API-Key"] == "chave"


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.post")
def test_historico_post_sem_conteudo_retorna_dict_vazio(mock_post):
    _mock_resp(mock_post, status_code=201, corpo={}, content=b"")

    dados = ServidoresService().criar_historico_atualizacao(
        RF, PAYLOAD_HISTORICO
    )

    assert dados == {}


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.post")
def test_historico_post_resposta_nao_dict_vira_dict_vazio(mock_post):
    _mock_resp(mock_post, status_code=201, corpo=["x"], content=b'["x"]')

    dados = ServidoresService().criar_historico_atualizacao(
        RF, PAYLOAD_HISTORICO
    )

    assert dados == {}


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.post")
def test_historico_post_erro_http_retorna_400(mock_post):
    _mock_resp(mock_post, status_code=400, corpo={"detail": "inválido"})

    response = Client().post(
        URL_HISTORICO,
        data=json.dumps(PAYLOAD_HISTORICO),
        content_type="application/json",
    )

    assert response.status_code == 400
    assert "histórico" in response.json()["detail"].lower()


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.post")
def test_historico_post_erro_conexao_retorna_400(mock_post):
    mock_post.side_effect = requests.Timeout("timeout")

    response = Client().post(
        URL_HISTORICO,
        data=json.dumps(PAYLOAD_HISTORICO),
        content_type="application/json",
    )

    assert response.status_code == 400


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.services.http_client.post")
def test_historico_post_erro_inesperado_no_service_retorna_400(mock_post):
    mock_post.side_effect = RuntimeError("boom")

    response = Client().post(
        URL_HISTORICO,
        data=json.dumps(PAYLOAD_HISTORICO),
        content_type="application/json",
    )

    assert response.status_code == 400
    assert "histórico" in response.json()["detail"].lower()


@override_settings(LOCUS_API_URL="http://locus.test", LOCUS_API_KEY="chave")
@patch("locus.servidores.views.ServidoresService.criar_historico_atualizacao")
def test_historico_post_exception_generica_na_view(mock_criar):
    mock_criar.side_effect = ValueError("falha interna")

    response = Client().post(
        URL_HISTORICO,
        data=json.dumps(PAYLOAD_HISTORICO),
        content_type="application/json",
    )

    assert response.status_code == 400
    assert "inesperado" in response.json()["detail"].lower()
