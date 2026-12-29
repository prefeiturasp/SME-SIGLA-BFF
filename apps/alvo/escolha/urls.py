"""URLs de escolha de vagas do app alvo."""

from rest_framework.routers import SimpleRouter

from .views import VagasEscolasViewSet

router = SimpleRouter()
router.register("vagas-escolas", VagasEscolasViewSet, basename="vagas-escolas")

urlpatterns = router.urls
