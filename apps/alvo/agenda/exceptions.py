"""Exceções da integração com o MS-Agenda."""

from alvo.exceptions import AlvoServiceError


class AgendaServiceError(AlvoServiceError):
    """Erro ao chamar o MS-Agenda."""
