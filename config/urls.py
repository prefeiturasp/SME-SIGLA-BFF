"""URL configuration do SME-SIGLA-BFF."""

from django.conf import settings
from django.urls import include, path

urlpatterns = [
    path("", include("core.urls")),
    path("", include("locus.urls")),
]