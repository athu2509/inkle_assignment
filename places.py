import httpx
import logging
from cachetools import TTLCache
from utils import haversine_distance

logger = logging.getLogger(__name__)

# Cache: 100 items, 1 hour (3600 seconds) TTL
places_cache = TTLCache(maxsize=100, ttl=3600)

USER_AGENT = "MyTourismApp/1.0"

OVERPASS_URL = "https://overpass-api.de/api/interpreter"

async def get_places(lat: float, lon: float) -> list[str]:
    """
    Get nearby tourist places using Overpass API.
    Returns list of place names (max 5).
    Prioritizes major tourist attractions, famous landmarks, and must-visit places.
    """
    cache_key = f"{lat},{lon}"
    if cache_key in places_cache:
        logger.info(f"Cache hit for places: {cache_key}")
        return places_cache[cache_key]


    # Simpler, faster Overpass query
    # Focus on tourism attractions only, smaller radius for faster response
    query = f"""
    [out:json][timeout:15];
    (
      node["tourism"~"attraction|museum|zoo|theme_park|viewpoint"]["name"](around:5000,{lat},{lon});
      way["tourism"~"attraction|museum|zoo|theme_park"]["name"](around:5000,{lat},{lon});
      node["historic"~"castle|palace|monument|memorial"]["name"](around:5000,{lat},{lon});
      way["historic"~"castle|palace|monument|memorial"]["name"](around:5000,{lat},{lon});
      node["leisure"="park"]["name"]["wikipedia"](around:5000,{lat},{lon});
      way["leisure"="park"]["name"]["wikipedia"](around:5000,{lat},{lon});
    );
    out center;
    """
    
    headers = {
        "User-Agent": USER_AGENT
    }

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(OVERPASS_URL, data={"data": query}, headers=headers)
            response.raise_for_status()
            data = response.json()
    except Exception as e:
        logger.error(f"Overpass API error: {e}")
        # Return empty list on error instead of crashing
        places_cache[cache_key] = []
        return []

    elements = data.get("elements", [])
    logger.info(f"Overpass returned {len(elements)} elements for {lat},{lon}")
    
    # Process results with scoring system
    results = []
    seen_names = set()
    
    # Tourism types to exclude (accommodation, not attractions)
    excluded_tourism_types = {"hotel", "motel", "hostel", "guest_house", "apartment", "chalet"}
    
    for el in elements:
        tags = el.get("tags", {})
        name = tags.get("name")
        if not name:
            continue
        
        # Skip accommodation
        tourism_type = tags.get("tourism", "")
        if tourism_type in excluded_tourism_types:
            continue
            
        if name in seen_names:
            continue
            
        # Get coords
        if el["type"] == "node":
            p_lat, p_lon = el["lat"], el["lon"]
        else:
            center = el.get("center", {})
            p_lat, p_lon = center.get("lat"), center.get("lon")
            
        if p_lat is None or p_lon is None:
            continue
            
        dist = haversine_distance(lat, lon, p_lat, p_lon)
        
        # Scoring system: prioritize by type and distance
        score = 0
        
        # Higher priority for certain types
        tourism_type = tags.get("tourism", "")
        historic_type = tags.get("historic", "")
        leisure_type = tags.get("leisure", "")
        
        # Highest priority
        if tourism_type == "museum":
            score += 100
        elif tourism_type in ["zoo", "theme_park", "aquarium"]:
            score += 95
        elif tourism_type == "attraction":
            score += 90
        elif tourism_type == "viewpoint":
            score += 70
        
        # Historic sites
        elif historic_type in ["castle", "palace", "fort"]:
            score += 95
        elif historic_type in ["monument", "memorial"]:
            score += 85
        elif historic_type in ["ruins", "archaeological_site"]:
            score += 80
        elif historic_type:  # Any other historic
            score += 60
        
        # Parks and gardens
        elif leisure_type in ["park", "garden"]:
            # Check if it has tourism tag to boost score
            if tags.get("tourism"):
                score += 75  # Famous park
            else:
                score += 50  # Regular park
        else:
            score += 40
        
        # Bonus for having Wikipedia link (indicates notability)
        if tags.get("wikipedia") or tags.get("wikidata"):
            score += 20
        
        # Closer places get higher scores (inverse distance)
        # Max distance is 8km, so closer = higher score
        proximity_score = max(0, 40 - (dist * 5))  # Nearby places get up to 40 bonus points
        score += proximity_score
        
        results.append({
            "name": name,
            "distance": dist,
            "score": score,
            "type": tourism_type or historic_type
        })
        seen_names.add(name)

    # Sort by score (descending), then by distance (ascending)
    results.sort(key=lambda x: (-x["score"], x["distance"]))
    
    # Take top 5 names
    top_places = [r["name"] for r in results[:5]]
    
    # Update cache
    places_cache[cache_key] = top_places
    return top_places
