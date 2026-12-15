"""Middleware que guarda o JWT do Front para o cliente do LOCUS."""

from collections.abc import Callable

from django.http import HttpRequest, HttpResponse

from locus.token_usuario import (
    definir_autorizacao_usuario,
    restaurar_autorizacao_usuario,
)


class RepasseTokenLocusMiddleware:
    """Captura Authorization Bearer e disponibiliza ao LocusClient."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        autorizacao = request.META.get("HTTP_AUTHORIZATION", "")
        valor = (
            autorizacao
            if autorizacao.lower().startswith("bearer ")
            else None
        )
        token_contexto = definir_autorizacao_usuario(valor)
        try:
            return self.get_response(request)
        finally:
            restaurar_autorizacao_usuario(token_contexto)
