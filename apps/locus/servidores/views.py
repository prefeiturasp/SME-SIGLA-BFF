"""Views de servidores do BFF (proxy para o LOCUS)."""

import logging

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.response import Response

from locus.servidores.exceptions import LocusServiceError
from locus.servidores.services import STATUS_PERMITIDOS, ServidoresService

logger = logging.getLogger(__name__)


class ServidoresViewSet(viewsets.ViewSet):
    """Proxy de servidores e histórico de atualizações no LOCUS."""

    lookup_field = "registro_funcional"
    lookup_value_regex = r"[^/]+"

    def list(self, request: Request) -> Response:
        """Valida status e repassa a query (incluindo status) ao LOCUS."""
        logger.info(
            f"Listando servidores | method={request.method} "
            f"path={request.path} params={request.query_params} "
            f"user={request.user}"
        )
        status_servidor = request.query_params.get("status")
        if not status_servidor:
            return Response(
                {"detail": "Informe o parâmetro status (ATIVO ou VACANCIADO)."}, # noqa: E501
                status=status.HTTP_400_BAD_REQUEST,
            )
        if status_servidor not in STATUS_PERMITIDOS:
            return Response(
                {"detail": "status inválido. Use ATIVO ou VACANCIADO."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            dados = ServidoresService().listar(
                status_servidor, request.query_params
            )
        except LocusServiceError as exc:
            logger.exception("Erro ao listar servidores no LOCUS: %s", exc)
            return Response(
                {"detail": "Erro ao listar servidores no LOCUS"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as exc:
            logger.exception(
                "Erro inesperado ao listar servidores no LOCUS: %s", exc
            )
            return Response(
                {"detail": "Erro inesperado ao consultar servidores."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(dados)

    @action(
        detail=True,
        methods=["get"],
        url_path="historico-atualizacoes",
    )
    def historico_atualizacoes(
        self, request: Request, registro_funcional: str | None = None
    ) -> Response:
        """GET: lista históricos do servidor no LOCUS pelo RF."""
        logger.info(
            f"Listando histórico de atualizações | method={request.method} "
            f"path={request.path} registro_funcional={registro_funcional} "
            f"user={request.user}"
        )
        try:
            dados = ServidoresService().listar_historico_atualizacoes(
                registro_funcional or ""
            )
        except LocusServiceError as exc:
            logger.exception(
                "Erro ao listar histórico no LOCUS: %s", exc
            )
            return Response(
                {"detail": "Erro ao listar histórico no LOCUS"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as exc:
            logger.exception(
                "Erro inesperado ao listar histórico no LOCUS: %s", exc
            )
            return Response(
                {"detail": "Erro inesperado ao consultar histórico."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(dados)

    @historico_atualizacoes.mapping.post
    def criar_historico_atualizacao(
        self, request: Request, registro_funcional: str | None = None
    ) -> Response:
        """POST: cria histórico do servidor no LOCUS pelo RF."""
        logger.info(
            f"Criando histórico de atualização | method={request.method} "
            f"path={request.path} registro_funcional={registro_funcional} "
            f"payload={request.data} user={request.user}"
        )
        try:
            dados = ServidoresService().criar_historico_atualizacao(
                registro_funcional or "", request.data
            )
        except LocusServiceError as exc:
            logger.exception(
                "Erro ao criar histórico no LOCUS: %s", exc
            )
            return Response(
                {"detail": "Erro ao criar histórico no LOCUS"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Exception as exc:
            logger.exception(
                "Erro inesperado ao criar histórico no LOCUS: %s", exc
            )
            return Response(
                {"detail": "Erro inesperado ao criar histórico."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(dados, status=status.HTTP_201_CREATED)
