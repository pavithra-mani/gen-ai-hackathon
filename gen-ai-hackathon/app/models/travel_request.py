from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import date

class TravelRequest(BaseModel):
    destination: str = Field(..., description="Destination city/country")
    start_date: date = Field(..., description="Trip start date")
    end_date: date = Field(..., description="Trip end date")
    budget: float = Field(..., gt=0, description="Total budget in USD")
    
    # Travel preferences
    travel_type: Literal["solo", "family", "kids", "elders"] = "solo"
    purpose: Literal["sightseeing", "adventure", "relaxation"] = "sightseaming"
    
    # Booking needs
    need_flights: bool = True
    need_hotels: bool = True
    
    # Flight details
    origin: Optional[str] = None
    adults: int = Field(1, ge=1, le=9)
    children: int = Field(0, ge=0, le=9)
    
    # Hotel preferences
    hotel_rating: Optional[int] = Field(None, ge=1, le=5)
    rooms: int = Field(1, ge=1)

class FlightSearchRequest(BaseModel):
    origin: str
    destination: str
    departure_date: date
    return_date: Optional[date] = None
    adults: int = 1
    children: int = 0
    max_price: Optional[float] = None

class HotelSearchRequest(BaseModel):
    destination: str
    checkin_date: date
    checkout_date: date
    adults: int = 1
    rooms: int = 1
    max_price_per_night: Optional[float] = None
    min_rating: Optional[int] = None