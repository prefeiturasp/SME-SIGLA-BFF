"""Serviços de processos de convocação do MS-ProcessosConvocacao."""

from typing import Any

from alvo.processos_convocacao.exceptions import (
    ProcessosConvocacaoServiceError,
)
from alvo.services import AlvoService


class ProcessosConvocacaoService(AlvoService):
    """Orquestra chamadas de processos de convocação no MS."""

    NOME_SERVICO = "MS-ProcessosConvocacao"
    CONFIG_URL = "PROCESSOS_CONVOCACAO_API_URL"
    CONFIG_API_KEY = "PROCESSOS_CONVOCACAO_API_KEY"
    erro = ProcessosConvocacaoServiceError

    PATH_PROCESSOS = "/api/v1/processos-convocacao/"

    def listar(self, params: Any) -> tuple[int, Any]:
        """GET em /api/v1/processos-convocacao/ com os query params."""
        return self._repassar(
            "get",
            self.PATH_PROCESSOS,
            params=params,
            contexto="Listando processos de convocação",
        )

    def listar_filtros(self) -> tuple[int, Any]:
        """GET em /api/v1/processos-convocacao/filtros/."""
        return self._repassar(
            "get",
            f"{self.PATH_PROCESSOS}filtros/",
            contexto="Listando filtros de processos de convocação",
        )
