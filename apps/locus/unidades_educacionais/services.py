"""Serviços de unidades educacionais do LOCUS-BACKEND."""

from typing import Any

from locus.clients import LocusClient


def _normalizar_params(params: dict[str, Any]) -> dict[str, Any]:
    """Normaliza QueryDict/MultiValueDict para o cliente HTTP."""
    if hasattr(params, "lists"):
        return {
            chave: valores if len(valores) > 1 else valores[0]
            for chave, valores in params.lists()
        }
    return dict(params)


class UnidadesEducacionaisService:
    """Orquestra GETs de unidades educacionais."""

    PATH = "/api/v1/unidades-educacionais/"

    def __init__(self, client: LocusClient | None = None) -> None:
        """Recebe o client HTTP do LOCUS (ou cria o padrão)."""
        self.client = client or LocusClient()

    def listar(self, params: dict[str, Any]) -> tuple[Any, int]:
        """GET unidades educacionais no LOCUS, repassando todos os params."""
        resposta = self.client.get(
            self.PATH, params=_normalizar_params(params)
        )
        corpo = resposta.json() if resposta.content else {}
        return corpo, resposta.status_code
