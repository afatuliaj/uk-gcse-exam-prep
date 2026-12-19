"""MongoDB access.

Uses real ``motor`` when ``MONGO_URL`` points at a database, or an in-memory
``mongomock`` client when it is ``"mock"`` — so the backend runs locally with no
external database while building.
"""
from typing import Optional

import config

_client = None
_db = None


def connect(mongo_url: Optional[str] = None, db_name: Optional[str] = None):
    """Initialise the client + db. Call once at startup (or per test)."""
    global _client, _db
    url = mongo_url or config.MONGO_URL
    name = db_name or config.DB_NAME
    if url == "mock":
        from mongomock_motor import AsyncMongoMockClient

        _client = AsyncMongoMockClient()
    else:
        from motor.motor_asyncio import AsyncIOMotorClient

        _client = AsyncIOMotorClient(url)
    _db = _client[name]
    return _db


def get_db():
    """Return the active db, connecting lazily if needed."""
    if _db is None:
        return connect()
    return _db


async def close():
    global _client, _db
    if _client is not None:
        try:
            _client.close()
        except Exception:
            pass
    _client = None
    _db = None
