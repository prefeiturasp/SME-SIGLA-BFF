"""Serviços de servidores do LOCUS-BACKEND."""

import logging
from typing import Any

import requests
from core.http_log import mascarar_headers
from django.conf import settings
from locus.servidores.exceptions import LocusServiceError
from sigla_sdk.http.api_client import http_client

logger = logging.getLogger(__name__)

STATUS_ATIVO = "ATIVO"
STATUS_VACANCIADO = "VACANCIADO"
STATUS_PERMITIDOS = frozenset({STATUS_ATIVO, STATUS_VACANCIADO})


def _normalizar_params(params: dict[str, Any]) -> dict[str, Any]:
    """Normaliza QueryDict/MultiValueDict para o cliente HTTP."""
    if hasattr(params, "lists"):
        return {
            chave: valores if len(valores) > 1 else valores[0]
            for chave, valores in params.lists()
        }
    return dict(params)


class ServidoresService:
    """Orquestra GETs de servidores no LOCUS."""

    PATH_SERVIDORES = "/api/v1/servidores/"
    TIMEOUT_SEGUNDOS = 30

    def __init__(self) -> None:
        """Inicializa URL base e headers de serviço do LOCUS."""
        self.base_url = settings.LOCUS_API_URL.rstrip("/")
        self.timeout_seconds = self.TIMEOUT_SEGUNDOS
        self.headers: dict[str, str] = {
            "Accept": "application/json",
            settings.API_KEY_HEADER: settings.LOCUS_API_KEY,
        }

    def listar(
        self, status_servidor: str, params: dict[str, Any]
    ) -> dict[str, Any]:
        """GET em /api/v1/servidores/ no LOCUS com status e demais params."""
        if not self.base_url:
            logger.warning(
                "LOCUS_API_URL não configurado | "
                f"headers={mascarar_headers(self.headers)} "
                f"timeout_seconds={self.timeout_seconds}"
            )
            raise LocusServiceError("LOCUS_API_URL não configurado")

        params_locus = _normalizar_params(params)
        url = f"{self.base_url}{self.PATH_SERVIDORES}"
        logger.info(
            "Listando servidores no LOCUS-BACKEND | "
            f"url={url} status={status_servidor} params={params_locus} "
            f"headers={mascarar_headers(self.headers)} "
            f"timeout_seconds={self.timeout_seconds}"
        )
        try:
            resposta = http_client.get(
                url,
                params=params_locus,
                headers=self.headers,
                timeout=self.timeout_seconds,
            )
        except requests.RequestException as exc:
            logger.exception(
                "Erro de conexão com o LOCUS-BACKEND | "
                f"erro={exc} headers={mascarar_headers(self.headers)} "
                f"timeout_seconds={self.timeout_seconds}"
            )
            raise LocusServiceError(
                f"Falha ao conectar no LOCUS-BACKEND: {exc}"
            ) from exc
        except Exception as exc:
            logger.exception(
                "Erro inesperado ao chamar o LOCUS-BACKEND | "
                f"erro={exc} headers={mascarar_headers(self.headers)} "
                f"timeout_seconds={self.timeout_seconds}"
            )
            raise LocusServiceError(
                f"Erro inesperado ao chamar o LOCUS-BACKEND: {exc}"
            ) from exc

        if resposta.status_code >= 400:
            logger.error(
                "LOCUS-BACKEND retornou erro | "
                f"status_code={resposta.status_code} "
                f"response={resposta.text} "
                f"headers={mascarar_headers(self.headers)} "
                f"timeout_seconds={self.timeout_seconds}"
            )
            raise LocusServiceError(
                f"LOCUS-BACKEND retornou status {resposta.status_code}: "
                f"{resposta.text}"
            )

        dados = resposta.json() if resposta.content else {}
        if not isinstance(dados, dict):
            dados = {}

        logger.info(
            "Servidores encontrados no LOCUS-BACKEND | "
            f"url={url} status={status_servidor} "
            f"status_code={resposta.status_code} "
            f"data={str(dados)[:200]} "
            f"headers={mascarar_headers(self.headers)} "
            f"timeout_seconds={self.timeout_seconds}"
        )
        return dados

    def listar_historico_atualizacoes(
        self, registro_funcional: str
    ) -> list[Any] | dict[str, Any]:
        """GET em /api/v1/servidores/<rf>/historico-atualizacoes/."""
        if not self.base_url:
            logger.warning(
                "LOCUS_API_URL não configurado | "
                f"headers={mascarar_headers(self.headers)} "
                f"timeout_seconds={self.timeout_seconds}"
            )
            raise LocusServiceError("LOCUS_API_URL não configurado")

        url = f"{self.base_url}{self.PATH_SERVIDORES}{registro_funcional}/historico-atualizacoes/" # noqa: E501
        logger.info(
            "Listando histórico de atualizações no LOCUS-BACKEND | "
            f"url={url} registro_funcional={registro_funcional} "
            f"headers={mascarar_headers(self.headers)} "
            f"timeout_seconds={self.timeout_seconds}"
        )
        try:
            resposta = http_client.get(
                url,
                headers=self.headers,
                timeout=self.timeout_seconds,
            )
        except requests.RequestException as exc:
            logger.exception(
                "Erro de conexão com o LOCUS-BACKEND | "
                f"erro={exc} headers={mascarar_headers(self.headers)} "
                f"timeout_seconds={self.timeout_seconds}"
            )
            raise LocusServiceError(
                f"Falha ao conectar no LOCUS-BACKEND: {exc}"
            ) from exc
        except Exception as exc:
            logger.exception(
                "Erro inesperado ao chamar o LOCUS-BACKEND | "
                f"erro={exc} headers={mascarar_headers(self.headers)} "
                f"timeout_seconds={self.timeout_seconds}"
            )
            raise LocusServiceError(
                f"Erro inesperado ao chamar o LOCUS-BACKEND: {exc}"
            ) from exc

        if resposta.status_code >= 400:
            logger.error(
                "LOCUS-BACKEND retornou erro | "
                f"status_code={resposta.status_code} "
                f"response={resposta.text} "
                f"headers={mascarar_headers(self.headers)} "
                f"timeout_seconds={self.timeout_seconds}"
            )
            raise LocusServiceError(
                f"LOCUS-BACKEND retornou status {resposta.status_code}: "
                f"{resposta.text}"
            )

        dados = resposta.json() if resposta.content else []
        logger.info(
            "Históricos encontrados no LOCUS-BACKEND | "
            f"url={url} registro_funcional={registro_funcional} "
            f"status_code={resposta.status_code} "
            f"data={str(dados)[:200]} "
            f"headers={mascarar_headers(self.headers)} "
            f"timeout_seconds={self.timeout_seconds}"
        )
        return dados

    def criar_historico_atualizacao(
        self, registro_funcional: str, payload: dict[str, Any]
    ) -> dict[str, Any]:
        """POST em /api/v1/servidores/<rf>/historico-atualizacoes/."""
        if not self.base_url:
            logger.warning(
                "LOCUS_API_URL não configurado | "
                f"headers={mascarar_headers(self.headers)} "
                f"timeout_seconds={self.timeout_seconds}"
            )
            raise LocusServiceError("LOCUS_API_URL não configurado")

        url = f"{self.base_url}{self.PATH_SERVIDORES}{registro_funcional}/historico-atualizacoes/" # noqa: E501
        headers = {
            **self.headers,
            "Content-Type": "application/json",
        }
        logger.info(
            "Criando histórico de atualização no LOCUS-BACKEND | "
            f"url={url} registro_funcional={registro_funcional} "
            f"payload={payload} headers={mascarar_headers(headers)} "
            f"timeout_seconds={self.timeout_seconds}"
        )
        try:
            resposta = http_client.post(
                url,
                json=payload,
                headers=headers,
                timeout=self.timeout_seconds,
            )
        except requests.RequestException as exc:
            logger.exception(
                "Erro de conexão com o LOCUS-BACKEND | "
                f"erro={exc} headers={mascarar_headers(headers)} "
                f"timeout_seconds={self.timeout_seconds}"
            )
            raise LocusServiceError(
                f"Falha ao conectar no LOCUS-BACKEND: {exc}"
            ) from exc
        except Exception as exc:
            logger.exception(
                "Erro inesperado ao chamar o LOCUS-BACKEND | "
                f"erro={exc} headers={mascarar_headers(headers)} "
                f"timeout_seconds={self.timeout_seconds}"
            )
            raise LocusServiceError(
                f"Erro inesperado ao chamar o LOCUS-BACKEND: {exc}"
            ) from exc

        if resposta.status_code >= 400:
            logger.error(
                "LOCUS-BACKEND retornou erro | "
                f"status_code={resposta.status_code} "
                f"response={resposta.text} "
                f"headers={mascarar_headers(headers)} "
                f"timeout_seconds={self.timeout_seconds}"
            )
            raise LocusServiceError(
                f"LOCUS-BACKEND retornou status {resposta.status_code}: "
                f"{resposta.text}"
            )

        dados = resposta.json() if resposta.content else {}
        if not isinstance(dados, dict):
            dados = {}

        logger.info(
            "Histórico criado no LOCUS-BACKEND | "
            f"url={url} registro_funcional={registro_funcional} "
            f"status_code={resposta.status_code} "
            f"data={str(dados)[:200]} "
            f"headers={mascarar_headers(headers)} "
            f"timeout_seconds={self.timeout_seconds}"
        )
        return dados
