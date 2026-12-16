"""Campos de log das chamadas HTTP aos outros microsserviços."""

from django.conf import settings

HEADERS_SENSIVEIS = frozenset({"Authorization"})


def mascarar_headers(headers: dict[str, str]) -> dict[str, str]:
    """Copia os headers e mascara API key e Authorization."""
    mascarados: dict[str, str] = {}
    for nome, valor in headers.items():
        if nome == settings.API_KEY_HEADER or nome in HEADERS_SENSIVEIS:
            mascarados[nome] = f"{valor[:3]}****"
        else:
            mascarados[nome] = valor
    return mascarados
