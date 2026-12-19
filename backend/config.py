"""Environment + app configuration."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent
load_dotenv(ROOT_DIR / ".env")

# MONGO_URL="mock" (or unset) uses an in-memory mongomock DB for local dev/tests,
# so the whole backend runs without a real database. Set it to a Railway connection
# string for real persistence.
MONGO_URL = os.environ.get("MONGO_URL", "mock")
DB_NAME = os.environ.get("DB_NAME", "school_app")

# CORS: explicit origins (comma-separated) for deployed frontends; localhost is always
# allowed in dev via a regex. We never pair "*" with credentials (the original bug).
CORS_ORIGINS = [o.strip() for o in os.environ.get("CORS_ORIGINS", "").split(",") if o.strip()]
CORS_LOCALHOST_REGEX = r"https?://localhost:\d+"

# Local file queue for manual review of extended answers. No model API is called.
MARKING_DIR = ROOT_DIR / "data" / "marking"
AUTH_REQUIRED = os.environ.get("SCHOOL_APP_AUTH_REQUIRED", "false").lower() == "true"
PASSWORD_HASH = os.environ.get("SCHOOL_APP_PASSWORD_HASH", "")
SESSION_SECRET = os.environ.get("SCHOOL_APP_SESSION_SECRET", "")
ADMIN_TOKEN = os.environ.get("SCHOOL_APP_ADMIN_TOKEN", "")
COOKIE_SECURE = os.environ.get("SCHOOL_APP_COOKIE_SECURE", "true").lower() == "true"
STATIC_DIR = Path(os.environ.get("SCHOOL_APP_STATIC_DIR", str(ROOT_DIR / "static")))
