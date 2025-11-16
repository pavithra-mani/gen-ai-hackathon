import os
import json
import requests

LANGFLOW_BASE_URL = os.getenv("LANGFLOW_URL")  # example: "http://localhost:7860/api/v1"
LANGFLOW_API_KEY = os.getenv("LANGFLOW_API_KEY")

class LangflowClient:
    def __init__(self):
        self.headers = {
            "x-api-key": LANGFLOW_API_KEY,
            "Content-Type": "application/json"
        }

    def run_flow(self, flow_name, inputs):
        flow_path = os.path.join(os.path.dirname(__file__), "..", "flows", f"{flow_name}.json")

        with open(flow_path) as f:
            flow_json = json.load(f)

        payload = {
            "flow": flow_json,
            "inputs": inputs
        }

        response = requests.post(
            f"{LANGFLOW_BASE_URL}/run",
            headers=self.headers,
            json=payload,
            timeout=120
        )

        response.raise_for_status()
        return response.json()
