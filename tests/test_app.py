import pytest
import respx
from httpx import Response
from fastapi.testclient import TestClient
from main import app
from geocode import geocode_cache
from places import places_cache

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_caches():
    geocode_cache.clear()
    places_cache.clear()

@pytest.mark.asyncio
async def test_plan_full_success(respx_mock):
    # Mock Geocode
    respx_mock.get("https://nominatim.openstreetmap.org/search").mock(
        return_value=Response(200, json=[
            {"lat": "12.9716", "lon": "77.5946", "display_name": "Bangalore, Karnataka, India"}
        ])
    )
    
    # Mock Weather
    # We need to return enough hourly data or handle the parsing logic.
    # The logic looks for current hour. We can just provide a list and the logic will pick one or 0.
    respx_mock.get("https://api.open-meteo.com/v1/forecast").mock(
        return_value=Response(200, json={
            "current": {"temperature_2m": 24.5},
            "hourly": {
                "time": ["2023-01-01T00:00", "2023-01-01T01:00"], 
                "precipitation_probability": [10, 20]
            }
        })
    )
    
    # Mock Places
    respx_mock.post("https://overpass-api.de/api/interpreter").mock(
        return_value=Response(200, json={
            "elements": [
                {"type": "node", "lat": 12.9720, "lon": 77.5950, "tags": {"name": "Cubbon Park"}},
                {"type": "node", "lat": 12.9730, "lon": 77.5960, "tags": {"name": "Museum"}}
            ]
        })
    )

    response = client.get("/plan?place=Bangalore")
    assert response.status_code == 200
    data = response.json()
    
    assert data["place"] == "Bangalore, Karnataka, India"
    assert data["weather"]["temperature_c"] == 24.5
    assert "Cubbon Park" in data["places"]
    assert data["message"] == "success"
    assert "summary" in data

@pytest.mark.asyncio
async def test_geocode_not_found(respx_mock):
    # Mock Geocode empty list
    respx_mock.get("https://nominatim.openstreetmap.org/search").mock(
        return_value=Response(200, json=[])
    )
    
    response = client.get("/plan?place=Atlantis")
    assert response.status_code == 404
    assert response.json()["detail"]["error"] == "I don’t know this place exists: Atlantis"

@pytest.mark.asyncio
async def test_partial_failure_weather(respx_mock):
    # Mock Geocode
    respx_mock.get("https://nominatim.openstreetmap.org/search").mock(
        return_value=Response(200, json=[
            {"lat": "12.97", "lon": "77.59", "display_name": "Bangalore"}
        ])
    )
    
    # Mock Weather failure
    respx_mock.get("https://api.open-meteo.com/v1/forecast").mock(
        return_value=Response(500)
    )
    
    # Mock Places success
    respx_mock.post("https://overpass-api.de/api/interpreter").mock(
        return_value=Response(200, json={"elements": []})
    )

    response = client.get("/plan?place=Bangalore")
    assert response.status_code == 200
    data = response.json()
    
    assert data["weather"] is None
    assert data["places"] == []
    assert "failed to fetch weather" in data["message"]

@pytest.mark.asyncio
async def test_places_only(respx_mock):
    # Mock Geocode
    respx_mock.get("https://nominatim.openstreetmap.org/search").mock(
        return_value=Response(200, json=[
            {"lat": "12.97", "lon": "77.59", "display_name": "Bangalore"}
        ])
    )
    
    # Mock Places
    respx_mock.post("https://overpass-api.de/api/interpreter").mock(
        return_value=Response(200, json={"elements": []})
    )

    response = client.get("/plan?place=Bangalore&want_weather=false")
    assert response.status_code == 200
    data = response.json()
    
    assert data["weather"] is None
    assert data["places"] == []
    # Message should be success if we didn't want weather
    assert data["message"] == "success"
