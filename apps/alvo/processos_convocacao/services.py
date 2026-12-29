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
            f"{self.PATH_PROCESSOS}{uuid}/",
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
            f"{self.PATH_PROCESSOS}{uuid}/",
            dados=dados,
            contexto=f"Atualizando processo de convocação | uuid={uuid}",
        )

    def atualizar_passo(self, uuid: str, dados: Any) -> tuple[int, Any]:
        """PATCH em /api/v1/processos-convocacao/<uuid>/passo/."""
        return self._repassar(
            "patch",
            f"{self.PATH_PROCESSOS}{uuid}/passo/",
            dados=dados,
            contexto=(
                f"Atualizando passo do processo de convocação | uuid={uuid}"
            ),
        )

    def listar_cargos(self, uuid: str) -> tuple[int, Any]:
        """GET em /api/v1/processos-convocacao/<uuid>/cargos/."""
        return self._repassar(
            "get",
            f"{self.PATH_PROCESSOS}{uuid}/cargos/",
            contexto=f"Listando cargos do processo | uuid={uuid}",
        )

    def salvar_cargos(self, uuid: str, dados: Any) -> tuple[int, Any]:
        """POST em /api/v1/processos-convocacao/<uuid>/cargos/."""
        return self._repassar(
            "post",
            f"{self.PATH_PROCESSOS}{uuid}/cargos/",
            dados=dados,
            contexto=f"Salvando cargos do processo | uuid={uuid}",
        )

    def excluir_cargo(self, uuid: str, cargo_uuid: str) -> tuple[int, Any]:
        """DELETE em /api/v1/processos-convocacao/<uuid>/cargos/<cargo>/."""
        return self._repassar(
            "delete",
            f"{self.PATH_PROCESSOS}{uuid}/cargos/{cargo_uuid}/",
            contexto=(
                f"Excluindo cargo do processo | uuid={uuid} "
                f"cargo_uuid={cargo_uuid}"
            ),
        )
