"""Cliente HTTP base do LOCUS-BACKEND."""

import logging
from typing import Any

import requests
from core.http_log import mascarar_headers
from django.conf import settings
from locus.token_usuario import obter_autorizacao_usuario

logger = logging.getLogger(__name__)


class LocusClient:
    """Cliente HTTP para requisições ao LOCUS-BACKEND."""

    TIMEOUT_SEGUNDOS = 30

    def __init__(self) -> None:
        """Inicializa URL base do LOCUS."""
        self.base_url = settings.LOCUS_API_URL.rstrip("/")

    def _montar_headers(self) -> dict[str, str]:
        """Monta headers com API key e JWT do usuário, quando houver."""
        headers = {
            "Accept": "application/json",
            settings.API_KEY_HEADER: settings.LOCUS_API_KEY,
        }
        autorizacao = obter_autorizacao_usuario()
        if autorizacao:
            headers["Authorization"] = autorizacao
        return headers

    def get(
        self, path: str, params: dict[str, Any] | None = None
    ) -> requests.Response:
        """Executa GET no LOCUS-BACKEND repassando query params."""
        if not self.base_url:
            raise ValueError("LOCUS_API_URL não configurado")

        url = f"{self.base_url}/{path.lstrip('/')}"
        headers = self._montar_headers()
        logger.info(
            "Executando GET no LOCUS-BACKEND | "
            f"url={url} params={params} "
            f"headers={mascarar_headers(headers)} "
            f"timeout={self.TIMEOUT_SEGUNDOS}"
        )
        return requests.get(
            url,
            params=params or {},
            headers=headers,
            timeout=self.TIMEOUT_SEGUNDOS,
        )
