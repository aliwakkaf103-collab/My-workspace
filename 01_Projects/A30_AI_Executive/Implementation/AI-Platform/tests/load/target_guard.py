"""Refuse to load-test production (M12 rule: staging or local only)."""
from __future__ import annotations

from urllib.parse import urlparse

# Hosts of the live free-tier services. Extend when a new production host appears.
PRODUCTION_HOSTS = frozenset({
    "ai-platform-0f4e.onrender.com",
    "a30-ai-platform-api.onrender.com",
    "my-workspace-production-9596ca2f.up.railway.app",
    "a30-ai-executive.pages.dev",
})


def assert_safe_target(url: str) -> str:
    """Return the host if load may target it, else raise ValueError."""
    host = (urlparse(url).hostname or "").lower()
    if not host:
        raise ValueError(f"Not a usable URL: {url!r}")
    if host in PRODUCTION_HOSTS:
        raise ValueError(f"Refusing to load-test production host {host}. Use local or staging.")
    return host
