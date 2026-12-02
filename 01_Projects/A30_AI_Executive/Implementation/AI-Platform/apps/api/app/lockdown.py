"""Temporary access lockdown: only allowlisted accounts may register, log in,
or use authenticated endpoints while multi-user isolation and admin scoping
are verified.

Default is ON in production/staging (no dashboard change needed) and OFF in
development/tests. Override either way with A30_LOCKDOWN=true|false.
The allowlist defaults to the owner account and can be extended with
A30_LOCKDOWN_ALLOWED_EMAILS=a@x.com,b@y.com.
"""
from __future__ import annotations

import os

_DEFAULT_ALLOWED = "aliwakkaf103@gmail.com"


def lockdown_enabled() -> bool:
    raw = os.getenv("A30_LOCKDOWN")
    if raw is None:
        return os.getenv("APP_ENV", "development").lower() in {"production", "staging"}
    return raw.strip().lower() in {"1", "true", "yes"}


def allowed_emails() -> set[str]:
    raw = os.getenv("A30_LOCKDOWN_ALLOWED_EMAILS", _DEFAULT_ALLOWED)
    return {e.strip().lower() for e in raw.split(",") if e.strip()}


def email_allowed(email: str) -> bool:
    if not lockdown_enabled():
        return True
    return email.strip().lower() in allowed_emails()
