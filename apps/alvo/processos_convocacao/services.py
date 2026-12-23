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

    def detalhar(self, uuid: str) -> tuple[int, Any]:
        """GET em /api/v1/processos-convocacao/<uuid>/."""
        return self._repassar(
            "get",
            self._path_processo(uuid),
            contexto=f"Consultando processo de convocação | uuid={uuid}",
        )

    def criar(self, dados: Any) -> tuple[int, Any]:
        """POST em /api/v1/processos-convocacao/."""
        return self._repassar(
            "post",
            self.PATH_PROCESSOS,
            dados=dados,
            contexto="Criando processo de convocação",
        )

    def atualizar(self, uuid: str, dados: Any) -> tuple[int, Any]:
        """PATCH em /api/v1/processos-convocacao/<uuid>/."""
        return self._repassar(
            "patch",
            self._path_processo(uuid),
            dados=dados,
            contexto=f"Atualizando processo de convocação | uuid={uuid}",
        )

    def atualizar_passo(self, uuid: str, dados: Any) -> tuple[int, Any]:
        """PATCH em /api/v1/processos-convocacao/<uuid>/passo/."""
        return self._repassar(
            "patch",
            f"{self._path_processo(uuid)}passo/",
            dados=dados,
            contexto=(
                f"Atualizando passo do processo de convocação | uuid={uuid}"
            ),
        )

    def _path_processo(self, uuid: str) -> str:
        """Monta o caminho de um processo no MS."""
        return f"{self.PATH_PROCESSOS}{uuid}/"
