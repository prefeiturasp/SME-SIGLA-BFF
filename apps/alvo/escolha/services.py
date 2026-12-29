"""Serviços de escolha de vagas do MS-Escolha."""

from typing import Any

from alvo.escolha.exceptions import EscolhaServiceError
from alvo.services import AlvoService


class EscolhaService(AlvoService):
    """Orquestra chamadas ao MS-Escolha."""

    NOME_SERVICO = "MS-Escolha"
    CONFIG_URL = "ESCOLHAS_API_URL"
    CONFIG_API_KEY = "ESCOLHAS_API_KEY"
    erro = EscolhaServiceError

    PATH_VAGAS_ESCOLAS = "/api/v1/vagas-escolas/"

    def listar_vagas_escolas(self, params: Any) -> tuple[int, Any]:
        """GET em /api/v1/vagas-escolas/ com os query params."""
        return self._repassar(
            "get",
            self.PATH_VAGAS_ESCOLAS,
            params=params,
            contexto="Listando vagas das escolas",
        )
