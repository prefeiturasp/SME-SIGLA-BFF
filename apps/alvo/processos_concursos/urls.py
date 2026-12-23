"""URLs de concursos do app alvo."""

from rest_framework.routers import SimpleRouter

from .views import ConcursosViewSet

router = SimpleRouter()
router.register("concursos", ConcursosViewSet, basename="concursos")

urlpatterns = router.urls
