"""Serviços de candidatos do MS-Candidatos."""

from alvo.candidatos.exceptions import CandidatosServiceError
from alvo.services import AlvoService


class CandidatosService(AlvoService):
    """Orquestra chamadas ao MS-Candidatos."""

    NOME_SERVICO = "MS-Candidatos"
    CONFIG_URL = "CANDIDATOS_API_URL"
    CONFIG_API_KEY = "CANDIDATOS_API_KEY"
    erro = CandidatosServiceError
