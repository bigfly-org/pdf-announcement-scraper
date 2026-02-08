"""Application configuration loaded from environment variables."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from backend directory
_env_path = Path(__file__).resolve().parent.parent / ".env"
if _env_path.exists():
    load_dotenv(_env_path)

# API Server
API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
API_PORT: int = int(os.getenv("API_PORT", "8000"))

# Data Source
CNINFO_BASE_URL: str = os.getenv(
    "CNINFO_BASE_URL",
    "https://webapi.cninfo.com.cn",
)

# Request Rate Limiting
REQUEST_MIN_DELAY: float = float(os.getenv("REQUEST_MIN_DELAY", "1.0"))
REQUEST_MAX_DELAY: float = float(os.getenv("REQUEST_MAX_DELAY", "2.0"))

# Cache
CACHE_DIR: str = os.getenv("CACHE_DIR", "data/cache")
CACHE_TTL_DAYS: int = int(os.getenv("CACHE_TTL_DAYS", "7"))

# Logging
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
LOG_DIR: str = os.getenv("LOG_DIR", "logs")

# Application
APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
DEBUG: bool = os.getenv("DEBUG", "true").lower() in ("true", "1", "yes")
