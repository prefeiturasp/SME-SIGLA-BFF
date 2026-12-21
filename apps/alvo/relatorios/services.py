"""Serviços de relatórios do MS-Relatorios."""

from alvo.relatorios.exceptions import RelatoriosServiceError
from alvo.services import AlvoService


class RelatoriosService(AlvoService):
    """Orquestra chamadas ao MS-Relatorios."""

    NOME_SERVICO = "MS-Relatorios"
    CONFIG_URL = "RELATORIOS_API_URL"
    CONFIG_API_KEY = "RELATORIOS_API_KEY"
    erro = RelatoriosServiceError
