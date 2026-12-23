"""Serviços de concursos do MS-ProcessosConcursos."""

from typing import Any

from alvo.processos_concursos.exceptions import ProcessosConcursosServiceError
from alvo.services import AlvoService


class ProcessosConcursosService(AlvoService):
    """Orquestra chamadas ao MS-ProcessosConcursos."""

    NOME_SERVICO = "MS-ProcessosConcursos"
    CONFIG_URL = "CONCURSOS_API_URL"
    CONFIG_API_KEY = "CONCURSOS_API_KEY"
    erro = ProcessosConcursosServiceError

    PATH_CONCURSOS = "/api/v1/concursos/"

    def listar(self, params: Any) -> tuple[int, Any]:
        """GET em /api/v1/concursos/ com os query params."""
        return self._repassar(
            "get",
            self.PATH_CONCURSOS,
            params=params,
            contexto="Listando concursos",
        )
