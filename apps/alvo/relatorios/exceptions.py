"""Exceções da integração com o MS-Relatorios."""

from alvo.exceptions import AlvoServiceError


class RelatoriosServiceError(AlvoServiceError):
    """Erro ao chamar o MS-Relatorios."""
