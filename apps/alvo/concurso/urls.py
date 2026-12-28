"""URLs de concursos do app alvo."""

from rest_framework.routers import SimpleRouter

from .views import (
    AutorizacoesPublicadasViewSet,
    CargosViewSet,
    ConcursosViewSet,
)

router = SimpleRouter()
router.register("concursos", ConcursosViewSet, basename="concursos")
router.register("cargos", CargosViewSet, basename="cargos")
router.register(
    "autorizacoes-publicadas",
    AutorizacoesPublicadasViewSet,
    basename="autorizacoes-publicadas",
)

urlpatterns = router.urls
