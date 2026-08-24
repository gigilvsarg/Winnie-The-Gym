from rest_framework.routers import DefaultRouter

from .views import GymClassViewSet

router = DefaultRouter()
router.register('clases', GymClassViewSet, basename='gymclass')

urlpatterns = router.urls
