# conftest.py
import pytest
from django.db import connection
from django.test import Client
from django_tenants.utils import get_tenant_domain_model, get_tenant_model

from teladoshi import models


@pytest.fixture(scope="session")
def django_db_setup(django_db_setup, django_db_blocker):
    """
    Overriding the default django_db_setup to force django-tenants
    to create the schemas during the initial test migration phase.
    """
    with django_db_blocker.unblock():
        # This forces the creation of the public schema and migrations
        connection.set_schema_to_public()


@pytest.fixture(autouse=True)
def tenant_environment(db):
    """
    Automatically creates a test tenant and switches the database
    connection context to that tenant for every test.
    """
    TenantModel = get_tenant_model()
    DomainModel = get_tenant_domain_model()

    # 1. Create the public tenant if it doesn't exist in the test DB
    public_tenant, created = TenantModel.objects.get_or_create(
        schema_name="public",
        defaults={"schema_name": "public"},  # Add other required fields here if needed
    )

    # 2. Create your test tenant
    test_tenant, created = TenantModel.objects.get_or_create(
        schema_name="test",
        defaults={"schema_name": "test"},  # Add other required fields here
    )

    # 3. Create the domain for routing IN THE PUBLIC SCHEMA
    # (Important: Domain objects are stored in the public schema for all tenants to see)
    # Set connection to public schema first
    connection.set_schema_to_public()

    domain_obj, _ = DomainModel.objects.get_or_create(
        domain="testserver", tenant=test_tenant, defaults={"is_primary": True}
    )

    # 4. Switch connection context to the test tenant schema for the actual test
    connection.set_tenant(test_tenant)

    yield test_tenant

    # 5. Clean up / Reset back to public after the test completes
    connection.set_schema_to_public()


@pytest.fixture
def client(db, tenant_environment):
    """
    Override the default pytest-django client fixture to include \
    the correct Host header.
    This ensures requests are routed to the test tenant.
    """
    test_client = Client()
    # Make all requests include the correct Host header for the test tenant
    test_client.defaults["HTTP_HOST"] = "testserver"
    return test_client


@pytest.fixture()
@pytest.mark.django_db
def new_vendor(client):
    def _new_vendor(
        company_name="Wanderlust Adventures Inc.",
        is_verified=True,
        contact_email="operations@wanderlust.com",
        contact_phone="+1-888-555-0123",
        logo="vendors/wanderlust-logo.jpg",
    ):
        vendor = models.Vendor(
            company_name=company_name,
            is_verified=is_verified,
            contact_email=contact_email,
            contact_phone=contact_phone,
            logo=logo,
        )
        return vendor

    return _new_vendor


@pytest.fixture()
@pytest.mark.django_db
def new_expedition(client, new_vendor):
    def _new_expedition(
        name="Jungle Canopy Expedition",
        description="Immersive guided expedition through pristine Amazon \
            rainforest with expert naturalists and wildlife photographers",
        price=299.99,
        image="services/covers/jungle_canopy_2026_06.jpg",
        is_active=True,
        specialization="Amazon Rainforest Wildlife",
        badge_tags="Wildlife, Photography, Conservation, Adventure, Eco-Tourism",
        mastery_text="Lead by certified naturalists with 15+ years of Amazon \
            exploration experience and conservation credentials",
    ):
        vendor = new_vendor()
        vendor.save()
        expedition = models.Expedition(
            vendor_id=vendor.id,
            name=name,
            description=description,
            price=price,
            image=image,
            is_active=is_active,
            specialization=specialization,
            badge_tags=badge_tags,
            mastery_text=mastery_text,
        )
        return expedition

    return _new_expedition


