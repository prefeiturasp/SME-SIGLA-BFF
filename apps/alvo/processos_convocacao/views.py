"""Views de processos de convocação do BFF (proxy para o MS)."""

import logging
from collections.abc import Callable
from typing import Any

from alvo.processos_convocacao.serializers import (
    AtualizacaoProcessoConvocacaoSerializer,
    CargosDoProcessoSerializer,
    CriacaoProcessoConvocacaoSerializer,
    PassoProcessoConvocacaoSerializer,
)
from alvo.processos_convocacao.services import ProcessosConvocacaoService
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

PARAMETRO_UUID = OpenApiParameter(
    "uuid",
    OpenApiTypes.UUID,
    OpenApiParameter.PATH,
    description="UUID do processo de convocação.",
)
PARAMETRO_CARGO_UUID = OpenApiParameter(
    "cargo_uuid",
    OpenApiTypes.UUID,
    OpenApiParameter.PATH,
    description="UUID do vínculo entre o cargo e o processo.",
)

CORPO_DO_MS = OpenApiResponse(
    OpenApiTypes.OBJECT,
    description="Corpo do MS-ProcessosConvocacao, sem alteração.",
)
RESPOSTAS_ERRO = {
    400: OpenApiResponse(
        OpenApiTypes.OBJECT,
        description=(
            "Dado recusado pelo MS (corpo do MS) ou falha de integração "
            "(corpo com detail)."
        ),
    ),
    403: OpenApiResponse(
        OpenApiTypes.OBJECT, description="Credencial recusada pelo MS."
    ),
}
RESPOSTAS_PROXY = {200: CORPO_DO_MS, **RESPOSTAS_ERRO}
NAO_ENCONTRADO = OpenApiResponse(
    OpenApiTypes.OBJECT, description="Processo não encontrado."
)


def _responder(chamada: Callable[[], tuple[int, Any]], acao: str) -> Response:
    """Responde com o corpo do MS ou com o erro da ação."""
    return responder_do_ms(
        chamada,
        detalhe_erro=f"Erro ao {acao} no MS-ProcessosConvocacao",
        detalhe_inesperado=f"Erro inesperado ao {acao}.",
    )


