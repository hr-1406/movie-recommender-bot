import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration loaded from environment variables."""

    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    TMDB_API_KEY: str = os.getenv("TMDB_API_KEY", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

    # TMDB base URLs
    TMDB_BASE_URL: str = "https://api.themoviedb.org/3"
    TMDB_IMAGE_BASE: str = "https://image.tmdb.org/t/p/w500"

    # Daily Surprise schedule (24-hr, local time)
    DAILY_SURPRISE_HOUR: int = 9
    DAILY_SURPRISE_MINUTE: int = 0

    BOT_NAME: str = "Toothless"