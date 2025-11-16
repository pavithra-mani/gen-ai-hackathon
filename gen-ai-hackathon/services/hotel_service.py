from .langflow_service import LangflowClient

client = LangflowClient()

def get_hotels(city, check_in, check_out, people):
    inputs = {
        "city": city,
        "check_in": check_in,
        "check_out": check_out,
        "people": people
    }
    result = client.run_flow("hotel_flow", inputs)
    return result["output"]
