"""URLs agregadoras do app locus."""

from django.urls import include, path

urlpatterns = [
    path("", include("locus.servidores.urls")),
    path("", include("locus.unidades_educacionais.urls")),
]
