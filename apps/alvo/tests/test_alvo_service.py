"""Testes da base de proxy para os microsserviços do ALVO."""

import json
import logging
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
import requests
from alvo.exceptions import AlvoServiceError
from alvo.services import AlvoService
from django.test import override_settings

PATH_RECURSO = "/api/v1/recurso/"
URL_RECURSO = f"http://ms.test{PATH_RECURSO}"
PATCH_GET = "alvo.services.http_client.get"
PATCH_POST = "alvo.services.http_client.post"

COM_MS = override_settings(
    TESTE_API_URL="http://ms.test", TESTE_API_KEY="chave"
)
SEM_MS = override_settings(TESTE_API_URL="", TESTE_API_KEY="")


class ServicoTesteError(AlvoServiceError):
    pass


class ServicoTeste(AlvoService):
    NOME_SERVICO = "MS-Teste"
    CONFIG_URL = "TESTE_API_URL"
    CONFIG_API_KEY = "TESTE_API_KEY"
    erro = ServicoTesteError

    def buscar(self, params: Any = None) -> tuple[int, Any]:
        return self._repassar(
            "get", PATH_RECURSO, params=params, contexto="Buscando recurso"
        )

    def enviar(self, dados: Any) -> tuple[int, Any]:
        return self._repassar(
            "post", PATH_RECURSO, dados=dados, contexto="Criando recurso"
        )


class ServicoSigilosoTeste(ServicoTeste):
    REGISTRAR_DADOS = False


@pytest.fixture
def log_alvo(caplog):
    """Captura o logger alvo, que não propaga para o root."""
    logger = logging.getLogger("alvo")
    logger.addHandler(caplog.handler)
    yield caplog
    logger.removeHandler(caplog.handler)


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


@SEM_MS
def test_sem_url_levanta_erro_do_servico_com_nome_do_setting():
    with pytest.raises(
        ServicoTesteError, match="TESTE_API_URL não configurado"
    ):
        ServicoTeste().buscar()


@COM_MS
@pytest.mark.parametrize(
    "excecao,mensagem",
    [
        (requests.ConnectionError("offline"), "Falha ao conectar no MS-Teste"),
        (requests.Timeout("timeout"), "Falha ao conectar no MS-Teste"),
        (RuntimeError("boom"), "Erro inesperado ao chamar o MS-Teste"),
    ],
    ids=["conexao", "timeout", "runtime"],
)
@patch(PATCH_GET)
def test_falha_na_chamada_levanta_erro_do_servico(mock_get, excecao, mensagem):
    mock_get.side_effect = excecao

    with pytest.raises(ServicoTesteError, match=mensagem):
        ServicoTeste().buscar()


@COM_MS
@pytest.mark.parametrize(
    "status_code,corpo",
    [
        (200, {"count": 1, "results": [{"uuid": "abc"}]}),
        (200, [{"value": "abc", "label": "Processo"}]),
        (400, {"status": ["Faça uma escolha válida."]}),
        (403, {"detail": "Credenciais não fornecidas."}),
        (404, {"detail": "Página inválida."}),
        (500, {"detail": "Erro interno."}),
    ],
    ids=[
        "ok_objeto",
        "ok_lista",
        "validacao",
        "proibido",
        "nao_encontrado",
        "erro",
    ],
)
@patch(PATCH_GET)
def test_repassa_status_e_corpo_do_ms(mock_get, status_code, corpo):
    _mock_resp(mock_get, status_code=status_code, corpo=corpo)

    assert ServicoTeste().buscar() == (status_code, corpo)


@COM_MS
@patch(PATCH_GET)
def test_corpo_vazio_vira_dict_vazio(mock_get):
    _mock_resp(mock_get, status_code=204, corpo={}, content=b"")

    assert ServicoTeste().buscar() == (204, {})


@COM_MS
@patch(PATCH_GET)
def test_corpo_que_nao_e_json_vira_detail(mock_get):
    mock_resp = _mock_resp(mock_get, status_code=502, content=b"Bad Gateway")
    mock_resp.json.side_effect = ValueError("invalid")

    assert ServicoTeste().buscar() == (502, {"detail": "Bad Gateway"})


