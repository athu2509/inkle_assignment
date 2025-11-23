import asyncio
import logging
import re
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from geocode import get_geocode
from weather import get_weather
from places import get_places
from utils import format_natural
from nlp_service import analyze_query

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


app = FastAPI(title="Tourism Agent")

# Mount static files for the web UI
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def root():
    """Redirect root to the web UI"""
    return RedirectResponse(url="/static/index.html")

def detect_intent(query: str) -> tuple[bool, bool]:
    """
    Detect user intent from natural language query.
    Returns: (want_weather, want_places)
    """
    query_lower = query.lower()
    
    # Keywords for weather intent (including common typos and variations)
    weather_keywords = [
        "temperature", "temp", "temperture", "temprature",  # typos included
        "weather", "climate", "forecast",
        "rain", "raining", "rainy", "precipitation",
        "hot", "cold", "warm", "cool",
        "sunny", "cloudy", "humid"
    ]
    
    # Keywords for places intent
    places_keywords = [
        "visit", "visiting", "places", "place", "location", "locations",
        "see", "seeing", "sights", "sightseeing",
        "attractions", "attraction", "tourist", "tourism",
        "go", "going", "where"
    ]
    
    has_weather_intent = any(keyword in query_lower for keyword in weather_keywords)
    has_places_intent = any(keyword in query_lower for keyword in places_keywords)
    
    # Check for explicit "plan" or "trip" which indicates wanting both
    plan_keywords = ["plan", "planning", "trip"]
    has_plan_intent = any(keyword in query_lower for keyword in plan_keywords)
    
    # If user explicitly says "plan" or "trip", they want both
    if has_plan_intent:
        return (True, True)
    
    # If user asks explicitly about both
    if has_weather_intent and has_places_intent:
        return (True, True)
    
    # If only weather keywords detected, return weather only
    if has_weather_intent and not has_places_intent:
        return (True, False)
    
    # If only places keywords detected, return places only
    if has_places_intent and not has_weather_intent:
        return (False, True)
    
    # If neither detected, default to places only (most common use case)
    return (False, True)

