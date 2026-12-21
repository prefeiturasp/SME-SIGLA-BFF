"""Views de servidores do BFF (proxy para o LOCUS)."""

import logging

from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from locus.servidores.exceptions import LocusServiceError
from locus.servidores.services import STATUS_PERMITIDOS, ServidoresService

logger = logging.getLogger(__name__)


<<<<<<< Updated upstream
class ServidoresView(APIView):
    """Lista servidores via LOCUS conforme status=ATIVO|VACANCIADO."""
=======
def _falha_integracao(acao: str, exc: Exception, mensagem: str) -> Response:
    """Registra a falha e devolve 400 com detail em string."""
    logger.exception("%s: %s", acao, exc)
    return Response(
        {"detail": mensagem},
        status=status.HTTP_400_BAD_REQUEST,
    )


class ServidoresViewSet(viewsets.ViewSet):
    """Proxy de servidores, detalhe por RF e histórico no LOCUS."""
>>>>>>> Stashed changes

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
<<<<<<< Updated upstream
=======

    def retrieve(
        self, request: Request, registro_funcional: str | None = None
    ) -> Response:
        """Repassa o GET de detalhe ao LOCUS e devolve status e corpo."""
        logger.info(
            f"Consultando servidor | method={request.method} "
            f"path={request.path} rf={registro_funcional} "
            f"user={request.user}"
        )
        try:
            status_code, dados = ServidoresService().buscar_por_rf(
                registro_funcional or ""
            )
        except LocusServiceError as exc:
            return _falha_integracao(
                "Erro ao consultar servidor no LOCUS",
                exc,
                "Erro ao consultar servidor no LOCUS",
            )
        except Exception as exc:
            return _falha_integracao(
                "Erro inesperado ao consultar servidor no LOCUS",
                exc,
                "Erro inesperado ao consultar servidor.",
            )
        return Response(dados, status=status_code)

    def partial_update(
        self, request: Request, registro_funcional: str | None = None
    ) -> Response:
        """Repassa o PATCH parcial ao LOCUS e devolve status e corpo."""
        logger.info(
            f"Atualizando servidor | method={request.method} "
            f"path={request.path} rf={registro_funcional} "
            f"user={request.user}"
        )
        try:
            status_code, dados = ServidoresService().atualizar_por_rf(
                registro_funcional or "", request.data
            )
        except LocusServiceError as exc:
            return _falha_integracao(
                "Erro ao atualizar servidor no LOCUS",
                exc,
                "Erro ao atualizar servidor no LOCUS",
            )
        except Exception as exc:
            return _falha_integracao(
                "Erro inesperado ao atualizar servidor no LOCUS",
                exc,
                "Erro inesperado ao atualizar servidor.",
            )
        return Response(dados, status=status_code)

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
>>>>>>> Stashed changes
