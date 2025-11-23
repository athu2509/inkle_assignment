import os
import json
import logging
from groq import Groq
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logger = logging.getLogger(__name__)

# Initialize Groq client
# Note: It expects GROQ_API_KEY in environment variables
try:
    client = Groq(
        api_key=os.environ.get("GROQ_API_KEY"),
    )
except Exception as e:
    logger.warning(f"Failed to initialize Groq client: {e}. NLP features will be disabled.")
    client = None

MODEL = "llama-3.3-70b-versatile"

def analyze_query(query: str) -> dict:
    """
    Analyze a natural language query using Groq AI.
    Returns a dictionary with:
    - place: str (The destination)
    - intent: list[str] (["weather"], ["places"], or both)
    - date_context: str (Optional date/time info)
    """
    if not client:
        logger.error("Groq client not initialized.")
        return None

    system_prompt = """
    You are an intelligent intent detection assistant for a tourism app.
    Your goal is to extract the following from the user's query:
    1. "place": The specific city, country, or location the user is interested in. Normalize to a simple name (e.g., "Paris, France" -> "Paris").
       - CRITICAL: If the user input seems to be a person's name (e.g., "Asifa", "John"), a random string, or not a geographic location, return null for "place".
       - If the user asks "who is...", "what is...", without a clear travel intent to a place, return null.
    2. "intent": A list containing "weather" if they ask about climate/temp, "places" if they ask about sights/visiting, or both.
    3. "date_context": Any specific date or time mentioned (e.g., "next week", "tomorrow", "in December"). Return null if none.

    If the user explicitly asks to "plan a trip" or "go to", assume they want BOTH weather and places unless specified otherwise.
    
    Return ONLY a valid JSON object. No markdown formatting, no explanations.
    Example:
    User: "I want to go to Tokyo next week and see the sights."
    Response: {"place": "Tokyo", "intent": ["places"], "date_context": "next week"}
    
    User: "Plan a trip to London."
    Response: {"place": "London", "intent": ["weather", "places"], "date_context": null}
    
    User: "Asifa"
    Response: {"place": null, "intent": [], "date_context": null}
    """

    try:
        completion = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": query}
            ],
            temperature=0, # Deterministic
            max_tokens=1024,
            response_format={"type": "json_object"}
        )
        
        response_content = completion.choices[0].message.content
        logger.info(f"Groq Response: {response_content}")
        
        return json.loads(response_content)

    except Exception as e:
        logger.error(f"Error calling Groq API: {e}")
        return None
