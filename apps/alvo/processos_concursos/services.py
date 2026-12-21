"""Serviços de concursos do MS-ProcessosConcursos."""

from alvo.processos_concursos.exceptions import ProcessosConcursosServiceError
from alvo.services import AlvoService


class ProcessosConcursosService(AlvoService):
    """Orquestra chamadas ao MS-ProcessosConcursos."""

    NOME_SERVICO = "MS-ProcessosConcursos"
    CONFIG_URL = "CONCURSOS_API_URL"
    CONFIG_API_KEY = "CONCURSOS_API_KEY"
    erro = ProcessosConcursosServiceError
