"""Montagem das respostas das rotas de proxy do ALVO."""

import logging
from collections.abc import Callable
from typing import Any

from alvo.exceptions import AlvoServiceError
from rest_framework import status
from rest_framework.response import Response

logger = logging.getLogger(__name__)


def responder_do_ms(
    chamada: Callable[[], tuple[int, Any]],
    *,
    detalhe_erro: str,
    detalhe_inesperado: str,
) -> Response:
    """Executa a chamada ao microsserviço e monta a resposta do BFF.

    Args:
        chamada: Função sem argumentos que devolve status e corpo.
        detalhe_erro: ``detail`` quando a integração falha.
        detalhe_inesperado: ``detail`` para qualquer outro erro.

    Returns:
        Resposta com o status e o corpo do microsserviço (``204`` sai sem
        corpo), ou ``400``.
    """
    try:
        status_code, dados = chamada()
    except AlvoServiceError as exc:
        logger.exception("%s: %s", detalhe_erro, exc)
        return Response(
            {"detail": detalhe_erro}, status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as exc:
        logger.exception("%s %s", detalhe_inesperado, exc)
        return Response(
            {"detail": detalhe_inesperado},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if status_code == status.HTTP_204_NO_CONTENT:
        return Response(status=status_code)
    return Response(dados, status=status_code)
