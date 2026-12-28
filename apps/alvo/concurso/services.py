"""Serviços de concursos do MS-ProcessosConcursos."""

from typing import Any

from alvo.concurso.exceptions import ConcursoServiceError
from alvo.services import AlvoService


class ConcursoService(AlvoService):
    """Orquestra chamadas ao MS-ProcessosConcursos."""

    NOME_SERVICO = "MS-ProcessosConcursos"
    CONFIG_URL = "CONCURSOS_API_URL"
    CONFIG_API_KEY = "CONCURSOS_API_KEY"
    erro = ConcursoServiceError

    PATH_CONCURSOS = "/api/v1/concursos/"

    def listar(self, params: Any) -> tuple[int, Any]:
        """GET em /api/v1/concursos/ com os query params."""
        return self._repassar(
            "get",
            self.PATH_CONCURSOS,
            params=params,
            contexto="Listando concursos",
        )

    PATH_CARGOS = "/api/v1/cargos/"
    PATH_AUTORIZACOES = "/api/v1/autorizacoes-publicadas/"

    def detalhar(self, uuid: str) -> tuple[int, Any]:
        """GET em /api/v1/concursos/{uuid}/."""
        return self._repassar(
            "get",
            f"{self.PATH_CONCURSOS}{uuid}/",
            contexto="Consultando concurso",
        )

    def criar(self, dados: Any) -> tuple[int, Any]:
        """POST em /api/v1/concursos/."""
        return self._repassar(
            "post",
            self.PATH_CONCURSOS,
            dados=dados,
            contexto="Criando concurso",
        )

    def atualizar(self, uuid: str, dados: Any) -> tuple[int, Any]:
        """PATCH em /api/v1/concursos/{uuid}/."""
        return self._repassar(
            "patch",
            f"{self.PATH_CONCURSOS}{uuid}/",
            dados=dados,
            contexto="Atualizando concurso",
        )

    def listar_cargos(self, params: Any) -> tuple[int, Any]:
        """GET em /api/v1/cargos/."""
        return self._repassar(
            "get",
            self.PATH_CARGOS,
            params=params,
            contexto="Listando cargos",
        )

    def listar_cargos_com_autorizacoes(self, params: Any) -> tuple[int, Any]:
        """GET em /api/v1/cargos/autorizacoes-publicadas/."""
        return self._repassar(
            "get",
            f"{self.PATH_CARGOS}autorizacoes-publicadas/",
            params=params,
            contexto="Listando cargos com autorizações publicadas",
        )

    def listar_autorizacoes(self, params: Any) -> tuple[int, Any]:
        """GET em /api/v1/autorizacoes-publicadas/."""
        return self._repassar(
            "get",
            self.PATH_AUTORIZACOES,
            params=params,
            contexto="Listando autorizações publicadas",
        )

    def criar_autorizacao(self, dados: Any) -> tuple[int, Any]:
        """POST em /api/v1/autorizacoes-publicadas/."""
        return self._repassar(
            "post",
            self.PATH_AUTORIZACOES,
            dados=dados,
            contexto="Criando autorização publicada",
        )

    def atualizar_autorizacao(self, uuid: str, dados: Any) -> tuple[int, Any]:
        """PATCH em /api/v1/autorizacoes-publicadas/{uuid}/."""
        return self._repassar(
            "patch",
            f"{self.PATH_AUTORIZACOES}{uuid}/",
            dados=dados,
            contexto="Atualizando autorização publicada",
        )

    def excluir_autorizacao(self, uuid: str) -> tuple[int, Any]:
        """DELETE em /api/v1/autorizacoes-publicadas/{uuid}/."""
        status_code, corpo = self._repassar(
            "delete",
            f"{self.PATH_AUTORIZACOES}{uuid}/",
            contexto="Excluindo autorização publicada",
        )
        return status_code, None if status_code == 204 else corpo
