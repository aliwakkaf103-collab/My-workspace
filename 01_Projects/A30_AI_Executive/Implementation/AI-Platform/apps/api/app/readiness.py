"""S29: extra readiness facts. Booleans and ages only, never a key or a URL."""

from __future__ import annotations

import os
import time

WORKER_HEARTBEAT_KEY = "ai:worker:heartbeat"


def llm_key_present() -> bool:
    return any(os.getenv(k, "").strip() for k in ("OPENAI_API_KEY", "GEMINI_API_KEY"))


def worker_heartbeat_age_seconds(client=None) -> int | None:
    """Seconds since the worker last wrote its heartbeat to Redis; None if none or Redis is unreachable."""
    try:
        if client is None:
            import redis  # optional dependency

            url = os.getenv("REDIS_URL", "").strip()
            if not url:
                return None
            client = redis.Redis.from_url(url, decode_responses=True, socket_timeout=1.0, socket_connect_timeout=1.0)
        raw = client.get(WORKER_HEARTBEAT_KEY)
        if not raw:
            return None
        return max(0, int(time.time() - float(raw)))
    except Exception:
        return None
