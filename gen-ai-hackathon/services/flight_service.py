from .langflow_service import LangflowClient

client = LangflowClient()

def get_flight_suggestions(origin, destination, date):
    inputs = {
        "origin": origin,
        "destination": destination,
        "date": date
    }
    result = client.run_flow("flight_flow", inputs)
    return result["output"]
