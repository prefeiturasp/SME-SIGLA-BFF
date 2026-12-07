"""URL configuration do SME-SIGLA-BFF."""

from django.conf import settings
from django.urls import include, path

_core_urlpatterns = [
    path("", include("core.urls")),
]

if getattr(settings, "DJANGO_ENVIRONMENT", "local") != "local":
    _ms_prefix = getattr(settings, "MS_PATH", "/sigla-bff").strip("/")
    urlpatterns = [path(f"{_ms_prefix}/", include(_core_urlpatterns))]
else:
    urlpatterns = _core_urlpatterns
