"""URL configuration do SME-SIGLA-BFF."""

from typing import Any

from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns: list[Any] = [
    path("", include("core.urls")),
    path("api/v1/", include("locus.urls")),
    path("api/v1/", include("alvo.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
]
