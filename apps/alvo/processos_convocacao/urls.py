"""URLs de processos de convocação do app alvo."""

from rest_framework.routers import DefaultRouter

from .views import ProcessosConvocacaoViewSet

router = DefaultRouter()
router.register(
    "processos-convocacao",
    ProcessosConvocacaoViewSet,
    basename="processos-convocacao",
)

urlpatterns = router.urls
