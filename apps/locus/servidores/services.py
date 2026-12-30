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
    """Orquestra chamadas de servidores e histórico no LOCUS."""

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
        params_locus = _normalizar_params(params)
        dados = self._request(
            "get",
            f"{self.base_url}{self.PATH_SERVIDORES}",
            params=params_locus,
            default={},
            exigir_dict=True,
            contexto=(
                f"Listando servidores | status={status_servidor} "
                f"params={params_locus}"
            ),
        )
        return dados

    def listar_opcoes(self) -> dict[str, Any]:
        """GET em /api/v1/servidores/opcoes/ no LOCUS."""
        return self._request(
            "get",
            f"{self.base_url}{self.PATH_SERVIDORES}opcoes/",
            exigir_dict=True,
            contexto="Listando opções dos campos de servidores",
        )

    def listar_historico_atualizacoes(
        self, registro_funcional: str
    ) -> list[Any] | dict[str, Any]:
        """GET em /api/v1/servidores/<rf>/historico-atualizacoes/."""
        return self._request(
            "get",
            self._url_historico(registro_funcional),
            default=[],
            contexto=(
                "Listando histórico de atualizações | "
                f"registro_funcional={registro_funcional}"
            ),
        )

    def criar_historico_atualizacao(
        self, registro_funcional: str, payload: dict[str, Any]
    ) -> dict[str, Any]:
        """POST em /api/v1/servidores/<rf>/historico-atualizacoes/."""
        return self._request(
            "post",
            self._url_historico(registro_funcional),
            json_body=payload,
            default={},
            exigir_dict=True,
            contexto=(
                "Criando histórico de atualização | "
                f"registro_funcional={registro_funcional} payload={payload}"
            ),
        )

    def _url_historico(self, registro_funcional: str) -> str:
        """Monta a URL de histórico de atualizações no LOCUS."""
        return (
            f"{self.base_url}{self.PATH_SERVIDORES}"
            f"{registro_funcional}/historico-atualizacoes/"
        )

    def _request(
        self,
        method: str,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | None = None,
        default: Any = None,
        exigir_dict: bool = False,
        contexto: str = "",
    ) -> Any:
        """Executa a chamada HTTP ao LOCUS e trata erros comuns."""
        if not self.base_url:
            logger.warning(
                "LOCUS_API_URL não configurado | "
                f"headers={mascarar_headers(self.headers)} "
                f"timeout_seconds={self.timeout_seconds}"
            )
            raise LocusServiceError("LOCUS_API_URL não configurado")

        headers = self.headers
        if json_body is not None:
            headers = {**self.headers, "Content-Type": "application/json"}

        logger.info(
            f"{contexto} | url={url} "
            f"headers={mascarar_headers(headers)} "
            f"timeout_seconds={self.timeout_seconds}"
        )
        try:
            http_method = getattr(http_client, method.lower())
            kwargs: dict[str, Any] = {
                "headers": headers,
                "timeout": self.timeout_seconds,
            }
            if params is not None:
                kwargs["params"] = params
            if json_body is not None:
                kwargs["json"] = json_body
            resposta = http_method(url, **kwargs)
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

        dados = resposta.json() if resposta.content else default
        if exigir_dict and not isinstance(dados, dict):
            dados = {}

        logger.info(
            f"Resposta do LOCUS-BACKEND | url={url} "
            f"status_code={resposta.status_code} "
            f"data={str(dados)[:200]} "
            f"headers={mascarar_headers(headers)} "
            f"timeout_seconds={self.timeout_seconds}"
        )
        return dados

    def buscar_por_rf(self, registro_funcional: str) -> tuple[int, Any]:
        """GET do detalhe do servidor no LOCUS pelo RF."""
        return self._chamar_detalhe("get", registro_funcional)

    def atualizar_por_rf(
        self, registro_funcional: str, dados: Any
    ) -> tuple[int, Any]:
        """PATCH parcial do servidor no LOCUS pelo RF."""
        return self._chamar_detalhe("patch", registro_funcional, json=dados)

    def reativar_por_rf(self, registro_funcional: str) -> tuple[int, Any]:
        """POST em /api/v1/servidores/{rf}/reativar/ no LOCUS."""
        url = f"{self._url_detalhe(registro_funcional)}reativar/"
        return self._chamar_detalhe("post", registro_funcional, url=url)

    def _url_detalhe(self, registro_funcional: str) -> str:
        """Monta /api/v1/servidores/{rf}/ no LOCUS."""
        rf = registro_funcional.strip("/")
        return f"{self.base_url}{self.PATH_SERVIDORES}{rf}/"

    def _chamar_detalhe(
        self,
        metodo: str,
        registro_funcional: str,
        url: str | None = None,
        **kwargs: Any,
    ) -> tuple[int, Any]:
        """Chama o detalhe no LOCUS e devolve status e corpo."""
        if not self.base_url:
            logger.warning(
                "LOCUS_API_URL não configurado | "
                f"headers={mascarar_headers(self.headers)} "
                f"timeout_seconds={self.timeout_seconds}"
            )
            raise LocusServiceError("LOCUS_API_URL não configurado")

        url = url or self._url_detalhe(registro_funcional)
        logger.info(
            "Consultando detalhe no LOCUS-BACKEND | "
            f"method={metodo.upper()} url={url} "
            f"headers={mascarar_headers(self.headers)} "
            f"timeout_seconds={self.timeout_seconds}"
        )
        try:
            resposta = getattr(http_client, metodo)(
                url,
                headers=self.headers,
                timeout=self.timeout_seconds,
                **kwargs,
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

        dados = _corpo_json(resposta)
        logger.info(
            "Resposta de detalhe do LOCUS-BACKEND | "
            f"method={metodo.upper()} url={url} "
            f"status_code={resposta.status_code} "
            f"data={str(dados)[:200]} "
            f"headers={mascarar_headers(self.headers)} "
            f"timeout_seconds={self.timeout_seconds}"
        )
        return resposta.status_code, dados


def _corpo_json(resposta: requests.Response) -> Any:
    """Lê o JSON da resposta; corpo vazio vira {}."""
    if not resposta.content:
        return {}
    try:
        return resposta.json()
    except ValueError:
        return {"detail": resposta.text}
