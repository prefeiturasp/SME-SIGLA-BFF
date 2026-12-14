"""Views do app core."""

from django.http import HttpRequest, JsonResponse


def health(_request: HttpRequest) -> JsonResponse:
    """Retorne uma resposta simples de verificação de saúde."""
    return JsonResponse({"status": "ok"}, status=200)
