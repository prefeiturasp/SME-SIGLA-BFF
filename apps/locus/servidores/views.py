"""Views de servidores do BFF (proxy para o LOCUS)."""

from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .services import STATUS_PERMITIDOS, ServidoresService


def _resposta_locus(chamar) -> Response:
    try:
        dados, http_status = chamar()
    except ValueError as exc:
        return Response(
            {"detail": str(exc)},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    return Response(dados, status=http_status)


class ServidoresView(APIView):
    """Lista servidores via LOCUS conforme status=ATIVO|VACANCIADO."""

    def get(self, request: Request) -> Response:
        """Valida status e repassa os demais query params ao LOCUS."""
        status_servidor = request.query_params.get("status")
        if not status_servidor:
            return Response(
                {"detail": "Informe o parâmetro status (ATIVO ou VACANCIADO)."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if status_servidor not in STATUS_PERMITIDOS:
            return Response(
                {
                    "detail": (
                        "status inválido. Use ATIVO ou VACANCIADO."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return _resposta_locus(
            lambda: ServidoresService().listar(
                status_servidor, request.query_params
            )
        )


class ServidoresAtivosView(APIView):
    """Lista servidores ativos via LOCUS-BACKEND."""

    def get(self, request: Request) -> Response:
        """Repassa o GET e seus query params ao LOCUS."""
        return _resposta_locus(
            lambda: ServidoresService().listar_ativos(request.query_params)
        )


class ServidoresVacanciadosView(APIView):
    """Lista servidores vacanciados via LOCUS-BACKEND."""

    def get(self, request: Request) -> Response:
        """Repassa o GET e seus query params ao LOCUS."""
        return _resposta_locus(
            lambda: ServidoresService().listar_vacanciados(
                request.query_params
            )
        )
