"""Views de concursos do BFF (proxy para o MS-ProcessosConcursos)."""

import logging

from alvo.processos_concursos.services import ProcessosConcursosService
from alvo.views import responder_do_ms
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import (
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
)
from rest_framework import viewsets
from rest_framework.request import Request
from rest_framework.response import Response

logger = logging.getLogger(__name__)

TAG_CONCURSOS = "Concursos"

PARAMETROS_LISTAGEM = [
    OpenApiParameter(
        "formato",
        OpenApiTypes.STR,
        description="select devolve a lista de opções, sem paginação.",
    ),
    OpenApiParameter("page", OpenApiTypes.INT, description="Página (1)."),
    OpenApiParameter(
        "page_size", OpenApiTypes.INT, description="Itens por página (10)."
    ),
    OpenApiParameter("status", OpenApiTypes.STR, description="ATIVO/INATIVO."),
    OpenApiParameter(
        "situacao__in",
        OpenApiTypes.STR,
        description="Situações separadas por vírgula.",
    ),
    OpenApiParameter("nome", OpenApiTypes.STR),
    OpenApiParameter("numero_processo", OpenApiTypes.STR),
    OpenApiParameter(
        "search", OpenApiTypes.STR, description="Busca no nome do concurso."
    ),
    OpenApiParameter(
        "ordering", OpenApiTypes.STR, description="nome ou criado_em."
    ),
]


class ConcursosViewSet(viewsets.ViewSet):
    """Proxy de concursos no MS-ProcessosConcursos."""

    @extend_schema(
        tags=[TAG_CONCURSOS],
        summary="Lista concursos",
        description=(
            "Repassa todos os query params ao MS-ProcessosConcursos em "
            "`GET /api/v1/concursos/` e devolve o status e o corpo da "
            "resposta."
        ),
        operation_id="alvo_processos_concursos_listar",
        parameters=PARAMETROS_LISTAGEM,
        responses={
            200: OpenApiResponse(
                OpenApiTypes.OBJECT,
                description="Corpo do MS-ProcessosConcursos, sem alteração.",
            ),
            400: OpenApiResponse(
                OpenApiTypes.OBJECT,
                description=(
                    "Parâmetro recusado pelo MS (corpo do MS) ou falha de "
                    "integração (corpo com detail)."
                ),
            ),
        },
    )
    def list(self, request: Request) -> Response:
        """Repassa a listagem e os query params ao MS."""
        logger.info(
            f"Listando concursos | path={request.path} "
            f"params={request.query_params} user={request.user}"
        )
        return responder_do_ms(
            lambda: ProcessosConcursosService().listar(request.query_params),
            detalhe_erro=("Erro ao listar concursos no MS-ProcessosConcursos"),
            detalhe_inesperado="Erro inesperado ao listar concursos.",
        )
