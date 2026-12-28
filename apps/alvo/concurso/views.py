"""Views de concursos do BFF (proxy para o MS-ProcessosConcursos)."""

import logging
from collections.abc import Callable
from typing import Any

from alvo.concurso.services import ConcursoService
from alvo.views import responder_do_ms
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import (
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
)
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.parsers import JSONParser
from rest_framework.request import Request
from rest_framework.response import Response

logger = logging.getLogger(__name__)

TAG_CONCURSOS = "Concursos"
TAG_CARGOS = "Cargos"
TAG_AUTORIZACOES = "Autorizações publicadas"

REGEX_UUID = (
    r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
)
PARAMETRO_UUID = OpenApiParameter(
    "uuid", OpenApiTypes.UUID, OpenApiParameter.PATH
)
RESPOSTAS = {
    200: OpenApiResponse(
        OpenApiTypes.OBJECT, description="Status e corpo do MS."
    ),
    400: OpenApiResponse(
        OpenApiTypes.OBJECT,
        description="Recusa do MS ou falha de integração.",
    ),
}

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


def _responder(chamada: Callable[[], tuple[int, Any]], acao: str) -> Response:
    """Responde com o corpo do MS ou com o erro da ação."""
    return responder_do_ms(
        chamada,
        detalhe_erro=f"Erro ao {acao} no MS-ProcessosConcursos",
        detalhe_inesperado=f"Erro inesperado ao {acao}.",
    )


class ConcursosViewSet(viewsets.ViewSet):
    """Proxy de concursos no MS-ProcessosConcursos."""

    lookup_field = "uuid"
    lookup_value_regex = REGEX_UUID
    parser_classes = [JSONParser]

    @extend_schema(
        tags=[TAG_CONCURSOS],
        summary="Lista concursos",
        description=(
            "Repassa todos os query params ao MS-ProcessosConcursos em "
            "`GET /api/v1/concursos/` e devolve o status e o corpo da "
            "resposta."
        ),
        operation_id="alvo_concurso_listar",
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
            lambda: ConcursoService().listar(request.query_params),
            detalhe_erro=("Erro ao listar concursos no MS-ProcessosConcursos"),
            detalhe_inesperado="Erro inesperado ao listar concursos.",
        )

    @extend_schema(
        tags=[TAG_CONCURSOS],
        summary="Detalha um concurso",
        operation_id="alvo_concurso_detalhar",
        parameters=[PARAMETRO_UUID],
        responses=RESPOSTAS,
    )
    def retrieve(self, request: Request, uuid: str) -> Response:
        """Detalha um concurso via MS."""
        logger.info(
            f"Detalha um concurso | path={request.path} user={request.user}"
        )
        return _responder(
            lambda: ConcursoService().detalhar(uuid),
            "consultar concurso",
        )

    @extend_schema(
        tags=[TAG_CONCURSOS],
        summary="Cria um concurso",
        operation_id="alvo_concurso_criar",
        request=OpenApiTypes.OBJECT,
        responses=RESPOSTAS,
    )
    def create(self, request: Request) -> Response:
        """Cria um concurso via MS."""
        logger.info(
            f"Cria um concurso | path={request.path} user={request.user}"
        )
        return _responder(
            lambda: ConcursoService().criar(request.data),
            "criar concurso",
        )

    @extend_schema(
        tags=[TAG_CONCURSOS],
        summary="Atualiza um concurso",
        operation_id="alvo_concurso_atualizar",
        parameters=[PARAMETRO_UUID],
        request=OpenApiTypes.OBJECT,
        responses=RESPOSTAS,
    )
    def partial_update(self, request: Request, uuid: str) -> Response:
        """Atualiza um concurso via MS."""
        logger.info(
            "Atualiza um concurso | "
            f"path={request.path} user={request.user}"
        )
        return _responder(
            lambda: ConcursoService().atualizar(uuid, request.data),
            "atualizar concurso",
        )


