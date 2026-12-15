"""Serviços de servidores do LOCUS-BACKEND."""

import logging
from typing import Any

from locus.clients import LocusClient

STATUS_ATIVO = "ATIVO"
STATUS_VACANCIADO = "VACANCIADO"
STATUS_PERMITIDOS = frozenset({STATUS_ATIVO, STATUS_VACANCIADO})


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
    PATH_POR_STATUS = {
        STATUS_ATIVO: PATH_ATIVOS,
        STATUS_VACANCIADO: PATH_VACANCIADOS,
    }

    def __init__(self, client: LocusClient | None = None) -> None:
        """Recebe o client HTTP do LOCUS (ou cria o padrão)."""
        self.client = client or LocusClient()

    def listar(
        self, status_servidor: str, params: dict[str, Any]
    ) -> tuple[Any, int]:
        """GET no LOCUS conforme status, sem repassar o param status."""
        path = self.PATH_POR_STATUS[status_servidor]
        params_locus = {
            chave: valor
            for chave, valor in _normalizar_params(params).items()
            if chave != "status"
        }
        logging.info(
            f"Listando servidores status={status_servidor} "
            f"params={params_locus}"
        )
        resposta = self.client.get(path, params=params_locus)
        corpo = resposta.json() if resposta.content else {}
        return corpo, resposta.status_code

    def listar_ativos(self, params: dict[str, Any]) -> tuple[Any, int]:
        """GET servidores ativos no LOCUS."""
        return self.listar(STATUS_ATIVO, params)

    def listar_vacanciados(self, params: dict[str, Any]) -> tuple[Any, int]:
        """GET servidores vacanciados no LOCUS."""
        return self.listar(STATUS_VACANCIADO, params)
