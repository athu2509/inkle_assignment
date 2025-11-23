import httpx
import logging
from cachetools import TTLCache

# Configure logging
logger = logging.getLogger(__name__)

# Cache: 100 items, 24 hours (86400 seconds) TTL
geocode_cache = TTLCache(maxsize=100, ttl=86400)

USER_AGENT = "MyTourismApp/1.0"

async def get_geocode(place_name: str) -> dict:
    """
    Geocode a place name using Nominatim API.
    Returns dict with 'lat', 'lon', 'display_name'.
    Raises ValueError if place not found.
    """
    # Check cache
    if place_name in geocode_cache:
        logger.info(f"Cache hit for geocode: {place_name}")
        return geocode_cache[place_name]

    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": place_name,
        "format": "json",
        "limit": 1
    }
    headers = {
        "User-Agent": USER_AGENT
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()

    if not data:
        # Nominatim returns empty list if not found
        raise ValueError(f"I don’t know this place exists: {place_name}")

    # Prefer first result
    result = data[0]
    
    parsed = {
        "display_name": result.get("display_name"),
        "lat": float(result.get("lat")),
        "lon": float(result.get("lon"))
    }
    
    # Update cache
    geocode_cache[place_name] = parsed
    return parsed
