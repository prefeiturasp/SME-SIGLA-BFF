"""Serviços de candidatos do MS-Candidatos."""

from typing import Any

from alvo.candidatos.exceptions import CandidatosServiceError
from alvo.services import AlvoService


class CandidatosService(AlvoService):
    """Orquestra chamadas ao MS-Candidatos.

    As respostas trazem dados pessoais (nome, CPF), por isso não vão ao log.
    """

    NOME_SERVICO = "MS-Candidatos"
    CONFIG_URL = "CANDIDATOS_API_URL"
    CONFIG_API_KEY = "CANDIDATOS_API_KEY"
    REGISTRAR_DADOS = False
    erro = CandidatosServiceError

    PATH_HABILITADOS = "/api/v1/habilitados/"

    def listar_habilitados(self, params: Any) -> tuple[int, Any]:
        """GET em /api/v1/habilitados/ com os query params."""
        return self._repassar(
            "get",
            self.PATH_HABILITADOS,
            params=params,
            contexto="Listando candidatos habilitados",
        )

    def listar_calculados(self, params: Any) -> tuple[int, Any]:
        """GET em /api/v1/habilitados/calculados/ com os query params."""
        return self._repassar(
            "get",
            f"{self.PATH_HABILITADOS}calculados/",
            params=params,
            contexto="Calculando candidatos habilitados",
        )

    def listar_reposicao(self, params: Any) -> tuple[int, Any]:
        """GET em /api/v1/habilitados/reposicao/ com os query params."""
        return self._repassar(
            "get",
            f"{self.PATH_HABILITADOS}reposicao/",
            params=params,
            contexto="Listando candidatos para reposição",
        )

    def listar_reconvocacao(self, params: Any) -> tuple[int, Any]:
        """GET em /api/v1/habilitados/reconvocacao/ com os query params."""
        return self._repassar(
            "get",
            f"{self.PATH_HABILITADOS}reconvocacao/",
            params=params,
            contexto="Listando candidatos para reconvocação",
        )

    def listar_mandado_judicial(self, params: Any) -> tuple[int, Any]:
        """GET em /api/v1/habilitados/mandado-judicial/ com os params."""
        return self._repassar(
            "get",
            f"{self.PATH_HABILITADOS}mandado-judicial/",
            params=params,
            contexto="Listando candidatos com mandado judicial",
        )

    def convocar(self, dados: Any) -> tuple[int, Any]:
        """PATCH em /api/v1/habilitados/convocar/."""
        return self._repassar(
            "patch",
            f"{self.PATH_HABILITADOS}convocar/",
            dados=dados,
            contexto="Convocando candidatos",
        )

    def desconvocar(self, dados: Any) -> tuple[int, Any]:
        """PATCH em /api/v1/habilitados/desconvocar/."""
        return self._repassar(
            "patch",
            f"{self.PATH_HABILITADOS}desconvocar/",
            dados=dados,
            contexto="Desconvocando candidatos",
        )
