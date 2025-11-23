# Tourism Multi-Agent System 🌍✈️

A production-ready multi-agent tourism system built with FastAPI that intelligently plans trips by understanding natural language queries and providing weather forecasts and tourist attraction recommendations.

## 🎯 Features

### Core Functionality
- **AI-Powered Intent Detection**: Uses **Groq (Llama 3)** to understand complex natural language queries
  - "I want to go to Paris next week and see the sights" → Extracts Place: Paris, Intent: Places, Date: next week
  - Handles typos, context, and complex sentence structures
  - Falls back to regex/keyword matching if AI is unavailable
- **Multi-Agent Architecture**: Parent orchestrator with specialized child agents
  - **Geocoding Agent**: Converts place names to coordinates (Nominatim API)
  - **Weather Agent**: Real-time weather and precipitation forecasts (Open-Meteo API)
  - **Places Agent**: Tourist attractions within 5km radius (Overpass API)
- **Intelligent Output**: Context-aware natural language responses

### Performance & Reliability
- **Parallel Execution**: Weather and places fetched concurrently using `asyncio`
- **Smart Caching**: In-memory TTL cache (Geocode: 24h, Places: 1h)
- **Graceful Degradation**: Returns partial results if one agent fails
- **Error Handling**: User-friendly error messages for non-existent places

### User Interfaces
- **🌐 Web UI**: Beautiful interface at `http://localhost:8000`
- **💻 CLI Tool**: Simple command-line client (`python client.py`)
- **🔌 REST API**: Direct API access with full OpenAPI docs

## 🚀 Quick Start

### Installation

1. **Clone and install dependencies**:
   ```bash
   git clone <your-repo-url>
   cd tourism-agent
   pip install -r requirements.txt
   ```

2. **Configure Environment**:
   Create a `.env` file in the root directory:
   ```bash
   cp .env.example .env
   ```
   Add your Groq API key (get one from [console.groq.com](https://console.groq.com)):
   ```
   GROQ_API_KEY=your_api_key_here
   ```

3. **Run the server**:
   ```bash
   python -m uvicorn main:app --reload
   ```

3. **Access the application**:
   - Web UI: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - CLI: `python client.py`

### Docker

```bash
docker build -t tourism-agent .
docker run -p 8000:8000 tourism-agent
```

## 💬 Usage Examples

### Web Interface
Open http://localhost:8000 and type naturally:
- "What's the weather in Singapore?"
- "Bangalore places to visit"
- "I'm going to Paris, plan my trip"

### CLI
```bash
python client.py
# Then type: "temperature in Mumbai"
```

### API

**Smart Natural Language (Auto-detects intent)**:
```bash
curl "http://localhost:8000/plan?place=What's the temperature in London?"
# Returns: Weather only

curl "http://localhost:8000/plan?place=Places to visit in Tokyo"
# Returns: Places only

curl "http://localhost:8000/plan?place=Plan my trip to Paris"
# Returns: Both weather and places
```

**Explicit Parameters**:
```bash
# Weather + Places
curl "http://localhost:8000/plan?place=Bangalore"

# Weather only
curl "http://localhost:8000/plan?place=Bangalore&want_places=false"

# Places only
curl "http://localhost:8000/plan?place=Bangalore&want_weather=false"
```

## 📋 Example Outputs

### Example 1: Places Only
**Input**: "I'm going to go to Bangalore, let's plan my trip"

**Output**:
```
In Bangalore these are the places you can go,
Visvesvaraya Industrial and Technology Museum
Museum of Art and Photography
National Gallery of Modern Art
Bangalore Palace
Lalbagh Botanical Garden
```

### Example 2: Weather Only
**Input**: "What is the temperature in Bangalore?"

**Output**:
```
In Bangalore it's currently 24°C with a chance of 35% to rain.
```

### Example 3: Both
**Input**: "I'm going to Bangalore, what is the temperature there? And what are the places I can visit?"

**Output**:
```
In Bangalore it's currently 24°C with a chance of 35% to rain. And these are the places you can go:
Visvesvaraya Industrial and Technology Museum
Museum of Art and Photography
National Gallery of Modern Art
Bangalore Palace
Lalbagh Botanical Garden
```

## 🏗️ Architecture

```
User Query
    ↓
Intent Detection ──→ Determine: Weather? Places? Both?
    ↓
Place Extraction ──→ Extract city name from natural language
    ↓
Geocoding Agent ──→ Get coordinates (Nominatim)
    ↓
    ├─→ Weather Agent (Open-Meteo) ──┐
    └─→ Places Agent (Overpass) ─────┤ (Parallel)
                                      ↓
                Format Natural Language Response
```

## 🧪 Testing

```bash
# Run all tests
python -m pytest

# Run with coverage
python -m pytest --cov=.
```

## 📦 APIs Used

- **Groq** (AI/NLP): https://groq.com (Llama 3 model)
- **Nominatim** (geocoding): https://nominatim.openstreetmap.org
- **Open-Meteo** (weather): https://api.open-meteo.com
- **Overpass** (places): https://overpass-api.de

Most APIs are free! Groq requires a free API key. ✨

## ⚙️ Configuration

### Caching
- **Geocoding**: 24-hour TTL (coordinates don't change)
- **Places**: 1-hour TTL (attractions are relatively static)

*Note: For production scaling, replace in-memory cache with Redis*

### Timeouts
- **Geocoding**: 10 seconds
- **Weather**: 10 seconds  
- **Places**: 20 seconds

### Search Radius
- **Places**: 5km around the geocoded location

## 🚀 Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed deployment instructions for:
- Render (Free tier available)
- Railway
- Fly.io
- Docker + any cloud provider

## 📝 Documentation

- **[SUMMARY.md](SUMMARY.md)**: Technical approach, key decisions, and challenges
- **[DEPLOYMENT.md](DEPLOYMENT.md)**: Step-by-step deployment guide
- **API Docs**: http://localhost:8000/docs (when running)

## 🤝 API Politeness

This project respects API usage policies:
- Nominatim: Rate-limited, proper User-Agent header
- Open-Meteo: No rate limits
- Overpass: Reasonable timeouts and caching

## 📄 License

MIT




