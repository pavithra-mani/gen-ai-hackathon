from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    # API Keys - OpenRouter instead of OpenAI
    openrouter_api_key: str
    openrouter_model: str = "anthropic/claude-3.5-sonnet"
    
    # Amadeus API (for both Flights AND Hotels)
    amadeus_api_key: str
    amadeus_api_secret: str
    
    # LangFlow
    langflow_host: str = "localhost"
    langflow_port: int = 7860
    
    # App
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    debug: bool = True
    
    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()