class ProcessosConvocacaoViewSet(viewsets.ViewSet):
    """Proxy de processos de convocação no MS-ProcessosConvocacao."""

    lookup_field = "uuid"
    lookup_value_regex = REGEX_UUID
    parser_classes = [JSONParser]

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
        return _responder(
            lambda: ProcessosConvocacaoService().listar(request.query_params),
            "listar processos de convocação",
        )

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
        return _responder(
            lambda: ProcessosConvocacaoService().listar_filtros(),
            "listar filtros de processos de convocação",
        )

    @extend_schema(
        tags=[TAG_PROCESSOS_CONVOCACAO],
        summary="Detalha um processo de convocação",
        description=(
            "Repassa ao MS-ProcessosConvocacao em "
            "`GET /api/v1/processos-convocacao/{uuid}/`."
        ),
        operation_id="alvo_processos_convocacao_detalhar",
        parameters=[PARAMETRO_UUID],
        responses={**RESPOSTAS_PROXY, 404: NAO_ENCONTRADO},
    )
    def retrieve(self, request: Request, uuid: str) -> Response:
        """Repassa a consulta de um processo ao MS."""
        logger.info(
            f"Consultando processo de convocação | path={request.path} "
            f"uuid={uuid} user={request.user}"
        )
        return _responder(
            lambda: ProcessosConvocacaoService().detalhar(uuid),
            "consultar processo de convocação",
        )

    @extend_schema(
        tags=[TAG_PROCESSOS_CONVOCACAO],
        summary="Cria um processo de convocação",
        description=(
            "Repassa o corpo ao MS-ProcessosConvocacao em "
            "`POST /api/v1/processos-convocacao/`."
        ),
        operation_id="alvo_processos_convocacao_criar",
        request=CriacaoProcessoConvocacaoSerializer,
        responses={201: CORPO_DO_MS, **RESPOSTAS_ERRO},
    )
    def create(self, request: Request) -> Response:
        """Repassa a criação ao MS."""
        logger.info(
            f"Criando processo de convocação | path={request.path} "
            f"user={request.user}"
        )
        dados = request.data
        return _responder(
            lambda: ProcessosConvocacaoService().criar(dados),
            "criar processo de convocação",
        )

    @extend_schema(
        tags=[TAG_PROCESSOS_CONVOCACAO],
        summary="Atualiza um processo de convocação",
        description=(
            "Repassa o corpo ao MS-ProcessosConvocacao em "
            "`PATCH /api/v1/processos-convocacao/{uuid}/`. O passo é "
            "atualizado na rota própria."
        ),
        operation_id="alvo_processos_convocacao_atualizar",
        parameters=[PARAMETRO_UUID],
        request=AtualizacaoProcessoConvocacaoSerializer,
        responses={**RESPOSTAS_PROXY, 404: NAO_ENCONTRADO},
    )
    def partial_update(self, request: Request, uuid: str) -> Response:
        """Repassa a atualização parcial ao MS."""
        logger.info(
            f"Atualizando processo de convocação | path={request.path} "
            f"uuid={uuid} user={request.user}"
        )
        dados = request.data
        return _responder(
            lambda: ProcessosConvocacaoService().atualizar(uuid, dados),
            "atualizar processo de convocação",
        )

    @extend_schema(
        tags=[TAG_PROCESSOS_CONVOCACAO],
        summary="Atualiza o passo de um processo de convocação",
        description=(
            "Repassa o corpo ao MS-ProcessosConvocacao em "
            "`PATCH /api/v1/processos-convocacao/{uuid}/passo/`."
        ),
        operation_id="alvo_processos_convocacao_atualizar_passo",
        parameters=[PARAMETRO_UUID],
        request=PassoProcessoConvocacaoSerializer,
        responses={**RESPOSTAS_PROXY, 404: NAO_ENCONTRADO},
    )
    @action(detail=True, methods=["patch"], url_path="passo")
    def atualizar_passo(self, request: Request, uuid: str) -> Response:
        """Repassa a atualização do passo ao MS."""
        logger.info(
            "Atualizando passo do processo de convocação | "
            f"path={request.path} uuid={uuid} user={request.user}"
        )
        dados = request.data
        return _responder(
            lambda: ProcessosConvocacaoService().atualizar_passo(uuid, dados),
            "atualizar o passo do processo de convocação",
        )

    @extend_schema(
        tags=[TAG_PROCESSOS_CONVOCACAO],
        summary="Lista os cargos de um processo de convocação",
        description=(
            "Repassa ao MS-ProcessosConvocacao em "
            "`GET /api/v1/processos-convocacao/{uuid}/cargos/`."
        ),
        operation_id="alvo_processos_convocacao_listar_cargos",
        parameters=[PARAMETRO_UUID],
        responses={**RESPOSTAS_PROXY, 404: NAO_ENCONTRADO},
    )
    @action(detail=True, methods=["get"], url_path="cargos")
    def cargos(self, request: Request, uuid: str) -> Response:
        """Repassa a listagem de cargos do processo ao MS."""
        logger.info(
            f"Listando cargos do processo | path={request.path} "
            f"uuid={uuid} user={request.user}"
        )
        return _responder(
            lambda: ProcessosConvocacaoService().listar_cargos(uuid),
            "listar cargos do processo de convocação",
        )

    @extend_schema(
        tags=[TAG_PROCESSOS_CONVOCACAO],
        summary="Salva os cargos de um processo de convocação",
        description=(
            "Repassa o corpo ao MS-ProcessosConvocacao em "
            "`POST /api/v1/processos-convocacao/{uuid}/cargos/`. A lista "
            "substitui os cargos atuais do processo."
        ),
        operation_id="alvo_processos_convocacao_salvar_cargos",
        parameters=[PARAMETRO_UUID],
        request=CargosDoProcessoSerializer,
        responses={
            **RESPOSTAS_PROXY,
            207: OpenApiResponse(
                OpenApiTypes.OBJECT,
                description="Parte dos cargos não pôde ser processada.",
            ),
            404: NAO_ENCONTRADO,
        },
    )
    @cargos.mapping.post
    def salvar_cargos(self, request: Request, uuid: str) -> Response:
        """Repassa a substituição dos cargos do processo ao MS."""
        logger.info(
            f"Salvando cargos do processo | path={request.path} "
            f"uuid={uuid} user={request.user}"
        )
        dados = request.data
        return _responder(
            lambda: ProcessosConvocacaoService().salvar_cargos(uuid, dados),
            "salvar cargos do processo de convocação",
        )

    @extend_schema(
        tags=[TAG_PROCESSOS_CONVOCACAO],
        summary="Exclui um cargo de um processo de convocação",
        description=(
            "Repassa ao MS-ProcessosConvocacao em `DELETE "
            "/api/v1/processos-convocacao/{uuid}/cargos/{cargo_uuid}/`."
        ),
        operation_id="alvo_processos_convocacao_excluir_cargo",
        parameters=[PARAMETRO_UUID, PARAMETRO_CARGO_UUID],
        responses={
            204: OpenApiResponse(description="Cargo excluído."),
            **RESPOSTAS_ERRO,
            404: OpenApiResponse(
                OpenApiTypes.OBJECT,
                description="Processo ou cargo não encontrado.",
            ),
        },
    )
    @action(
        detail=True,
        methods=["delete"],
        url_path=f"cargos/(?P<cargo_uuid>{REGEX_UUID})",
    )
    def excluir_cargo(
        self, request: Request, uuid: str, cargo_uuid: str
    ) -> Response:
        """Repassa a exclusão de um cargo do processo ao MS."""
        logger.info(
            f"Excluindo cargo do processo | path={request.path} "
            f"uuid={uuid} cargo_uuid={cargo_uuid} user={request.user}"
        )
        return _responder(
            lambda: ProcessosConvocacaoService().excluir_cargo(
                uuid, cargo_uuid
            ),
            "excluir cargo do processo de convocação",
        )
