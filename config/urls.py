"""URL configuration do SME-SIGLA-BFF."""

from typing import Any

from django.conf import settings
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

_core_urlpatterns: list[Any] = [
    path("", include("core.urls")),
    path("api/v1/", include("locus.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
]

# Fora de local, as rotas da app entram sob MS_PATH (gateway).
if getattr(settings, "DJANGO_ENVIRONMENT", "local") != "local":
    _ms_prefix = getattr(settings, "MS_PATH", "/sme-sigla-bff").strip("/")
    urlpatterns: list[Any] = [
        path(f"{_ms_prefix}/", include(_core_urlpatterns)),
    ]
else:
    urlpatterns = _core_urlpatterns
