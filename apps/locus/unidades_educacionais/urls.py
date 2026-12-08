"""URLs de unidades educacionais do app locus."""

from django.urls import path

from .views import UnidadesEducacionaisView

urlpatterns = [
    path(
        "unidades-educacionais/",
        UnidadesEducacionaisView.as_view(),
        name="unidades-educacionais",
    ),
]
