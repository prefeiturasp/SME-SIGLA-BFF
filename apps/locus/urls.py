"""URLs agregadoras do app locus."""

from django.urls import include, path

urlpatterns = [
    path("locus/", include("locus.servidores.urls")),
]
