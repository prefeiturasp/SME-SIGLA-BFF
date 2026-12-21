"""URLs de servidores do app locus."""

from rest_framework.routers import DefaultRouter

from .views import ServidoresViewSet

router = DefaultRouter()
router.register("servidores", ServidoresViewSet, basename="servidores")

urlpatterns = router.urls
