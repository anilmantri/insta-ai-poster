from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Google Gemini (free tier: https://aistudio.google.com/app/apikey)
    GEMINI_API_KEY: str = ""

    # Instagram / Meta Graph API
    INSTAGRAM_ACCESS_TOKEN: str = ""
    INSTAGRAM_BUSINESS_ACCOUNT_ID: str = ""

    # Image generation (optional - uses placeholder if not set)
    STABILITY_API_KEY: Optional[str] = None

    # Scheduler
    SCHEDULER_ENABLED: bool = False
    SCHEDULER_CRON: str = "0 9 * * *"       # daily at 9 AM
    SCHEDULER_TOPIC: Optional[str] = None    # auto-post topic
    SCHEDULER_TIMEZONE: str = "Asia/Kolkata"

    # App
    APP_ENV: str = "development"
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
