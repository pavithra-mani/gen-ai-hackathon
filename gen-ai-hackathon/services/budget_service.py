from .langflow_service import LangflowClient

client = LangflowClient()

def get_budget_plan(destination, days, budget, people):
    inputs = {
        "destination": destination,
        "days": days,
        "budget": budget,
        "people": people
    }
    result = client.run_flow("budget_flow", inputs)
    return result["output"]  # depends on your flow structure
