from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class FlightOffer(BaseModel):
    id: str
    price: float
    currency: str = "USD"
    airline: str
    departure_time: datetime
    arrival_time: datetime
    duration: str
    stops: int
    booking_link: Optional[str] = None

class HotelOffer(BaseModel):
    id: str
    name: str
    price_per_night: float
    total_price: float
    currency: str = "USD"
    rating: float
    address: str
    amenities: List[str]
    booking_link: Optional[str] = None
    image_url: Optional[str] = None

class BudgetBreakdown(BaseModel):
    flights: float
    hotels: float
    daily_food: float
    attractions: float
    local_transport: float
    shopping_buffer: float
    total: float
    remaining: float
    per_day_estimate: float

class TravelPlan(BaseModel):
    destination: str
    duration_days: int
    flights: Optional[List[FlightOffer]] = []
    hotels: Optional[List[HotelOffer]] = []
    budget: BudgetBreakdown
    recommendations: Optional[str] = None
    warnings: List[str] = []