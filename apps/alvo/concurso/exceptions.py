"""Exceções da integração com o MS-ProcessosConcursos."""

from alvo.exceptions import AlvoServiceError


class ConcursoServiceError(AlvoServiceError):
    """Erro ao chamar o MS-ProcessosConcursos."""
