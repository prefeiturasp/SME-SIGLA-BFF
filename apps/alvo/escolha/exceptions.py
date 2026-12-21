"""Exceções da integração com o MS-Escolha."""

from alvo.exceptions import AlvoServiceError


class EscolhaServiceError(AlvoServiceError):
    """Erro ao chamar o MS-Escolha."""
