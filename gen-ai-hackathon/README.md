# Travel Planner Backend with LangFlow

AI-powered travel planning API with flight booking, hotel search, and budget optimization.

## Features

✅ Flight search (Amadeus API)
✅ Hotel search (Booking.com via RapidAPI)
✅ Budget calculation & breakdown
✅ LangFlow integration for AI recommendations
✅ Support for solo, family, kids, elders travel types
✅ RESTful API with FastAPI
✅ Docker support

## Quick Start

### 1. Setup Environment

```bash
# Clone repository
git clone <your-repo>
cd travel-planner-backend

# Copy environment file
cp .env.example .env

# Edit .env with your API keys
nano .env
```

### 2. Get API Keys

- **Amadeus**: https://developers.amadeus.com (free tier available)
- **RapidAPI**: https://rapidapi.com/apidojo/api/booking-com
- **OpenAI**: https://platform.openai.com

### 3. Run with Docker

```bash
docker-compose up -d
```

### 4. Run Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Run API
python -m app.main

# In another terminal, run LangFlow
langflow run
```

## API Endpoints

### Create Travel Plan
```bash
POST /api/v1/plan
```

Request:
```json
{
  "destination": "Paris",
  "start_date": "2025-06-01",
  "end_date": "2025-06-07",
  "budget": 3000,
  "origin": "NYC",
  "adults": 2,
  "travel_type": "family",
  "need_flights": true,
  "need_hotels": true
}
```

Response:
```json
{
  "destination": "Paris",
  "duration_days": 6,
  "flights": [...],
  "hotels": [...],
  "budget": {
    "flights": 800,
    "hotels": 900,
    "daily_food": 300,
    "attractions": 180,
    "local_transport": 120,
    "shopping_buffer": 300,
    "total": 2600,
    "remaining": 400,
    "per_day_estimate": 433.33
  },
  "recommendations": "...",
  "warnings": []
}
```

### Search Flights Only
```bash
POST /api/v1/flights/search
```

### Search Hotels Only
```bash
POST /api/v1/hotels/search
```

## LangFlow Flows

The backend integrates with LangFlow for AI-powered recommendations. Create these flows in LangFlow UI:

### 1. Recommendation Flow
- Input: Travel details
- LLM: Generate personalized recommendations
- Output: Formatted travel advice

### 2. Budget Optimization Flow
- Input: Budget constraints
- LLM: Suggest cost-saving strategies
- Output: Optimization tips

## Development

```bash
# Install dev dependencies
pip install -r requirements.txt

# Run tests
pytest

# Format code
black app/

# Lint
flake8 app/
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- LangFlow UI: http://localhost:7860

## Architecture

```
User Request → FastAPI → Services (Flight/Hotel/Budget) → External APIs
                    ↓
              LangFlow Service → LLM Recommendations
                    ↓
            Combined Response → User
```

## Budget Calculation Logic

- **Flights**: Up to 40% of budget
- **Hotels**: Up to 35% of budget  
- **Food**: $50/day
- **Attractions**: $30/day
- **Transport**: $20/day
- **Shopping**: 10% buffer

## Troubleshooting

**Amadeus API 401**: Check API key and secret in .env
**RapidAPI Timeout**: Free tier has rate limits, retry after a minute
**LangFlow Connection**: Ensure LangFlow is running on port 7860

## License

MIT