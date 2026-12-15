"""Bounded read path for new public provider adapters (not legacy live tools)."""
from __future__ import annotations

import json
import re
import threading
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit

import httpx

_PATHS = {
    'wikimedia.org': r'/api/rest_v1/metrics/pageviews/aggregate/ar[.]wikipedia[.]org/all-access/user/monthly/[0-9]{6}0100/[0-9]{8}00',
}
_AGENT = 'A30-public-catalog/1.0 (https://github.com/aliwakkaf103-collab/My-workspace)'
_LOCK = threading.Lock()
_NEXT: dict[str, float] = {}
_BUSY: set[str] = set()
_MAX_BYTES=256_000


_STATUS_BACKOFF = frozenset({401, 403, 429, 503})


def _cooldown(value: str) -> int:
    """Respect bounded Retry-After seconds or HTTP dates; default to one hour."""
    value = value.strip()
    if value.isascii() and value.isdigit() and len(value) <= 7:
        return max(60, int(value))
    if 20 <= len(value) <= 64:
        try:
            retry = parsedate_to_datetime(value)
            if retry.tzinfo is not None:
                seconds = (retry - datetime.now(timezone.utc)).total_seconds()
                return max(60, int(seconds) + 1)
        except (ValueError, OverflowError, TypeError):
            pass
    return 3600


def get(url: str, params: dict):
    parsed = urlsplit(url)
    host = parsed.hostname
    if parsed.scheme != 'https' or host not in _PATHS or parsed.netloc != host or parsed.query or parsed.fragment or params or not re.fullmatch(_PATHS[host], parsed.path):
        raise ValueError('Provider path not permitted.')
    with _LOCK:
        now = time.monotonic()
        if host in _BUSY or now < _NEXT.get(host, 0):
            raise ValueError('Provider is busy.')
        _BUSY.add(host)
        _NEXT[host] = now + 60
    try:
        with httpx.stream('GET', url, params=params, headers={'User-Agent': _AGENT, 'Accept': 'application/json'}, timeout=6, follow_redirects=False) as response:
            if response.status_code in _STATUS_BACKOFF:
                seconds = _cooldown(response.headers.get('Retry-After', ''))
                with _LOCK:
                    _NEXT[host] = time.monotonic() + seconds
                raise ValueError('Provider temporarily unavailable.')
            response.raise_for_status()
            raw=bytearray()
            for chunk in response.iter_bytes():
                raw.extend(chunk)
                if len(raw)>_MAX_BYTES or time.monotonic()-now>9:
                    raise ValueError('Provider response was too large or slow.')
            return json.loads(raw)
    except (httpx.HTTPError, ValueError) as exc:
        raise ValueError('Provider response unavailable.') from exc
    finally:
        with _LOCK:
            _BUSY.remove(host)
