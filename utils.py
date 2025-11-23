import math

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance between two points 
    on the earth (specified in decimal degrees).
    Returns distance in kilometers.
    """
    # Convert decimal degrees to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

    # Haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    r = 6371  # Radius of earth in kilometers
    return c * r

def format_natural(data: dict) -> str:
    """
    Builds a natural language string from the response data.
    Adapts to different scenarios:
    - Weather only
    - Places only
    - Both weather and places
    """
    place = data.get("place", "Unknown Place")
    # Extract just the city/main name for cleaner output if it's long
    short_place = place.split(",")[0]
    
    weather = data.get("weather")
    places = data.get("places", [])
    
    # Determine what to show based on what's actually present and not None
    has_weather = weather is not None
    has_places = places and len(places) > 0
    
    if has_weather and has_places:
        # Both weather and places
        temp = weather.get("temperature_c")
        rain = weather.get("rain_chance_percent")
        result = f"In {short_place} it's currently {temp}°C with a chance of {rain}% to rain. And these are the places you can go:\n"
        result += "\n".join(places)
        return result
    
    elif has_weather and not has_places:
        # Weather only
        temp = weather.get("temperature_c")
        rain = weather.get("rain_chance_percent")
        return f"In {short_place} it's currently {temp}°C with a chance of {rain}% to rain."
    
    elif has_places and not has_weather:
        # Places only
        result = f"In {short_place} these are the places you can go,\n"
        result += "\n".join(places)
        return result
    
    else:
        # Neither available
        return f"Sorry, I couldn't find information for {short_place}."
