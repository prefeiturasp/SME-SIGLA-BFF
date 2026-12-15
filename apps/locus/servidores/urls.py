"""URLs de servidores do app locus."""

from django.urls import path

from .views import (
    ServidoresAtivosView,
    ServidoresVacanciadosView,
    ServidoresView,
)

urlpatterns = [
    path(
        "servidores/",
        ServidoresView.as_view(),
        name="servidores",
    ),
    path(
        "servidores-ativos/",
        ServidoresAtivosView.as_view(),
        name="servidores-ativos",
    ),
    path(
        "servidores-vacanciados/",
        ServidoresVacanciadosView.as_view(),
        name="servidores-vacanciados",
    ),
]
