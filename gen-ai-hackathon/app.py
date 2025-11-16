import os
import requests
import json
import time 
from flask import Flask, render_template, request, redirect, url_for
from dotenv import load_dotenv

# --- LLM API Configuration ---
GEMINI_MODEL = "gemini-2.5-flash-preview-09-2025"
GEMINI_API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"

# Load env variables
load_dotenv()

# Safely load keys
AMADEUS_API_KEY = os.getenv("AMADEUS_API_KEY")
AMADEUS_API_SECRET = os.getenv("AMADEUS_API_SECRET")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY") 

print("AMADEUS_API_KEY Loaded:", bool(AMADEUS_API_KEY))
print("GEMINI_API_KEY Loaded:", bool(GEMINI_API_KEY))

app = Flask(__name__)


def call_gemini_api(payload):
    """Generic function to call the Gemini API with exponential backoff."""
    if not GEMINI_API_KEY:
        return {"text": "ERROR: GEMINI_API_KEY is not configured."}

    headers = {"Content-Type": "application/json"}
    max_retries = 3
    initial_delay = 1
    
    for attempt in range(max_retries):
        try:
            response = requests.post(
                f"{GEMINI_API_URL}?key={GEMINI_API_KEY}",
                headers=headers,
                data=json.dumps(payload)
            )
            response.raise_for_status()
            
            result = response.json()
            analysis_text = result.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', 'Analysis failed to return text.')
            
            return {"text": analysis_text}

        except requests.exceptions.HTTPError as e:
            print(f"HTTP Error on attempt {attempt + 1}: {e}")
            if e.response.status_code in [429, 500, 503] and attempt < max_retries - 1:
                delay = initial_delay * (2 ** attempt)
                time.sleep(delay)
                continue
            return {"text": f"ERROR: Gemini API HTTP Error after retries. Details: {e}"}
        except Exception as e:
            print(f"Gemini API or Parsing Error: {e}")
            return {"text": f"ERROR: Failed to call or parse Gemini response. Details: {e}"}
    
    return {"text": "ERROR: Max retries exceeded when calling Gemini API."}


def analyze_data_with_gemini(data_json, analysis_prompt, system_prompt):
    """Calls Gemini for non-grounded (flights/hotels) analysis."""
    full_prompt = f"{analysis_prompt}\n\nDATA TO ANALYZE (JSON):\n{data_json}"

    payload = {
        "contents": [
            {"parts": [{"text": full_prompt}]}
        ],
        "systemInstruction": {
            "parts": [{"text": system_prompt}]
        }
    }
    
    result = call_gemini_api(payload)
    return result["text"]

def get_local_recommendations(destination):
    """Calls Gemini for grounded (tourist spots) analysis."""
    system_prompt = (
        "You are an expert local guide. Your goal is to provide a friendly, conversational, and comprehensive summary of "
        "must-see spots. Use Markdown formatting (like bold text and lists) for clarity."
    )
    
    analysis_prompt = (
        f"What are the top 3-4 must-see tourist attractions in {destination}, and what is the best public transport "
        f"route or walking route to get to each spot from the city center?"
    )

    payload = {
        "contents": [
            {"parts": [{"text": analysis_prompt}]}
        ],
        "systemInstruction": {
            "parts": [{"text": system_prompt}]
        },
        "tools": [{"google_search": {}}]
    }

    result = call_gemini_api(payload)
    return result["text"]


# -------------------------------------------------------
# 🔹 Amadeus Token
# -------------------------------------------------------
def get_amadeus_access_token():
    url = "https://test.api.amadeus.com/v1/security/oauth2/token"
    data = {
        "grant_type": "client_credentials",
        "client_id": AMADEUS_API_KEY,
        "client_secret": AMADEUS_API_SECRET
    }
    headers = {"Content-Type": "application/x-www-form-urlencoded"}

    response = requests.post(url, headers=headers, data=data)
    response_json = response.json()
    return response_json.get("access_token")

# -------------------------------------------------------
# 🔹 Flight Search
# -------------------------------------------------------
def search_flights(origin, destination, date):
    token = get_amadeus_access_token()

    url = "https://test.api.amadeus.com/v2/shopping/flight-offers"
    params = {
        "originLocationCode": origin,
        "destinationLocationCode": destination,
        "departureDate": date,
        "adults": 1,
        "max": 5
    }
    headers = {"Authorization": f"Bearer {token}"}

    response = requests.get(url, headers=headers, params=params)
    raw_flight_data = response.json()

    # --- Gemini Analysis Step ---
    if raw_flight_data.get("data"):
        simplified_data = json.dumps(raw_flight_data.get("data"))

        system_prompt = (
            "You are a friendly and enthusiastic flight expert. Provide a conversational, multi-paragraph summary. "
            "Start with a friendly greeting and highlight the successful booking."
        )
        
        analysis_prompt = (
            f"Analyze the following flight offers for your trip from {origin} to {destination}. "
            f"Identify the single best value flight offer (balancing price, duration, and stops). "
            f"In your response, clearly state the selected Flight ID, airline, price, and briefly explain why it's the perfect choice."
        )

        return analyze_data_with_gemini(simplified_data, analysis_prompt, system_prompt)
    
    return raw_flight_data

