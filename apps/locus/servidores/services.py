"""Serviços de servidores do LOCUS-BACKEND."""

from typing import Any

from locus.clients import LocusClient
import logging


def _normalizar_params(params: dict[str, Any]) -> dict[str, Any]:
    """Normaliza QueryDict/MultiValueDict para o cliente HTTP."""
    if hasattr(params, "lists"):
        return {
            chave: valores if len(valores) > 1 else valores[0]
            for chave, valores in params.lists()
        }
    return dict(params)


class ServidoresService:
    """Orquestra GETs de servidores ativos e vacanciados."""

    PATH_ATIVOS = "/api/v1/servidores-ativos/"
    PATH_VACANCIADOS = "/api/v1/servidores-vacanciados/"

    def __init__(self, client: LocusClient | None = None) -> None:
        """Recebe o client HTTP do LOCUS (ou cria o padrão)."""
        self.client = client or LocusClient()

    def listar_ativos(self, params: dict[str, Any]) -> tuple[Any, int]:
        """GET servidores ativos no LOCUS, repassando todos os params."""
        logging.info(f"Listando servidores ativos com params: {params}")
        resposta = self.client.get(
            self.PATH_ATIVOS, params=_normalizar_params(params)
        )
        corpo = resposta.json() if resposta.content else {}
        return corpo, resposta.status_code

    def listar_vacanciados(self, params: dict[str, Any]) -> tuple[Any, int]:
        """GET servidores vacanciados no LOCUS, repassando todos os params."""
        logging.info(f"Listando servidores vacanciados com params: {params}")
        resposta = self.client.get(
            self.PATH_VACANCIADOS, params=_normalizar_params(params)
        )
        corpo = resposta.json() if resposta.content else {}
        return corpo, resposta.status_code
