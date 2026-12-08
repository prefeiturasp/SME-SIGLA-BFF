"""Views de unidades educacionais do BFF (proxy para o LOCUS)."""

from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .services import UnidadesEducacionaisService


class UnidadesEducacionaisView(APIView):
    """Lista unidades educacionais via LOCUS-BACKEND."""

    def get(self, request: Request) -> Response:
        """Repassa o GET e seus query params ao LOCUS."""
        try:
            dados, http_status = UnidadesEducacionaisService().listar(
                request.query_params
            )
        except ValueError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response(dados, status=http_status)
