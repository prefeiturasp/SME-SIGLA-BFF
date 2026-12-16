"""URLs de servidores do app locus."""

from django.urls import path

from .views import ServidoresView

urlpatterns = [
    path(
        "servidores/",
        ServidoresView.as_view(),
        name="servidores",
    ),
]
