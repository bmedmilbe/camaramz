# urls.py
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from tour_project.teladoshi.views import (
    ExpeditionViewSet,
    FleetViewSet,
    RestaurantViewSet,
    StayViewSet,
)

router = DefaultRouter()
router.register(r"expeditions", ExpeditionViewSet)
router.register(r"stays", StayViewSet)
router.register(r"fleet", FleetViewSet)
router.register(r"restaurants", RestaurantViewSet)


urlpatterns = [
    path("", include(router.urls)),
]
