"""Views de processos de convocação do BFF (proxy para o MS)."""

import logging

from alvo.processos_convocacao.exceptions import (
    ProcessosConvocacaoServiceError,
)
from alvo.processos_convocacao.services import ProcessosConvocacaoService
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import (
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
)
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.response import Response

logger = logging.getLogger(__name__)

TAG_PROCESSOS_CONVOCACAO = "Processos de convocação"
REGEX_UUID = (
    r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
)

PARAMETROS_LISTAGEM = [
    OpenApiParameter("page", OpenApiTypes.INT, description="Página (1)."),
    OpenApiParameter(
        "page_size", OpenApiTypes.INT, description="Itens por página (10)."
    ),
    OpenApiParameter(
        "status",
        OpenApiTypes.STR,
        description="PENDENTE, EM_ANDAMENTO, FINALIZADO ou CANCELADO.",
    ),
    OpenApiParameter("concurso_uuid", OpenApiTypes.UUID),
    OpenApiParameter("cargo_uuid", OpenApiTypes.UUID),
    OpenApiParameter(
        "data_convocacao_inicio",
        OpenApiTypes.DATE,
        description="Data de convocação a partir de (inclusiva).",
    ),
    OpenApiParameter(
        "data_convocacao_fim",
        OpenApiTypes.DATE,
        description="Data de convocação até (inclusiva).",
    ),
    OpenApiParameter(
        "search",
        OpenApiTypes.STR,
        description="Busca no nome do concurso e na descrição.",
    ),
    OpenApiParameter(
        "ordering",
        OpenApiTypes.STR,
        description="data_convocacao, data_corte_vagas ou criado_em.",
    ),
    OpenApiParameter(
        "formato",
        OpenApiTypes.STR,
        description="select devolve a lista de opções, sem paginação.",
    ),
]

RESPOSTAS_PROXY = {
    200: OpenApiResponse(
        OpenApiTypes.OBJECT,
        description="Corpo do MS-ProcessosConvocacao, sem alteração.",
    ),
    400: OpenApiResponse(
        OpenApiTypes.OBJECT,
        description=(
            "Parâmetro recusado pelo MS (corpo do MS) ou falha de "
            "integração (corpo com detail)."
        ),
    ),
    403: OpenApiResponse(
        OpenApiTypes.OBJECT, description="Credencial recusada pelo MS."
    ),
}


class ProcessosConvocacaoViewSet(viewsets.ViewSet):
    """Proxy de processos de convocação no MS-ProcessosConvocacao."""

    lookup_field = "uuid"
    lookup_value_regex = REGEX_UUID

    @extend_schema(
        tags=[TAG_PROCESSOS_CONVOCACAO],
        summary="Lista processos de convocação",
        description=(
            "Repassa todos os query params ao MS-ProcessosConvocacao em "
            "`GET /api/v1/processos-convocacao/` e devolve o status e o "
            "corpo da resposta."
        ),
        operation_id="alvo_processos_convocacao_listar",
        parameters=PARAMETROS_LISTAGEM,
        responses={
            **RESPOSTAS_PROXY,
            404: OpenApiResponse(
                OpenApiTypes.OBJECT, description="Página inválida."
            ),
        },
    )
    def list(self, request: Request) -> Response:
        """Repassa a listagem e os query params ao MS."""
        logger.info(
            f"Listando processos de convocação | method={request.method} "
            f"path={request.path} params={request.query_params} "
            f"user={request.user}"
        )
        try:
            status_code, dados = ProcessosConvocacaoService().listar(
                request.query_params
            )
        except ProcessosConvocacaoServiceError as exc:
            logger.exception(
                "Erro ao listar processos de convocação no MS: %s", exc
            )
            return Response(
                {
                    "detail": (
                        "Erro ao listar processos de convocação no "
                        "MS-ProcessosConvocacao"
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as exc:
            logger.exception(
                "Erro inesperado ao listar processos de convocação: %s", exc
            )
            return Response(
                {
                    "detail": (
                        "Erro inesperado ao listar processos de convocação."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(dados, status=status_code)

    @extend_schema(
        tags=[TAG_PROCESSOS_CONVOCACAO],
        summary="Lista os filtros de processos de convocação",
        description=(
            "Repassa ao MS-ProcessosConvocacao em "
            "`GET /api/v1/processos-convocacao/filtros/` e devolve "
            "concursos, cargos e tipos de escolha."
        ),
        operation_id="alvo_processos_convocacao_filtros",
        responses=RESPOSTAS_PROXY,
    )
    @action(detail=False, methods=["get"], url_path="filtros")
    def filtros(self, request: Request) -> Response:
        """Repassa a consulta de filtros ao MS."""
        logger.info(
            "Listando filtros de processos de convocação | "
            f"method={request.method} path={request.path} "
            f"user={request.user}"
        )
        try:
            status_code, dados = ProcessosConvocacaoService().listar_filtros()
        except ProcessosConvocacaoServiceError as exc:
            logger.exception(
                "Erro ao listar filtros de processos de convocação: %s", exc
            )
            return Response(
                {
                    "detail": (
                        "Erro ao listar filtros de processos de convocação "
                        "no MS-ProcessosConvocacao"
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as exc:
            logger.exception(
                "Erro inesperado ao listar filtros de processos de "
                "convocação: %s",
                exc,
            )
            return Response(
                {
                    "detail": (
                        "Erro inesperado ao listar filtros de processos de "
                        "convocação."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(dados, status=status_code)