@app.get("/plan")
async def plan_trip(
    place: str,
    want_weather: bool = None,
    want_places: bool = None
):
    # Step 1: Try AI-based intent detection first
    ai_result = analyze_query(place)
    
    place_name = None
    
    if ai_result is not None:
        # AI ran successfully
        if ai_result.get("place"):
            place_name = ai_result["place"]
            intent = ai_result.get("intent", [])
            
            # Override flags if AI detected them
            if want_weather is None:
                want_weather = "weather" in intent
            if want_places is None:
                want_places = "places" in intent
                
            logger.info(f"AI Extraction: Place='{place_name}', Weather={want_weather}, Places={want_places}")
        else:
            # AI explicitly determined there is no place
            logger.info("AI determined the query does not contain a valid place.")
            # We do NOT fallback to regex here. We leave place_name as None.
            
    else:
        # Fallback to Regex Logic (only if AI failed to run)
        logger.info("AI extraction failed or disabled, falling back to regex.")
        
        # Step 1: Clean and normalize the input
        query = place.lower().strip()
        # Normalize all types of apostrophes and quotes
        query = query.replace("'", "'").replace("’", "'").replace("‘", "'").replace("`", "'")
        query = query.replace('"', '"').replace('“', '"').replace('”', '"')
        
        # Step 2: Remove common starting phrases using regex (most specific first)
        query = re.sub(r"^i'?m\s+going\s+to\s+go\s+to\s+", "", query)
        query = re.sub(r"^i\s+am\s+going\s+to\s+go\s+to\s+", "", query)
        query = re.sub(r"^i'?m\s+going\s+to\s+", "", query)
        query = re.sub(r"^i\s+am\s+going\s+to\s+", "", query)
        query = re.sub(r"^i\s+want\s+to\s+go\s+to\s+", "", query)
        query = re.sub(r"^i\s+want\s+to\s+visit\s+", "", query)
        query = re.sub(r"^(?:let'?s|lets)\s+go\s+to\s+", "", query)
        query = re.sub(r"^plan\s+(?:a|my)\s+trip\s+to\s+", "", query)
        query = re.sub(r"^go\s+to\s+", "", query)
        query = re.sub(r"^visit\s+", "", query)
        
        # Step 3: Extract place name
        
        # Try pattern: "in/at {place}"
        match = re.search(r'\b(?:in|at)\s+([a-z][a-z\s]{1,30}?)(?:\s*[,?]|\s+what|\s+where|\s+how|$)', query)
        if match:
            place_name = match.group(1).strip()
        
        # If not found, try pattern: "{place}, ..." or "{place} what/where/how"
        if not place_name:
            match = re.search(r'^([a-z][a-z\s]{1,30}?)(?:\s*[,?]|\s+what|\s+where|\s+how|\s+when)', query)
            if match:
                candidate = match.group(1).strip()
                # Exclude common words
                if candidate not in ['there', 'the', 'a', 'an', 'to', 'go']:
                    place_name = candidate
        
        # If still not found, take everything before first comma or question mark
        if not place_name:
            place_name = re.split(r'[,?]', query)[0].strip()
        
        # Final validation and cleanup
        place_name = place_name.strip(" .,!?")
        if not place_name or len(place_name) < 2:
            place_name = place.strip()  # Fallback to original if extraction failed
        
        # Step 4: Detect intent from CLEANED query
        if want_weather is None or want_places is None:
            detected_weather, detected_places = detect_intent(query)
            if want_weather is None:
                want_weather = detected_weather
            if want_places is None:
                want_places = detected_places
        
        logger.info(f"Regex Extraction: Place='{place_name}', Weather={want_weather}, Places={want_places}")


    # 1. Geocode (Sequential, required)
    if not place_name:
        # If we reached here with no place name (e.g. AI said null), return 404/400
        raise HTTPException(status_code=404, detail={"error": "I couldn't identify a valid place in your request."})


    # 1. Geocode (Sequential, required)
    try:
        geo = await get_geocode(place_name)
    except ValueError as e:
        # Place not found
        raise HTTPException(status_code=404, detail={"error": str(e)})
    except Exception as e:
        logger.error(f"Geocoding error: {e}")
        raise HTTPException(status_code=503, detail="Geocoding service unavailable")

    lat, lon = geo["lat"], geo["lon"]
    display_name = geo["display_name"]

    # 2. Parallel execution of Weather and Places
    weather_task = None
    places_task = None

    if want_weather:
        weather_task = asyncio.create_task(get_weather(lat, lon))
    
    if want_places:
        places_task = asyncio.create_task(get_places(lat, lon))

    # Wait for results
    weather_res = None
    places_res = None
    
    # We use gather with return_exceptions=True to handle partial failures
    tasks = []
    if weather_task: tasks.append(weather_task)
    if places_task: tasks.append(places_task)
    
    if tasks:
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Map results back to variables
        idx = 0
        if weather_task:
            w_res = results[idx]
            if isinstance(w_res, Exception):
                logger.error(f"Weather error: {w_res}")
                weather_res = None
            else:
                weather_res = w_res
            idx += 1
            
        if places_task:
            p_res = results[idx]
            if isinstance(p_res, Exception):
                logger.error(f"Places error: {p_res}")
                places_res = [] # Empty list on failure
            else:
                places_res = p_res

    # 3. Construct Response
    response_data = {
        "place": display_name,
        "lat": lat,
        "lon": lon,
        "weather": weather_res,
        "places": places_res if places_res is not None else [],
        "message": "success"
    }

    # Check for partial failures to update message
    failures = []
    if want_weather and weather_res is None:
        failures.append("weather")
    if want_places and places_res is None: 
        pass

    # Refined failure tracking
    msg_parts = []
    if want_weather and weather_res is None:
        msg_parts.append("failed to fetch weather")
    if want_places and (places_task and isinstance(results[tasks.index(places_task)], Exception)):
        msg_parts.append("failed to fetch places")
    
    if msg_parts:
        response_data["message"] = f"partial success: {', '.join(msg_parts)}"
    
    response_data["summary"] = format_natural(response_data)

    return response_data
