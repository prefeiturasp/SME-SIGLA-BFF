"""Serviços de agenda do MS-Agenda."""

from alvo.agenda.exceptions import AgendaServiceError
from alvo.services import AlvoService


class AgendaService(AlvoService):
    """Orquestra chamadas ao MS-Agenda."""

    NOME_SERVICO = "MS-Agenda"
    CONFIG_URL = "AGENDA_API_URL"
    CONFIG_API_KEY = "AGENDA_API_KEY"
    erro = AgendaServiceError
