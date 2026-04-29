import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = str(BASE_DIR / "data.db")

# NewsAPI key (get from https://newsapi.org/register)
NEWS_API_KEY = os.environ.get("NEWS_API_KEY", "")

# API endpoints
NEWSAPI_URL = "https://newsapi.org/v2"

# Refresh intervals
CACHE_TTL_HOURS = 1
