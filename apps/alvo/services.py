"""Base de proxy para os microsserviços do ALVO."""

import logging
from typing import Any

import requests
from alvo.exceptions import AlvoServiceError
from core.http_log import mascarar_headers
from django.conf import settings
from sigla_sdk.http.api_client import http_client

logger = logging.getLogger(__name__)


def _normalizar_params(params: Any) -> dict[str, Any]:
    """Normaliza QueryDict/MultiValueDict para o cliente HTTP."""
    if hasattr(params, "lists"):
        return {
            chave: valores if len(valores) > 1 else valores[0]
            for chave, valores in params.lists()
        }
    return dict(params)


def _corpo_json(resposta: requests.Response) -> Any:
    """Lê o JSON da resposta; corpo vazio vira {}."""
    if not resposta.content:
        return {}
    try:
        return resposta.json()
    except ValueError:
        return {"detail": resposta.text}


class AlvoService:
    """Repassa chamadas a um microsserviço do ALVO.

    Cada subclasse aponta para um microsserviço informando os nomes dos
    settings com a URL base e a API key, e a exceção que deve levantar.

    Com ``REGISTRAR_DADOS = False``, os logs omitem os query params, o corpo
    das respostas de sucesso e o texto das falhas de conexão, que inclui a
    URL com a query. Use nos microsserviços que trafegam dados pessoais.
    """

    NOME_SERVICO = ""
    CONFIG_URL = ""
    CONFIG_API_KEY = ""
    erro: type[AlvoServiceError] = AlvoServiceError
    TIMEOUT_SEGUNDOS = 30
    REGISTRAR_DADOS = True

    def __init__(self) -> None:
        """Lê do settings a URL base e a API key do microsserviço."""
        self.base_url = getattr(settings, self.CONFIG_URL, "").rstrip("/")
        self.timeout_seconds = self.TIMEOUT_SEGUNDOS
        self.headers: dict[str, str] = {
            "Accept": "application/json",
            settings.API_KEY_HEADER: getattr(
                settings, self.CONFIG_API_KEY, ""
            ),
        }

    def _descrever_falha(self, exc: Exception) -> str:
        """Descreve a falha para o log, só com o tipo se houver sigilo."""
        return str(exc) if self.REGISTRAR_DADOS else type(exc).__name__

    def _repassar(
        self,
        metodo: str,
        path: str,
        *,
        params: Any = None,
        dados: Any = None,
        contexto: str = "",
    ) -> tuple[int, Any]:
        """Chama o microsserviço e devolve o status e o corpo da resposta.

        Args:
            metodo: Método HTTP (``get``, ``post``...).
            path: Caminho no microsserviço, começando por ``/api/v1/``.
            params: Query params a repassar.
            dados: Corpo a repassar como JSON.
            contexto: Texto que identifica a operação nos logs.

        Returns:
            Status HTTP e corpo JSON do microsserviço, qualquer que seja o
            status.

        Raises:
            AlvoServiceError: Na subclasse configurada em ``erro``, quando a
                URL base não está configurada ou a chamada falha.
        """
        if not self.base_url:
            logger.warning(
                f"{self.CONFIG_URL} não configurado | "
                f"headers={mascarar_headers(self.headers)} "
                f"timeout_seconds={self.timeout_seconds}"
            )
            raise self.erro(f"{self.CONFIG_URL} não configurado")

        url = f"{self.base_url}{path}"
        kwargs: dict[str, Any] = {
            "headers": self.headers,
            "timeout": self.timeout_seconds,
        }
        if params is not None:
            kwargs["params"] = _normalizar_params(params)
        if dados is not None:
            kwargs["json"] = dados

        params_log = kwargs.get("params") if self.REGISTRAR_DADOS else "***"
        logger.info(
            f"{contexto} | method={metodo.upper()} url={url} "
            f"params={params_log} "
            f"headers={mascarar_headers(self.headers)} "
            f"timeout_seconds={self.timeout_seconds}"
        )
        try:
            resposta = getattr(http_client, metodo.lower())(url, **kwargs)
        except requests.RequestException as exc:
            falha = self._descrever_falha(exc)
            logger.error(
                f"Erro de conexão com o {self.NOME_SERVICO} | "
                f"erro={falha} headers={mascarar_headers(self.headers)} "
                f"timeout_seconds={self.timeout_seconds}",
                exc_info=self.REGISTRAR_DADOS,
            )
            raise self.erro(
                f"Falha ao conectar no {self.NOME_SERVICO}: {falha}"
            ) from (exc if self.REGISTRAR_DADOS else None)
        except Exception as exc:
            falha = self._descrever_falha(exc)
            logger.error(
                f"Erro inesperado ao chamar o {self.NOME_SERVICO} | "
                f"erro={falha} headers={mascarar_headers(self.headers)} "
                f"timeout_seconds={self.timeout_seconds}",
                exc_info=self.REGISTRAR_DADOS,
            )
            raise self.erro(
                f"Erro inesperado ao chamar o {self.NOME_SERVICO}: {falha}"
            ) from (exc if self.REGISTRAR_DADOS else None)

        corpo = _corpo_json(resposta)
        falhou = resposta.status_code >= 400
        nivel = logging.ERROR if falhou else logging.INFO
        exibe_corpo = self.REGISTRAR_DADOS or falhou
        corpo_log = str(corpo)[:200] if exibe_corpo else "***"
        logger.log(
            nivel,
            f"Resposta do {self.NOME_SERVICO} | "
            f"method={metodo.upper()} url={url} "
            f"status_code={resposta.status_code} "
            f"data={corpo_log} "
            f"headers={mascarar_headers(self.headers)} "
            f"timeout_seconds={self.timeout_seconds}",
        )
        return resposta.status_code, corpo
