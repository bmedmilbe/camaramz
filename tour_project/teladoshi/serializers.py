# Adjust the app name string below if your order app directory has a different name
from django.apps import apps
from django.contrib.contenttypes.models import ContentType
from rest_framework import serializers

from .models import (
    Expedition,
    Fleet,
    Place,
    Restaurant,
    ServiceImage,
    Stay,
    Stopover,
    Vendor,
)


class VendorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vendor
        fields = [
            "id",
            "company_name",
            "is_verified",
            "contact_email",
            "contact_phone",
            "logo",
        ]


class ServiceImageSerializer(serializers.ModelSerializer):
    attached_to = serializers.SerializerMethodField()

    class Meta:
        model = ServiceImage
        fields = ["id", "image", "alt_text", "object_id", "content_type", "attached_to"]

    def get_attached_to(self, obj):
        # 1. Fallback mechanisms to extract the ID and model type safely
        if isinstance(obj, dict):
            obj_id = obj.get("object_id")
            ct_id = obj.get("content_type")
            ct = ContentType.objects.get(id=ct_id) if ct_id else None
            model_name = ct.model if ct else None
        else:
            obj_id = obj.object_id
            model_name = obj.content_type.model if obj.content_type else None

        if not obj_id or not model_name:
            return None

        data = {"id": obj_id, "model_type": model_name}

        # 2. Add resource-specific name/title fields dynamically if object is loaded
        target = (
            getattr(obj, "content_object", None) if not isinstance(obj, dict) else None
        )
        if target:
            if isinstance(target, Vendor):
                data["display_name"] = target.company_name
            else:
                data["display_name"] = getattr(target, "name", "")
        else:
            data["display_name"] = "Unknown"

        return data


Review = apps.get_model("order", "Review")


class CatalogReviewSerializer(serializers.ModelSerializer):
    """Clean serialisation for customer reviews nested inside service responses."""

    attached_to = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = [
            "id",
            "customer",
            "content",
            "rating",
            "object_id",
            "content_type",
            "attached_to",
        ]

    def get_attached_to(self, obj):
        # 1. Fallback mechanisms to extract the ID and model type safely
        if isinstance(obj, dict):
            obj_id = obj.get("object_id")
            ct_id = obj.get("content_type")
            ct = ContentType.objects.get(id=ct_id) if ct_id else None
            model_name = ct.model if ct else None
        else:
            obj_id = obj.object_id
            model_name = obj.content_type.model if obj.content_type else None

        if not obj_id or not model_name:
            return None

        data = {"id": obj_id, "model_type": model_name}

        # 2. Add resource-specific name/title fields dynamically if object is loaded
        target = (
            getattr(obj, "content_object", None) if not isinstance(obj, dict) else None
        )
        if target:
            if isinstance(target, Vendor):
                data["display_name"] = target.company_name
            else:
                data["display_name"] = getattr(target, "name", "")
        else:
            data["display_name"] = "Unknown"

        return data


# Base Serializer


class BaseServiceSerializer(serializers.ModelSerializer):
    vendor_name = serializers.ReadOnlyField(source="vendor.company_name")
    is_vendor_verified = serializers.ReadOnlyField(source="vendor.is_verified")
    # allow setting vendor by id when creating/updating services
    vendor_id = serializers.PrimaryKeyRelatedField(
        source="vendor", queryset=Vendor.objects.all(), write_only=True, required=False
    )
    gallery = ServiceImageSerializer(many=True, read_only=True)
    reviews = serializers.SerializerMethodField()

    def get_reviews(self, obj):
        """Fetches all generic reviews assigned to this specific service instance."""
        from django.contrib.contenttypes.models import ContentType

        content_type = ContentType.objects.get_for_model(obj)
        reviews = Review.objects.filter(content_type=content_type, object_id=obj.id)
        return CatalogReviewSerializer(reviews, many=True).data


class ExpeditionSerializer(BaseServiceSerializer):
    vendor = VendorSerializer(read_only=True)

    class Meta:
        model = Expedition
        # Added 'reviews' to fields array
        fields = [
            "id",
            "vendor",
            "vendor_id",
            "is_vendor_verified",
            "name",
            "description",
            "price",
            "image",
            "is_active",
            "slug",
            "gallery",
            "reviews",
            "specialization",
            "badge_tags",
            "mastery_text",
        ]


class StaySerializer(BaseServiceSerializer):
    class Meta:
        model = Stay
        # Added 'reviews' to fields array
        fields = [
            "id",
            "vendor_name",
            "vendor_id",
            "is_vendor_verified",
            "name",
            "description",
            "price",
            "image",
            "is_active",
            "slug",
            "gallery",
            "reviews",
            "category",
            "location_detail",
            "amenities",
        ]


class FleetSerializer(BaseServiceSerializer):
    class Meta:
        model = Fleet
        # Added 'reviews' to fields array
        fields = [
            "id",
            "vendor_name",
            "vendor_id",
            "is_vendor_verified",
            "name",
            "description",
            "price",
            "image",
            "is_active",
            "slug",
            "gallery",
            "reviews",
            "vehicle_type",
            "transmission",
            "engine",
            "features",
        ]


class RestaurantSerializer(BaseServiceSerializer):
    class Meta:
        model = Restaurant
        # Added 'reviews' to fields array
        fields = [
            "id",
            "vendor_name",
            "vendor_id",
            "is_vendor_verified",
            "name",
            "description",
            "price",
            "image",
            "is_active",
            "slug",
            "gallery",
            "reviews",
            "subtitle",
            "location",
            "opening_hours",
        ]


class PlaceSerializer(BaseServiceSerializer):
    class Meta:
        model = Place
        fields = [
            "id",
            "vendor_name",
            "vendor_id",
            "is_vendor_verified",
            "name",
            "description",
            "price",
            "image",
            "is_active",
            "slug",
            "gallery",
            "reviews",
            "access_type",
            "coordinates",
        ]


class StopoverSerializer(BaseServiceSerializer):
    class Meta:
        model = Stopover
        fields = [
            "id",
            "vendor_name",
            "vendor_id",
            "is_vendor_verified",
            "name",
            "description",
            "price",
            "image",
            "is_active",
            "slug",
            "gallery",
            "reviews",
            "arrival_city",
            "pricing_guide_json",
            "transfer_details",
        ]
