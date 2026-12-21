"""Exceções da integração com o MS-AdminUsuarios."""

from alvo.exceptions import AlvoServiceError


class AdminUsuariosServiceError(AlvoServiceError):
    """Erro ao chamar o MS-AdminUsuarios."""