@COM_MS
@patch(PATCH_GET)
def test_chama_url_do_ms_com_api_key_do_setting(mock_get):
    _mock_resp(mock_get)

    ServicoTeste().buscar()

    args, kwargs = mock_get.call_args
    assert args[0] == URL_RECURSO
    assert kwargs["headers"] == {
        "Accept": "application/json",
        "X-API-Key": "chave",
    }
    assert kwargs["timeout"] == 30
    assert "params" not in kwargs
    assert "json" not in kwargs


@override_settings(TESTE_API_URL="http://ms.test/", TESTE_API_KEY="chave")
@patch(PATCH_GET)
def test_remove_barra_final_da_url_base(mock_get):
    _mock_resp(mock_get)

    ServicoTeste().buscar()

    args, _ = mock_get.call_args
    assert args[0] == URL_RECURSO


@COM_MS
@patch(PATCH_GET)
def test_normaliza_params_com_varios_valores(mock_get):
    _mock_resp(mock_get)
    params = MagicMock()
    params.lists.return_value = [
        ("page", ["1"]),
        ("cargo_uuid", ["a", "b"]),
    ]

    ServicoTeste().buscar(params)

    _, kwargs = mock_get.call_args
    assert kwargs["params"] == {"page": "1", "cargo_uuid": ["a", "b"]}


@COM_MS
@patch(PATCH_GET)
def test_repassa_params_de_dict_simples(mock_get):
    _mock_resp(mock_get)

    ServicoTeste().buscar({"page": "2", "page_size": "10"})

    _, kwargs = mock_get.call_args
    assert kwargs["params"] == {"page": "2", "page_size": "10"}


@COM_MS
@pytest.mark.parametrize(
    "dados",
    [{"nome": "Convocação"}, {}],
    ids=["com_campos", "vazio"],
)
@patch(PATCH_POST)
def test_envia_dados_como_json(mock_post, dados):
    _mock_resp(mock_post, status_code=201)

    status_code, _ = ServicoTeste().enviar(dados)

    assert status_code == 201
    args, kwargs = mock_post.call_args
    assert args[0] == URL_RECURSO
    assert kwargs["json"] == dados


@COM_MS
@pytest.mark.parametrize(
    "servico,registra",
    [(ServicoTeste, True), (ServicoSigilosoTeste, False)],
    ids=["padrao", "sigiloso"],
)
@patch(PATCH_GET)
def test_log_de_sucesso_so_traz_dados_quando_permitido(
    mock_get, servico, registra, log_alvo
):
    _mock_resp(mock_get, corpo={"nome": "Maria da Silva"})

    servico().buscar({"cpf": "12345678900"})

    assert ("12345678900" in log_alvo.text) is registra
    assert ("Maria da Silva" in log_alvo.text) is registra
    assert URL_RECURSO in log_alvo.text
    assert "status_code=200" in log_alvo.text


@COM_MS
@patch(PATCH_GET)
def test_servico_sigiloso_registra_corpo_de_erro(mock_get, log_alvo):
    _mock_resp(
        mock_get, status_code=400, corpo={"detail": "cargo obrigatório"}
    )

    ServicoSigilosoTeste().buscar({"cpf": "12345678900"})

    assert "cargo obrigatório" in log_alvo.text
    assert "12345678900" not in log_alvo.text


@COM_MS
@pytest.mark.parametrize(
    "excecao",
    [
        requests.ConnectionError("url: /recurso/?cpf=12345678900"),
        RuntimeError("cpf=12345678900"),
    ],
    ids=["conexao", "inesperado"],
)
@patch(PATCH_GET)
def test_falha_no_servico_sigiloso_nao_expoe_params(
    mock_get, excecao, log_alvo
):
    mock_get.side_effect = excecao
    params = {"cpf": "12345678900"}

    with pytest.raises(ServicoTesteError) as erro:
        ServicoSigilosoTeste().buscar(params)
    logging.getLogger("alvo.views").error("falha", exc_info=erro.value)

    assert "12345678900" not in str(erro.value)
    assert type(excecao).__name__ in str(erro.value)
    assert "12345678900" not in log_alvo.text
