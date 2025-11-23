# Error Handling Demo - Tourism Agent 🛡️

This document demonstrates how the Tourism Agent handles various error scenarios, particularly for **non-existent places**.

## Error Handling Summary

The Tourism Agent has **3 layers** of error handling:

1. **Geocoding Errors** (404/503) - When a place cannot be found or geocoding service fails
2. **Graceful Degradation** - Returns partial results if weather/places API fails
3. **Partial Failure Messages** - Informs users when specific services fail

---

## 🔴 Non-Existent Place Errors

### Test Case 1: Completely Made-Up Place

**Request:**
```bash
curl "http://localhost:8000/plan?place=Atlantis12345"
```

**Response:**
```json
{
  "detail": {
    "error": "I don't know this place exists: atlantis12345"
  }
}
```

**HTTP Status:** `404 Not Found`

---

### Test Case 2: Random String

**Request:**
```bash
curl "http://localhost:8000/plan?place=XYZ999RandomPlace"
```

**Response:**
```json
{
  "detail": {
    "error": "I don't know this place exists: xyz999randomplace"
  }
}
```

**HTTP Status:** `404 Not Found`

---

### Test Case 3: Fictional Place

**Request:**
```bash
curl "http://localhost:8000/plan?place=Neverland"
```

**Response:**
```json
{
  "detail": {
    "error": "I don't know this place exists: neverland"
  }
}
```

**HTTP Status:** `404 Not Found`

---

### Test Case 4: Empty/Whitespace Input

**Request:**
```bash
curl "http://localhost:8000/plan?place=%20%20%20"
```

**Response:**
```json
{
  "detail": {
    "error": "I don't know this place exists: "
  }
}
```

**HTTP Status:** `404 Not Found`

---

## ✅ Successful Request (For Comparison)

**Request:**
```bash
curl "http://localhost:8000/plan?place=Paris"
```

**Response:**
```json
{
  "place": "Paris, Île-de-France, France métropolitaine, France",
  "lat": 48.8534951,
  "lon": 2.3483915,
  "weather": {
    "temperature": 8.5,
    "precipitation_probability": 20
  },
  "places": [
    "Musée du Louvre",
    "Musée d'Orsay",
    "Tour Eiffel",
    "Cathédrale Notre-Dame de Paris",
    "Arc de Triomphe"
  ],
  "message": "success",
  "summary": "In Paris it's currently 8.5°C with a 20% chance of rain. And these are the places you can go: Musée du Louvre, Musée d'Orsay, ..."
}
```

**HTTP Status:** `200 OK`

---

## 🟡 Partial Failure (Real Place, API Issues)

**Scenario:** Place exists, but weather/places API fails

**Response:**
```json
{
  "place": "London, Greater London, England, United Kingdom",
  "lat": 51.5074,
  "lon": -0.1278,
  "weather": null,
  "places": [
    "British Museum",
    "Tower of London",
    "Buckingham Palace"
  ],
  "message": "partial success: failed to fetch weather",
  "summary": "In London these are the places you can go: British Museum, Tower of London, Buckingham Palace"
}
```

**HTTP Status:** `200 OK` (with degraded data)

---

## Code Implementation

The error handling is implemented in [`main.py`](file:///c:/all%20projects/inkle/tourism-agent/main.py#L141-L148):

```python
# 1. Geocoding (Sequential, required)
try:
    geo = await get_geocode(place_name)
except ValueError as e:
    # Place not found - Returns 404
    raise HTTPException(status_code=404, detail={"error": str(e)})
except Exception as e:
    logger.error(f"Geocoding error: {e}")
    # Service unavailable - Returns 503
    raise HTTPException(status_code=503, detail="Geocoding service unavailable")
```

**Graceful degradation** for weather/places (Lines 167-192):

```python
# Use gather with return_exceptions=True for partial failures
results = await asyncio.gather(*tasks, return_exceptions=True)

# Map results back
if isinstance(w_res, Exception):
    logger.error(f"Weather error: {w_res}")
    weather_res = None  # Continue without weather
else:
    weather_res = w_res

if isinstance(p_res, Exception):
    logger.error(f"Places error: {p_res}")
    places_res = []  # Continue without places
else:
    places_res = p_res
```

---

## Testing Error Handling

### Using the Demo Script

Run the comprehensive error demo:

```bash
python demo_errors.py
```

### Using curl

```bash
# Non-existent place
curl "http://localhost:8000/plan?place=Atlantis12345"

# Valid place
curl "http://localhost:8000/plan?place=Tokyo"

# Empty input
curl "http://localhost:8000/plan?place=%20"
```

### Using the Web UI

1. Open http://localhost:8000
2. Try these queries:
   - ✅ "What's the weather in Paris?"
   - ❌ "Plan my trip to Atlantis12345"
   - ❌ "I want to visit XYZ999"

### Using the CLI Client

```bash
python client.py
# Then type: "Atlantis12345"
```

---

## Error Response Structure

All errors follow this structure:

```json
{
  "detail": {
    "error": "Error message here"
  }
}
```

Or for simple errors:

```json
{
  "detail": "Error message string"
}
```

---

## HTTP Status Codes

| Status Code | Meaning | Example |
|-------------|---------|---------|
| **200** | Success | Place found and data retrieved |
| **200** | Partial Success | Place found but weather/places API failed |
| **404** | Not Found | Place doesn't exist |
| **503** | Service Unavailable | Geocoding service is down |

---

## Logging

All errors are logged for debugging:

```python
logger.error(f"Geocoding error: {e}")
logger.error(f"Weather error: {w_res}")
logger.error(f"Places error: {p_res}")
```

Check logs with:
```bash
# In the terminal running uvicorn
# You'll see INFO and ERROR logs
```

---

## User-Friendly Error Messages

The error messages are designed to be user-friendly:

- ❌ "I don't know this place exists: atlantis12345"
- ✅ Natural language, not technical jargon
- ✅ Lowercase place name for consistency
- ✅ Clear indication of what went wrong

---

## Best Practices Implemented

✅ **Graceful degradation** - Return partial results when possible  
✅ **User-friendly errors** - Natural language error messages  
✅ **Proper HTTP status codes** - 404 for not found, 503 for service issues  
✅ **Logging** - All errors logged for debugging  
✅ **Structured responses** - Consistent JSON error format  
✅ **No crashes** - Application continues running after errors  

---

## Future Improvements

Consider adding:

1. **Input validation** - Check for empty strings before geocoding
2. **Retry logic** - Retry failed API calls with exponential backoff
3. **Rate limiting** - Prevent API abuse
4. **Custom error codes** - Application-specific error codes
5. **Error monitoring** - Integration with error tracking services (Sentry, etc.)

---

## Related Files

- [main.py](file:///c:/all%20projects/inkle/tourism-agent/main.py) - Main error handling logic
- [demo_errors.py](file:///c:/all%20projects/inkle/tourism-agent/demo_errors.py) - Comprehensive error testing
- [geocode.py](file:///c:/all%20projects/inkle/tourism-agent/geocode.py) - Geocoding with error handling
- [README.md](file:///c:/all%20projects/inkle/tourism-agent/README.md#L22) - Error handling feature description
