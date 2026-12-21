"""Serviços de processos de convocação do MS-ProcessosConvocacao."""

from alvo.processos_convocacao.exceptions import (
    ProcessosConvocacaoServiceError,
)
from alvo.services import AlvoService


class ProcessosConvocacaoService(AlvoService):
    """Orquestra chamadas ao MS-ProcessosConvocacao."""

    NOME_SERVICO = "MS-ProcessosConvocacao"
    CONFIG_URL = "PROCESSOS_CONVOCACAO_API_URL"
    CONFIG_API_KEY = "PROCESSOS_CONVOCACAO_API_KEY"
    erro = ProcessosConvocacaoServiceError
