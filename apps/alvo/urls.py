"""URLs agregadoras do app alvo (um prefixo por microsserviço)."""

from django.urls import include, path

urlpatterns = [
    path(
        "alvo/processos-convocacao/",
        include("alvo.processos_convocacao.urls"),
    ),
    path(
        "alvo/processos-concursos/",
        include("alvo.processos_concursos.urls"),
    ),
    path("alvo/candidatos/", include("alvo.candidatos.urls")),
    path("alvo/importa-arquivos/", include("alvo.importa_arquivos.urls")),
    path("alvo/escolha/", include("alvo.escolha.urls")),
    path("alvo/agenda/", include("alvo.agenda.urls")),
    path("alvo/admin-usuarios/", include("alvo.admin_usuarios.urls")),
    path("alvo/relatorios/", include("alvo.relatorios.urls")),
]
