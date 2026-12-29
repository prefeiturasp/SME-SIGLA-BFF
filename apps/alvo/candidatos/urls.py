"""URLs de candidatos do app alvo."""

from rest_framework.routers import SimpleRouter

from .views import HabilitadosViewSet

router = SimpleRouter()
router.register("habilitados", HabilitadosViewSet, basename="habilitados")

urlpatterns = router.urls
