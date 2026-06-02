from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets

from .models import Expedition, Fleet, Place, Restaurant, Stay, Stopover
from .serializers import (
    ExpeditionSerializer,
    FleetSerializer,
    PlaceSerializer,
    RestaurantSerializer,
    StaySerializer,
    StopoverSerializer,
)


class ExpeditionViewSet(viewsets.ReadOnlyModelViewSet):
    """Handles 'In the Field' logic for specialized guided excursions."""

    queryset = Expedition.objects.filter(is_active=True)
    serializer_class = ExpeditionSerializer
    lookup_field = "slug"
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    search_fields = ["name", "specialization", "badge_tags"]


class StayViewSet(viewsets.ReadOnlyModelViewSet):
    """Handles 'Eco Sanctuaries' lodging and villa listings."""

    queryset = Stay.objects.filter(is_active=True)
    serializer_class = StaySerializer
    lookup_field = "slug"
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    search_fields = ["name", "category", "location_detail"]


class FleetViewSet(viewsets.ReadOnlyModelViewSet):
    """Handles transport assets and rental specifications."""

    queryset = Fleet.objects.filter(is_active=True)
    serializer_class = FleetSerializer
    lookup_field = "slug"
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    search_fields = ["name", "vehicle_type", "features"]


class RestaurantViewSet(viewsets.ReadOnlyModelViewSet):
    """Handles dining and culinary experience locations."""

    queryset = Restaurant.objects.filter(is_active=True)
    serializer_class = RestaurantSerializer
    lookup_field = "slug"
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    search_fields = ["name", "subtitle", "location"]


class PlaceViewSet(viewsets.ReadOnlyModelViewSet):
    """Handles points of interest, landmarks, and geographic discovery locations."""

    queryset = Place.objects.filter(is_active=True)
    serializer_class = PlaceSerializer
    lookup_field = "slug"

    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["access_type"]
    search_fields = ["name", "description", "access_type"]


class StopoverViewSet(viewsets.ReadOnlyModelViewSet):
    """Handles transit hubs, group transfers, and layover packages."""

    queryset = Stopover.objects.filter(is_active=True)
    serializer_class = StopoverSerializer
    lookup_field = "slug"

    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["arrival_city"]
    search_fields = ["name", "description", "arrival_city", "transfer_details"]
