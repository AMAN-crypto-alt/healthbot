# backend/config.py
from pydantic import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Rasa
    RASA_URL: str = "http://localhost:5005/webhooks/rest/webhook"

    # Twilio
    TWILIO_ACCOUNT_SID: Optional[str] = None
    TWILIO_AUTH_TOKEN: Optional[str] = None
    TWILIO_WHATSAPP_FROM: Optional[str] = None
    TWILIO_SMS_FROM: Optional[str] = None
    TWILIO_WEBHOOK_AUTH_FLAG: bool = True

    # Translation
    TRANSLATION_PROVIDER: str = "google"  # or "aws"

    # Google Cloud
    GOOGLE_PROJECT_ID: Optional[str] = None
    GOOGLE_APPLICATION_CREDENTIALS: Optional[str] = None

    # AWS
    AWS_REGION: Optional[str] = None
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None

    # Public APIs
    WHO_API_BASE: str = "https://www.who.int/api/news/diseaseoutbreaknews"
    COWIN_API_BASE: str = "https://cdn-api.co-vin.in/api/v2"

    # App
    CALLBACK_BASE_URL: Optional[str] = None
    DB_PATH: str = "healthbot.db"
    DEBUG: bool = True

    # Security
    ALLOWED_INBOUND_IPS: Optional[str] = ""
    RATE_LIMIT_PER_MINUTE: int = 60

    class Config:
        env_file = ".env"


# Create a single settings instance you can import everywhere
settings = Settings()
