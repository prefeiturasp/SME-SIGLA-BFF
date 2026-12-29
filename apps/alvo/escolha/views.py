"""Views de escolha de vagas do BFF (proxy para o MS-Escolha)."""

import logging

from alvo.escolha.services import EscolhaService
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

TAG_ESCOLHA = "Escolha de vagas"

PARAMETROS_VAGAS = [
    OpenApiParameter(
        "processo_uuid",
        OpenApiTypes.UUID,
        description="Vagas do lote mais recente do processo de convocação.",
    ),
    OpenApiParameter(
        "cargo_codigo", OpenApiTypes.INT, description="Código do cargo."
    ),
    OpenApiParameter(
        "escola__codigo_eol",
        OpenApiTypes.STR,
        description="Código EOL da escola.",
    ),
    OpenApiParameter(
        "escola__dre__codigo", OpenApiTypes.STR, description="Código da DRE."
    ),
]


class VagasEscolasViewSet(viewsets.ViewSet):
    """Proxy de vagas das escolas no MS-Escolha."""

    @extend_schema(
        tags=[TAG_ESCOLHA],
        summary="Lista as vagas das escolas",
        description=(
            "Repassa todos os query params ao MS-Escolha em "
            "`GET /api/v1/vagas-escolas/` e devolve o status e o corpo da "
            "resposta."
        ),
        operation_id="alvo_escolha_listar_vagas_escolas",
        parameters=PARAMETROS_VAGAS,
        responses={
            200: OpenApiResponse(
                OpenApiTypes.OBJECT,
                description="Corpo do MS-Escolha, sem alteração.",
            ),
            400: OpenApiResponse(
                OpenApiTypes.OBJECT,
                description="Recusa do MS ou falha de integração.",
            ),
        },
    )
    def list(self, request: Request) -> Response:
        """Repassa a listagem e os query params ao MS."""
        logger.info(
            f"Listando vagas das escolas | path={request.path} "
            f"params={request.query_params} user={request.user}"
        )
        return responder_do_ms(
            lambda: EscolhaService().listar_vagas_escolas(
                request.query_params
            ),
            detalhe_erro="Erro ao listar vagas das escolas no MS-Escolha",
            detalhe_inesperado="Erro inesperado ao listar vagas das escolas.",
        )
