"""Sign in with Google: state tokens, code exchange, and identity verification.

Only basic identity scopes (openid, email, profile) are requested, so the
consent screen shows no unverified-app warning and no user cap applies. All
traffic is plain HTTPS, which works on Render's free tier. The module is
dependency-free (stdlib urllib) and every network call is injectable for tests.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import time
import urllib.parse
import urllib.request
from typing import Any, Callable
from uuid import uuid4

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_TOKENINFO_URL = "https://oauth2.googleapis.com/tokeninfo"
STATE_TTL_SECONDS = 600
SCOPES = "openid email profile"


def google_signin_config() -> dict[str, str] | None:
    client_id = os.getenv("GOOGLE_SIGNIN_CLIENT_ID", "").strip()
    client_secret = os.getenv("GOOGLE_SIGNIN_CLIENT_SECRET", "").strip()
    redirect_uri = os.getenv("GOOGLE_SIGNIN_REDIRECT_URI", "").strip()
    if not client_id or not client_secret or not redirect_uri:
        return None
    return {"client_id": client_id, "client_secret": client_secret, "redirect_uri": redirect_uri}


def _sign(payload: str, secret: str) -> str:
    return hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()


def issue_state(secret: str) -> str:
    nonce = uuid4().hex
    exp = str(int(time.time()) + STATE_TTL_SECONDS)
    payload = f"{nonce}.{exp}"
    return f"{payload}.{_sign(payload, secret)}"


def verify_state(state: str, secret: str) -> bool:
    try:
        nonce, exp, sig = state.split(".")
    except ValueError:
        return False
    payload = f"{nonce}.{exp}"
    if not hmac.compare_digest(_sign(payload, secret), sig):
        return False
    return int(exp) >= int(time.time())


def build_authorization_url(*, client_id: str, redirect_uri: str, state: str) -> str:
    query = urllib.parse.urlencode(
        {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": SCOPES,
            "state": state,
            "access_type": "online",
            "prompt": "select_account",
        }
    )
    return f"{GOOGLE_AUTH_URL}?{query}"


def _http_post_form(url: str, fields: dict[str, str], timeout: float = 10.0) -> dict[str, Any]:
    body = urllib.parse.urlencode(fields).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - fixed Google hosts only
        return json.loads(resp.read().decode())


def _http_get_json(url: str, timeout: float = 10.0) -> dict[str, Any]:
    with urllib.request.urlopen(url, timeout=timeout) as resp:  # noqa: S310 - fixed Google hosts only
        return json.loads(resp.read().decode())


def exchange_code(
    *,
    code: str,
    config: dict[str, str],
    http_post: Callable[..., dict[str, Any]] | None = None,
) -> dict[str, Any]:
    http_post = http_post or _http_post_form
    return http_post(
        GOOGLE_TOKEN_URL,
        {
            "code": code,
            "client_id": config["client_id"],
            "client_secret": config["client_secret"],
            "redirect_uri": config["redirect_uri"],
            "grant_type": "authorization_code",
        },
    )


def verify_id_token(
    *,
    id_token: str,
    client_id: str,
    http_get: Callable[..., dict[str, Any]] | None = None,
) -> dict[str, str] | None:
    """Return {sub, email, name} when the token is genuine, ours, fresh and email-verified."""
    http_get = http_get or _http_get_json
    info = http_get(f"{GOOGLE_TOKENINFO_URL}?{urllib.parse.urlencode({'id_token': id_token})}")
    if info.get("aud") != client_id:
        return None
    if str(info.get("email_verified")) not in {"true", "True", True}:
        return None
    try:
        if int(info.get("exp", "0")) < int(time.time()):
            return None
    except (TypeError, ValueError):
        return None
    email = str(info.get("email") or "").strip().lower()
    sub = str(info.get("sub") or "").strip()
    if not email or not sub:
        return None
    return {"sub": sub, "email": email, "name": str(info.get("name") or "")}