# -------------------------------------------------------
# 🔹 Hotel Search Helpers (Unchanged)
# -------------------------------------------------------
def get_hotels_by_city(city_code, token):
    url = "https://test.api.amadeus.com/v1/reference-data/locations/hotels/by-city"
    params = {"cityCode": city_code}
    headers = {"Authorization": f"Bearer {token}"}
    r = requests.get(url, params=params, headers=headers).json()
    try:
        hotels = [h["hotelId"] for h in r.get("data", [])]
        return hotels[:20]
    except:
        return []

def get_hotel_offers(hotel_ids, token, check_in, check_out):
    url = "https://test.api.amadeus.com/v3/shopping/hotel-offers"
    params = {
        "hotelIds": ",".join(hotel_ids),
        "checkInDate": check_in,
        "checkOutDate": check_out,
        "adults": 1
    }
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(url, params=params, headers=headers).json()
    return resp

# -------------------------------------------------------
# 🔹 Hotel Search
# -------------------------------------------------------
def search_hotels(city_code, check_in, check_out):
    """Wrapper to fetch hotel IDs then get offers, analyzed by Gemini."""
    token = get_amadeus_access_token()

    hotel_ids = get_hotels_by_city(city_code, token)
    if not hotel_ids:
        return {"error": "No hotels found for this city."}

    raw_offers = get_hotel_offers(hotel_ids, token, check_in, check_out)

    # --- Gemini Analysis Step ---
    if raw_offers.get("data"):
        simplified_data = {
            "offers": raw_offers.get("data", []),
            "hotels_info": raw_offers.get("included", {}).get("hotels", {})
        }

        system_prompt = (
            "You are a friendly and professional hotel concierge. Provide a conversational, multi-paragraph summary. "
            "Start with an excited statement about the destination and finding the perfect stay."
        )
        
        analysis_prompt = (
            f"Analyze the following hotel offers for your stay in {city_code}, check-in {check_in}. "
            f"Identify the single best hotel offer for a standard traveler seeking excellent value and comfort. "
            f"In your response, clearly state the Hotel Offer ID, Hotel Name, Price, and highlight a couple of key amenities."
        )

        return analyze_data_with_gemini(json.dumps(simplified_data), analysis_prompt, system_prompt)

    return raw_offers


# -------------------------------------------------------
# 🔹 Login Page (Unchanged)
# -------------------------------------------------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        return redirect(url_for("home"))
    return render_template("login.html")

# -------------------------------------------------------
# 🔹 Home Page (Unchanged)
# -------------------------------------------------------
@app.route("/home")
def home():
    return render_template("home.html")

# -------------------------------------------------------
# 🔹 Generate Travel Results
# -------------------------------------------------------
@app.route("/generate", methods=["POST"])
def generate():
    origin = request.form["origin"]
    destination = request.form["destination"]
    start_date = request.form["start_date"]
    end_date = request.form["end_date"]
    budget = request.form["budget"]
    travel_type = request.form["travel_type"]
    flights_required = request.form["flights"]

    # Basic city → IATA map
    city_to_airport = {
        "madrid": "MAD",
        "new york": "NYC",
        "paris": "PAR",
        "london": "LON",
        "barcelona": "BCN"
    }

    origin_code = city_to_airport.get(origin.lower(), "MAD")
    destination_code = city_to_airport.get(destination.lower(), "MAD")

    # ✈️ FLIGHT SEARCH
    flight_summary = "Flights not required or API error occurred."
    try:
        if flights_required.lower() == "yes" and origin_code != destination_code:
            flight_result = search_flights(origin_code, destination_code, start_date)
            if isinstance(flight_result, str):
                flight_summary = flight_result
            else:
                flight_summary = "Flight search failed or returned unexpected structure."
        elif origin_code == destination_code:
             flight_summary = "Origin and destination cannot be the same."
    except Exception as e:
        print("Flight API Error:", e)
        flight_summary = f"Flight API Error: {str(e)}"

    # 🏨 HOTEL SEARCH
    hotel_summary = "Hotel search failed or API error occurred."
    try:
        hotel_result = search_hotels(destination_code, start_date, end_date)
        if isinstance(hotel_result, str):
            hotel_summary = hotel_result
        else:
            hotel_summary = "Hotel search failed or returned unexpected structure."
    except Exception as e:
        print("Hotel API Error:", e)
        hotel_summary = f"Hotel API Error: {str(e)}"
    
    # 🗺️ LOCAL RECOMMENDATIONS
    local_summary = f"Couldn't fetch local recommendations for {destination.title()}."
    try:
        destination_name = destination.title() 
        local_summary = get_local_recommendations(destination_name)
    except Exception as e:
        print("Local Recs Gemini Error:", e)
        local_summary = f"Local Recommendation Error: {str(e)}"

    # Return Final Result
    return render_template(
        "result.html",
        flight_summary=flight_summary,
        hotel_summary=hotel_summary,
        local_summary=local_summary,
        origin=origin,
        dest=destination,
        start=start_date,
        end=end_date,
        budget=budget,
        travel_type=travel_type
    )

# -------------------------------------------------------
# Run App
# -------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)