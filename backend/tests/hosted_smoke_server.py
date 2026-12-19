"""Isolated browser-test server. Uses test credentials and in-memory data only."""
from pathlib import Path

import auth
import config
import db
import uvicorn

config.AUTH_REQUIRED = True
config.PASSWORD_HASH = auth.hash_password("browser-test-password")
config.SESSION_SECRET = "browser-test-session-secret-" * 2
config.ADMIN_TOKEN = "browser-test-owner-token-" * 2
config.COOKIE_SECURE = False
config.STATIC_DIR = Path(__file__).resolve().parents[2] / "frontend" / "dist"
config.MONGO_URL = "mongodb://test-only"
connect = db.connect
db.connect = lambda *args, **kwargs: connect("mock", "isolated_browser_test")

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8002)
