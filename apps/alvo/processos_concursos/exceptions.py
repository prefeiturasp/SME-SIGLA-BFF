"""Exceções da integração com o MS-ProcessosConcursos."""

from alvo.exceptions import AlvoServiceError


class ProcessosConcursosServiceError(AlvoServiceError):
    """Erro ao chamar o MS-ProcessosConcursos."""
