"""Cliente HTTP base do LOCUS-BACKEND."""

import logging
from typing import Any

import requests
from core.http_log import mascarar_headers
from django.conf import settings

logger = logging.getLogger(__name__)


class LocusClient:
    """Cliente HTTP para requisições ao LOCUS-BACKEND."""

    TIMEOUT_SEGUNDOS = 30

    def __init__(self) -> None:
        """Inicializa URL base e headers com API key."""
        self.base_url = settings.LOCUS_API_URL.rstrip("/")
        self.headers = {
            "Accept": "application/json",
            settings.API_KEY_HEADER: settings.LOCUS_API_KEY,
        }

    def get(
        self, path: str, params: dict[str, Any] | None = None
    ) -> requests.Response:
        """Executa GET no LOCUS-BACKEND repassando query params."""
        if not self.base_url:
            raise ValueError("LOCUS_API_URL não configurado")

        url = f"{self.base_url}/{path.lstrip('/')}"
        logger.info(
            "Executando GET no LOCUS-BACKEND | "
            f"url={url} params={params} "
            f"headers={mascarar_headers(self.headers)} "
            f"timeout={self.TIMEOUT_SEGUNDOS}"
        )
        return requests.get(
            url,
            params=params or {},
            headers=self.headers,
            timeout=self.TIMEOUT_SEGUNDOS,
        )
