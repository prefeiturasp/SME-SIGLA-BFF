"""URLs de processos de convocação do app alvo."""

from rest_framework.routers import SimpleRouter

from .views import ProcessosConvocacaoViewSet

router = SimpleRouter()
router.register(
    "",
    ProcessosConvocacaoViewSet,
    basename="processos-convocacao",
)

urlpatterns = router.urls
