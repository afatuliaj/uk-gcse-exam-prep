"""Optional student login and a separate owner credential for the review inbox."""
import hashlib
import hmac
import secrets
import time
from collections import defaultdict

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field

import config

router = APIRouter()
COOKIE = "school_session"
MAX_AGE = 30 * 24 * 60 * 60
_attempts = defaultdict(list)


def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.scrypt(password.encode(), salt=salt.encode(), n=16384, r=8, p=1).hex()
    return f"{salt}:{digest}"


def password_matches(password):
    try:
        salt, _ = config.PASSWORD_HASH.split(":", 1)
        return hmac.compare_digest(hash_password(password, salt), config.PASSWORD_HASH)
    except (ValueError, TypeError):
        return False


def issue_session():
    payload = f"{int(time.time()) + MAX_AGE}.{secrets.token_hex(16)}"
    signature = hmac.new(config.SESSION_SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return f"{payload}.{signature}"


def authenticated(request):
    if not config.AUTH_REQUIRED:
        return True
    value = request.cookies.get(COOKIE, "")
    try:
        expiry, nonce, signature = value.split(".")
        expected = hmac.new(config.SESSION_SECRET.encode(), f"{expiry}.{nonce}".encode(), hashlib.sha256).hexdigest()
        return bool(config.SESSION_SECRET) and int(expiry) > time.time() and hmac.compare_digest(signature, expected)
    except (ValueError, TypeError):
        return False


def require_owner(request: Request):
    supplied = request.headers.get("authorization", "")
    if not config.ADMIN_TOKEN or not hmac.compare_digest(supplied, f"Bearer {config.ADMIN_TOKEN}"):
        raise HTTPException(status_code=401, detail="Owner authentication required")


class Login(BaseModel):
    password: str = Field(min_length=1, max_length=256)


@router.get("/auth/session")
async def session(request: Request):
    return {"required": config.AUTH_REQUIRED, "authenticated": authenticated(request)}


@router.post("/auth/login")
async def login(body: Login, request: Request, response: Response):
    if not config.AUTH_REQUIRED:
        return {"authenticated": True}
    address = request.client.host if request.client else "unknown"
    now = time.time()
    _attempts[address] = [value for value in _attempts[address] if value > now - 600]
    if len(_attempts[address]) >= 10:
        raise HTTPException(status_code=429, detail="Too many sign-in attempts. Try again in ten minutes.")
    if not password_matches(body.password):
        _attempts[address].append(now)
        raise HTTPException(status_code=401, detail="That password was not recognised.")
    _attempts.pop(address, None)
    response.set_cookie(COOKIE, issue_session(), max_age=MAX_AGE, httponly=True,
                        secure=config.COOKIE_SECURE, samesite="strict", path="/")
    return {"authenticated": True}


@router.post("/auth/logout")
async def logout(response: Response):
    response.delete_cookie(COOKIE, path="/")
    return {"authenticated": False}
