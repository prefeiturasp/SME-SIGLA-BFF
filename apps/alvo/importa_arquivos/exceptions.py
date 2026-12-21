"""Exceções da integração com o MS-ImportaArquivos."""

from alvo.exceptions import AlvoServiceError


class ImportaArquivosServiceError(AlvoServiceError):
    """Erro ao chamar o MS-ImportaArquivos."""
