"""Views de candidatos do BFF (proxy para o MS-Candidatos).

Query params e corpos trazem dados pessoais e não vão ao log.
"""

import logging
from collections.abc import Callable
from typing import Any

from alvo.candidatos.serializers import (
    ConvocacaoCandidatosSerializer,
    DesconvocacaoCandidatosSerializer,
)
from alvo.candidatos.services import CandidatosService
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

TAG_HABILITADOS = "Candidatos habilitados"

PARAMETRO_CONCURSO = OpenApiParameter(
    "concurso_uuid",
    OpenApiTypes.UUID,
    required=True,
    description="UUID do concurso.",
)
PARAMETRO_CARGO = OpenApiParameter(
    "codigo_cargo", OpenApiTypes.STR, description="Código do cargo."
)
PARAMETROS_LISTAGEM = [
    OpenApiParameter(
        "concurso_uuid", OpenApiTypes.UUID, description="UUID do concurso."
    ),
    OpenApiParameter(
        "processo_uuid",
        OpenApiTypes.UUID,
        description="UUID do processo de convocação.",
    ),
    PARAMETRO_CARGO,
]
PARAMETROS_CALCULADOS = [
    PARAMETRO_CONCURSO,
    OpenApiParameter(
        "processo_uuid",
        OpenApiTypes.UUID,
        required=True,
        description="UUID do processo de convocação.",
    ),
    OpenApiParameter(
        "quantidade",
        OpenApiTypes.INT,
        required=True,
        description="Quantidade de candidatos a convocar.",
    ),
    PARAMETRO_CARGO,
]
PARAMETROS_REPOSICAO = [
    PARAMETRO_CONCURSO,
    PARAMETRO_CARGO,
    OpenApiParameter(
        "geral", OpenApiTypes.INT, description="Quantidade da lista geral."
    ),
    OpenApiParameter(
        "pcd", OpenApiTypes.INT, description="Quantidade da lista PCD."
    ),
    OpenApiParameter(
        "nna", OpenApiTypes.INT, description="Quantidade da lista NNA."
    ),
]
PARAMETROS_RECONVOCACAO = [
    PARAMETRO_CONCURSO,
    PARAMETRO_CARGO,
    OpenApiParameter(
        "quantidade",
        OpenApiTypes.INT,
        description="Quantidade de candidatos a convocar.",
    ),
]
PARAMETROS_MANDADO_JUDICIAL = [
    PARAMETRO_CONCURSO,
    PARAMETRO_CARGO,
    OpenApiParameter(
        "nome", OpenApiTypes.STR, description="Nome do candidato."
    ),
]

RESPOSTAS = {
    200: OpenApiResponse(
        OpenApiTypes.OBJECT,
        description="Corpo do MS-Candidatos, sem alteração.",
    ),
    400: OpenApiResponse(
        OpenApiTypes.OBJECT,
        description="Recusa do MS ou falha de integração.",
    ),
    403: OpenApiResponse(
        OpenApiTypes.OBJECT, description="Credencial recusada pelo MS."
    ),
}


def _descricao(metodo: str, caminho: str = "") -> str:
    """Descreve o repasse de uma rota para o OpenAPI."""
    return (
        "Repassa ao MS-Candidatos em "
        f"`{metodo} /api/v1/habilitados/{caminho}`."
    )


def _responder(
    request: Request, chamada: Callable[[], tuple[int, Any]], acao: str
) -> Response:
    """Registra a ação e responde com o corpo do MS ou com o erro."""
    logger.info(
        f"Solicitação para {acao} | method={request.method} "
        f"path={request.path} user={request.user}"
    )
    return responder_do_ms(
        chamada,
        detalhe_erro=f"Erro ao {acao} no MS-Candidatos",
        detalhe_inesperado=f"Erro inesperado ao {acao}.",
    )


