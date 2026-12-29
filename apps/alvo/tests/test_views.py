"""Testes da montagem das respostas das rotas do ALVO."""

import pytest
from alvo.exceptions import AlvoServiceError
from alvo.views import responder_do_ms

DETALHE_ERRO = "Erro ao consultar no MS-Teste"
DETALHE_INESPERADO = "Erro inesperado ao consultar."


def _responder(chamada):
    return responder_do_ms(
        chamada,
        detalhe_erro=DETALHE_ERRO,
        detalhe_inesperado=DETALHE_INESPERADO,
    )


@pytest.mark.parametrize("status_code", [200, 201, 400, 404])
def test_devolve_status_e_corpo_do_ms(status_code):
    resposta = _responder(lambda: (status_code, {"uuid": "abc"}))

    assert resposta.status_code == status_code
    assert resposta.data == {"uuid": "abc"}


def test_204_do_ms_responde_sem_corpo():
    resposta = _responder(lambda: (204, {}))

    assert resposta.status_code == 204
    assert resposta.data is None


@pytest.mark.parametrize(
    "excecao,detalhe",
    [
        (AlvoServiceError("offline"), DETALHE_ERRO),
        (ValueError("falha interna"), DETALHE_INESPERADO),
    ],
    ids=["integracao", "inesperado"],
)
def test_falha_vira_400_com_detail(excecao, detalhe):
    def chamada():
        raise excecao

    resposta = _responder(chamada)

    assert resposta.status_code == 400
    assert resposta.data == {"detail": detalhe}
