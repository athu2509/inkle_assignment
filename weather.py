import httpx
import logging
from datetime import datetime
from zoneinfo import ZoneInfo

logger = logging.getLogger(__name__)

USER_AGENT = "MyTourismApp/1.0"

async def get_weather(lat: float, lon: float) -> dict:
    """
    Get current weather and rain chance from Open-Meteo.
    Timezone: Asia/Kolkata.
    """
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m",
        "hourly": "precipitation_probability",
        "timezone": "Asia/Kolkata",
        "forecast_days": 1
    }
    headers = {
        "User-Agent": USER_AGENT
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()

    # Extract current temp
    current = data.get("current", {})
    current_temp = current.get("temperature_2m")

    # Extract rain chance
    # Find the hourly slot that matches the current hour
    hourly = data.get("hourly", {})
    times = hourly.get("time", [])
    probs = hourly.get("precipitation_probability", [])
    
    rain_chance = 0
    if times and probs:
        # Current time in Asia/Kolkata
        tz = ZoneInfo("Asia/Kolkata")
        now = datetime.now(tz)
        
        # Open-Meteo returns strings like "2023-11-22T14:00"
        # We construct the matching string for the current hour
        current_hour_str = now.strftime("%Y-%m-%dT%H:00")
        
        try:
            index = times.index(current_hour_str)
            rain_chance = probs[index]
        except ValueError:
            # If exact match fails, find the closest time
            # (This handles edge cases where API might return different intervals)
            best_diff = float('inf')
            best_idx = 0
            
            for i, t_str in enumerate(times):
                try:
                    t_dt = datetime.strptime(t_str, "%Y-%m-%dT%H:%M").replace(tzinfo=tz)
                    diff = abs((t_dt - now).total_seconds())
                    if diff < best_diff:
                        best_diff = diff
                        best_idx = i
                except ValueError:
                    continue
            
            if probs:
                rain_chance = probs[best_idx]

    return {
        "temperature_c": current_temp,
        "rain_chance_percent": rain_chance
    }
