"""Exceções da integração com o MS-Candidatos."""

from alvo.exceptions import AlvoServiceError


class CandidatosServiceError(AlvoServiceError):
    """Erro ao chamar o MS-Candidatos."""