class HabilitadosViewSet(viewsets.ViewSet):
    """Proxy de candidatos habilitados no MS-Candidatos."""

    parser_classes = [JSONParser]

    @extend_schema(
        tags=[TAG_HABILITADOS],
        summary="Lista candidatos habilitados",
        description=_descricao("GET"),
        operation_id="alvo_candidatos_habilitados_listar",
        parameters=PARAMETROS_LISTAGEM,
        responses=RESPOSTAS,
    )
    def list(self, request: Request) -> Response:
        """Repassa a listagem e os query params ao MS."""
        return _responder(
            request,
            lambda: CandidatosService().listar_habilitados(
                request.query_params
            ),
            "listar candidatos habilitados",
        )

    @extend_schema(
        tags=[TAG_HABILITADOS],
        summary="Calcula os candidatos de uma nova autorização",
        description=_descricao("GET", "calculados/"),
        operation_id="alvo_candidatos_habilitados_calculados",
        parameters=PARAMETROS_CALCULADOS,
        responses=RESPOSTAS,
    )
    @action(detail=False, methods=["get"], url_path="calculados")
    def calculados(self, request: Request) -> Response:
        """Repassa o cálculo da sequência de convocação ao MS."""
        return _responder(
            request,
            lambda: CandidatosService().listar_calculados(
                request.query_params
            ),
            "calcular candidatos habilitados",
        )

    @extend_schema(
        tags=[TAG_HABILITADOS],
        summary="Lista candidatos para reposição",
        description=_descricao("GET", "reposicao/"),
        operation_id="alvo_candidatos_habilitados_reposicao",
        parameters=PARAMETROS_REPOSICAO,
        responses=RESPOSTAS,
    )
    @action(detail=False, methods=["get"], url_path="reposicao")
    def reposicao(self, request: Request) -> Response:
        """Repassa a busca de candidatos para reposição ao MS."""
        return _responder(
            request,
            lambda: CandidatosService().listar_reposicao(request.query_params),
            "listar candidatos para reposição",
        )

    @extend_schema(
        tags=[TAG_HABILITADOS],
        summary="Lista candidatos para reconvocação",
        description=_descricao("GET", "reconvocacao/"),
        operation_id="alvo_candidatos_habilitados_reconvocacao",
        parameters=PARAMETROS_RECONVOCACAO,
        responses=RESPOSTAS,
    )
    @action(detail=False, methods=["get"], url_path="reconvocacao")
    def reconvocacao(self, request: Request) -> Response:
        """Repassa a busca de candidatos para reconvocação ao MS."""
        return _responder(
            request,
            lambda: CandidatosService().listar_reconvocacao(
                request.query_params
            ),
            "listar candidatos para reconvocação",
        )

    @extend_schema(
        tags=[TAG_HABILITADOS],
        summary="Lista candidatos com mandado judicial",
        description=_descricao("GET", "mandado-judicial/"),
        operation_id="alvo_candidatos_habilitados_mandado_judicial",
        parameters=PARAMETROS_MANDADO_JUDICIAL,
        responses=RESPOSTAS,
    )
    @action(detail=False, methods=["get"], url_path="mandado-judicial")
    def mandado_judicial(self, request: Request) -> Response:
        """Repassa a busca de candidatos com mandado judicial ao MS."""
        return _responder(
            request,
            lambda: CandidatosService().listar_mandado_judicial(
                request.query_params
            ),
            "listar candidatos com mandado judicial",
        )

    @extend_schema(
        tags=[TAG_HABILITADOS],
        summary="Convoca candidatos",
        description=_descricao("PATCH", "convocar/"),
        operation_id="alvo_candidatos_habilitados_convocar",
        request=ConvocacaoCandidatosSerializer,
        responses=RESPOSTAS,
    )
    @action(detail=False, methods=["patch"], url_path="convocar")
    def convocar(self, request: Request) -> Response:
        """Repassa a convocação de candidatos ao MS."""
        dados = request.data
        return _responder(
            request,
            lambda: CandidatosService().convocar(dados),
            "convocar candidatos",
        )

    @extend_schema(
        tags=[TAG_HABILITADOS],
        summary="Desconvoca os candidatos de um cargo do processo",
        description=_descricao("PATCH", "desconvocar/"),
        operation_id="alvo_candidatos_habilitados_desconvocar",
        request=DesconvocacaoCandidatosSerializer,
        responses=RESPOSTAS,
    )
    @action(detail=False, methods=["patch"], url_path="desconvocar")
    def desconvocar(self, request: Request) -> Response:
        """Repassa a desconvocação de candidatos ao MS."""
        dados = request.data
        return _responder(
            request,
            lambda: CandidatosService().desconvocar(dados),
            "desconvocar candidatos",
        )
