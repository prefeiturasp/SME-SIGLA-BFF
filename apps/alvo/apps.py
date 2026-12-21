"""AppConfig do app alvo."""

from django.apps import AppConfig


class AlvoConfig(AppConfig):
    """Configuração do app alvo."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "alvo"