class CargosViewSet(viewsets.ViewSet):
    """Proxy de cargos no MS-ProcessosConcursos."""

    @extend_schema(
        tags=[TAG_CARGOS],
        summary="Lista cargos",
        operation_id="alvo_cargos_listar",
        responses=RESPOSTAS,
    )
    def list(self, request: Request) -> Response:
        """Lista cargos via MS."""
        logger.info(
            "Lista cargos | " f"path={request.path} user={request.user}"
        )
        return _responder(
            lambda: ConcursoService().listar_cargos(request.query_params),
            "listar cargos",
        )

    @extend_schema(
        tags=[TAG_CARGOS],
        summary="Lista cargos com autorizações",
        operation_id="alvo_cargos_autorizacoes",
        responses=RESPOSTAS,
    )
    @action(detail=False, url_path="autorizacoes-publicadas")
    def autorizacoes_publicadas(self, request: Request) -> Response:
        """Lista cargos com autorizações via MS."""
        logger.info(
            "Lista cargos com autorizações | "
            f"path={request.path} user={request.user}"
        )
        return _responder(
            lambda: ConcursoService().listar_cargos_com_autorizacoes(
                request.query_params
            ),
            "listar cargos com autorizações",
        )


class AutorizacoesPublicadasViewSet(viewsets.ViewSet):
    """Proxy de autorizações publicadas no MS-ProcessosConcursos."""

    lookup_field = "uuid"
    lookup_value_regex = REGEX_UUID
    parser_classes = [JSONParser]

    @extend_schema(
        tags=[TAG_AUTORIZACOES],
        summary="Lista autorizações publicadas",
        operation_id="alvo_autorizacoes_listar",
        responses=RESPOSTAS,
    )
    def list(self, request: Request) -> Response:
        """Lista autorizações publicadas via MS."""
        logger.info(
            "Lista autorizações publicadas | "
            f"path={request.path} user={request.user}"
        )
        return _responder(
            lambda: ConcursoService().listar_autorizacoes(
                request.query_params
            ),
            "listar autorizações publicadas",
        )

    @extend_schema(
        tags=[TAG_AUTORIZACOES],
        summary="Cria uma autorização publicada",
        operation_id="alvo_autorizacoes_criar",
        request=OpenApiTypes.OBJECT,
        responses=RESPOSTAS,
    )
    def create(self, request: Request) -> Response:
        """Cria uma autorização publicada via MS."""
        logger.info(
            "Cria uma autorização publicada | "
            f"path={request.path} user={request.user}"
        )
        return _responder(
            lambda: ConcursoService().criar_autorizacao(request.data),
            "criar autorização publicada",
        )

    @extend_schema(
        tags=[TAG_AUTORIZACOES],
        summary="Atualiza uma autorização publicada",
        operation_id="alvo_autorizacoes_atualizar",
        parameters=[PARAMETRO_UUID],
        request=OpenApiTypes.OBJECT,
        responses=RESPOSTAS,
    )
    def partial_update(self, request: Request, uuid: str) -> Response:
        """Atualiza uma autorização publicada via MS."""
        logger.info(
            "Atualiza uma autorização publicada | "
            f"path={request.path} user={request.user}"
        )
        return _responder(
            lambda: ConcursoService().atualizar_autorizacao(
                uuid, request.data
            ),
            "atualizar autorização publicada",
        )

    @extend_schema(
        tags=[TAG_AUTORIZACOES],
        summary="Exclui uma autorização publicada",
        operation_id="alvo_autorizacoes_excluir",
        parameters=[PARAMETRO_UUID],
        responses=RESPOSTAS,
    )
    def destroy(self, request: Request, uuid: str) -> Response:
        """Exclui uma autorização publicada via MS."""
        logger.info(
            "Exclui uma autorização publicada | "
            f"path={request.path} user={request.user}"
        )
        return _responder(
            lambda: ConcursoService().excluir_autorizacao(uuid),
            "excluir autorização publicada",
        )
