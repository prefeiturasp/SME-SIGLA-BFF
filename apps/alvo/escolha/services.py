"""Serviços de escolha de vagas do MS-Escolha."""

from alvo.escolha.exceptions import EscolhaServiceError
from alvo.services import AlvoService


class EscolhaService(AlvoService):
    """Orquestra chamadas ao MS-Escolha."""

    NOME_SERVICO = "MS-Escolha"
    CONFIG_URL = "ESCOLHAS_API_URL"
    CONFIG_API_KEY = "ESCOLHAS_API_KEY"
    erro = EscolhaServiceError
