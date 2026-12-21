"""Exceções da integração com o MS-ProcessosConvocacao."""

from alvo.exceptions import AlvoServiceError


class ProcessosConvocacaoServiceError(AlvoServiceError):
    """Erro ao chamar o MS-ProcessosConvocacao."""
