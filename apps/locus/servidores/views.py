"""Views de servidores do BFF (proxy para o LOCUS)."""

import logging

from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from locus.servidores.exceptions import LocusServiceError
from locus.servidores.services import STATUS_PERMITIDOS, ServidoresService

logger = logging.getLogger(__name__)


class ServidoresView(APIView):
    """Lista servidores via LOCUS conforme status=ATIVO|VACANCIADO."""

    def get(self, request: Request) -> Response:
        """Valida status e repassa a query (incluindo status) ao LOCUS."""
        logger.info(
            f"Listando servidores | method={request.method} "
            f"path={request.path} params={request.query_params} "
            f"user={request.user}"
        )
        status_servidor = request.query_params.get("status")
        if not status_servidor:
            return Response(
                {"detail": "Informe o parâmetro status (ATIVO ou VACANCIADO)."},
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
