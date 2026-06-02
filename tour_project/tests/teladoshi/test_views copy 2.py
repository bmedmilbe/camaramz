import pytest


@pytest.mark.django_db
def test_expedition_list_and_retrieve(client, new_expedition):
    expedition = new_expedition()
    expedition.slug = "jungle-canopy"
    expedition.save()

    # list
    resp = client.get("/api/expeditions/")
    assert resp.status_code == 200
    data = resp.json()
    assert "results" in data
    assert any(item["name"] == expedition.name for item in data["results"])

    # retrieve by slug
    detail = client.get(f"/api/expeditions/{expedition.slug}/")
    assert detail.status_code == 200
    detail_data = detail.json()
    assert detail_data["name"] == expedition.name


@pytest.mark.django_db
def test_expedition_search_filter(client, new_expedition):
    expedition = new_expedition(name="Unique Search Expedition")
    expedition.slug = "unique-search"
    expedition.save()

    resp = client.get("/api/expeditions/?search=Unique")
    assert resp.status_code == 200
    data = resp.json()
    assert any(item["name"] == expedition.name for item in data["results"])


@pytest.mark.django_db
def test_stay_list_and_retrieve(client, new_stay):
    stay = new_stay()
    stay.slug = "eco-lodge"
    stay.save()

    resp = client.get("/api/stays/")
    assert resp.status_code == 200
    data = resp.json()
    assert any(item["name"] == stay.name for item in data["results"])

    detail = client.get(f"/api/stays/{stay.slug}/")
    assert detail.status_code == 200
    assert detail.json()["name"] == stay.name


@pytest.mark.django_db
def test_fleet_list_and_retrieve(client, new_fleet):
    fleet = new_fleet()
    fleet.slug = "land-rover"
    fleet.save()

    resp = client.get("/api/fleet/")
    assert resp.status_code == 200
    data = resp.json()
    assert any(item["name"] == fleet.name for item in data["results"])

    detail = client.get(f"/api/fleet/{fleet.slug}/")
    assert detail.status_code == 200
    assert detail.json()["name"] == fleet.name


@pytest.mark.django_db
def test_restaurant_list_and_retrieve(client, new_restaurant):
    restaurant = new_restaurant()
    restaurant.slug = "safari-bistro"
    restaurant.save()

    resp = client.get("/api/restaurants/")
    assert resp.status_code == 200
    data = resp.json()
    assert any(item["name"] == restaurant.name for item in data["results"])

    detail = client.get(f"/api/restaurants/{restaurant.slug}/")
    assert detail.status_code == 200
    assert detail.json()["name"] == restaurant.name
