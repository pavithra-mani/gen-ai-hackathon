from fastapi import APIRouter, HTTPException
from app.models.travel_request import TravelRequest, FlightSearchRequest, HotelSearchRequest
from app.models.travel_response import TravelPlan
from app.services.flight_service import FlightService
from app.services.hotel_service import HotelService
from app.services.budget_service import BudgetService
from app.services.langflow_service import LangFlowService

router = APIRouter()

flight_service = FlightService()
hotel_service = HotelService()
budget_service = BudgetService()
langflow_service = LangFlowService()

@router.post("/plan", response_model=TravelPlan)
async def create_travel_plan(request: TravelRequest):
    """Generate complete travel plan with flights, hotels, and budget"""
    
    try:
        duration = (request.end_date - request.start_date).days
        
        # Search flights
        flights = []
        if request.need_flights and request.origin:
            flight_req = FlightSearchRequest(
                origin=request.origin,
                destination=request.destination,
                departure_date=request.start_date,
                return_date=request.end_date,
                adults=request.adults,
                children=request.children,
                max_price=request.budget * 0.4  # Max 40% of budget on flights
            )
            flights = await flight_service.search_flights(flight_req)
        
        # Search hotels
        hotels = []
        if request.need_hotels:
            hotel_req = HotelSearchRequest(
                destination=request.destination,
                checkin_date=request.start_date,
                checkout_date=request.end_date,
                adults=request.adults,
                rooms=request.rooms,
                max_price_per_night=request.budget * 0.35 / duration,  # Max 35% for hotels
                min_rating=request.hotel_rating
            )
            hotels = await hotel_service.search_hotels(hotel_req)
        
        # Calculate budget
        budget = budget_service.calculate_budget(
            total_budget=request.budget,
            duration_days=duration,
            flights=flights,
            hotels=hotels
        )
        
        # Generate recommendations using LangFlow
        recommendations = await langflow_service.generate_recommendations({
            "destination": request.destination,
            "duration": duration,
            "budget": request.budget,
            "travel_type": request.travel_type,
            "flight_cost": budget.flights,
            "hotel_cost": budget.hotels,
            "remaining_budget": budget.remaining
        })
        
        # Check for warnings
        warnings = []
        if budget.remaining < 0:
            warnings.append(f"Budget exceeded by ${abs(budget.remaining):.2f}")
        if budget.remaining < budget.total * 0.1:
            warnings.append("Very tight budget - consider reducing costs")
        
        return TravelPlan(
            destination=request.destination,
            duration_days=duration,
            flights=flights,
            hotels=hotels,
            budget=budget,
            recommendations=recommendations,
            warnings=warnings
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/flights/search")
async def search_flights(request: FlightSearchRequest):
    """Search for flights only"""
    try:
        flights = await flight_service.search_flights(request)
        return {"flights": flights, "count": len(flights)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/hotels/search")
async def search_hotels(request: HotelSearchRequest):
    """Search for hotels only"""
    try:
        hotels = await hotel_service.search_hotels(request)
        return {"hotels": hotels, "count": len(hotels)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

