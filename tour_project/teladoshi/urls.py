# urls.py
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from teladoshi.views import (
    ExpeditionViewSet,
    FleetViewSet,
    PlaceViewSet,
    RestaurantViewSet,
    StayViewSet,
    StopoverViewSet,
)

router = DefaultRouter()
router.register(r"expeditions", ExpeditionViewSet)
router.register(r"stays", StayViewSet)
router.register(r"fleet", FleetViewSet)
router.register(r"restaurants", RestaurantViewSet)
router.register(r"places", PlaceViewSet)
router.register(r"stopovers", StopoverViewSet)


urlpatterns = [
    path("", include(router.urls)),
]