@pytest.fixture()
@pytest.mark.django_db
def new_stay(client, new_vendor):
    def _new_stay(
        name="Eco Lodge",
        description="A beautiful eco-friendly lodge",
        price=129.99,
        image="stay.jpg",
        is_active=True,
        category="Luxury Villa",
        location_detail="Amazon Rainforest",
        amenities="Swimming Pool, WiFi, Restaurant",
    ):
        vendor = new_vendor()
        vendor.save()
        stay = models.Stay(
            vendor_id=vendor.id,
            name=name,
            description=description,
            price=price,
            image=image,
            is_active=is_active,
            category=category,
            location_detail=location_detail,
            amenities=amenities,
        )
        return stay

    return _new_stay


@pytest.fixture()
@pytest.mark.django_db
def new_fleet(client, new_vendor):
    def _new_fleet(
        name="Land Rover",
        description="Rugged 4x4 adventure vehicle",
        price=99.99,
        image="fleet.jpg",
        is_active=True,
        vehicle_type="SUV",
        transmission="Automatic",
        engine="V6 Diesel",
        features="4WD, GPS, Roof Rack",
    ):
        vendor = new_vendor()
        vendor.save()
        fleet = models.Fleet(
            vendor_id=vendor.id,
            name=name,
            description=description,
            price=price,
            image=image,
            is_active=is_active,
            vehicle_type=vehicle_type,
            transmission=transmission,
            engine=engine,
            features=features,
        )
        return fleet

    return _new_fleet


@pytest.fixture()
@pytest.mark.django_db
def new_restaurant(client, new_vendor):
    def _new_restaurant(
        name="Safari Bistro",
        description="Fine dining in the wild",
        price=59.99,
        image="restaurant.jpg",
        is_active=True,
        subtitle="Culinary Excellence",
        location="Central Park",
        opening_hours="09:00-22:00",
    ):
        vendor = new_vendor()
        vendor.save()
        restaurant = models.Restaurant(
            vendor_id=vendor.id,
            name=name,
            description=description,
            price=price,
            image=image,
            is_active=is_active,
            subtitle=subtitle,
            location=location,
            opening_hours=opening_hours,
        )
        return restaurant

    return _new_restaurant


@pytest.fixture()
@pytest.mark.django_db
def new_place(client, new_vendor):
    def _new_place(
        name="Niagara Falls",
        description="Spectacular waterfall destination",
        price=0.00,
        image="place.jpg",
        is_active=True,
        access_type="Free Access",
        coordinates="43.0896,-79.0849",
    ):
        vendor = new_vendor()
        vendor.save()
        place = models.Place(
            vendor_id=vendor.id,
            name=name,
            description=description,
            price=price,
            image=image,
            is_active=is_active,
            access_type=access_type,
            coordinates=coordinates,
        )
        return place

    return _new_place


@pytest.fixture()
@pytest.mark.django_db
def new_stopover(client, new_vendor):
    def _new_stopover(
        name="Lisbon Rest Stop",
        description="Comfortable rest and transfer point",
        price=25.00,
        image="stopover.jpg",
        is_active=True,
        arrival_city="Lisbon",
        pricing_guide_json=None,
        transfer_details="Airport to city center transfer included",
    ):
        if pricing_guide_json is None:
            pricing_guide_json = {"single": 25.00, "couple": 40.00, "group": 100.00}
        vendor = new_vendor()
        vendor.save()
        stopover = models.Stopover(
            vendor_id=vendor.id,
            name=name,
            description=description,
            price=price,
            image=image,
            is_active=is_active,
            arrival_city=arrival_city,
            pricing_guide_json=pricing_guide_json,
            transfer_details=transfer_details,
        )
        return stopover

    return _new_stopover


@pytest.fixture()
@pytest.mark.django_db
def new_service_image(client, new_expedition):
    def _new_service_image(
        image="services/gallery/2026/06/jungle_gallery.jpg",
        alt_text="Scenic canopy view of Amazon rainforest",
    ):
        expedition = new_expedition()
        expedition.save()
        service_image = models.ServiceImage(
            image=image, alt_text=alt_text, content_object=expedition
        )
        return service_image

    return _new_service_image
