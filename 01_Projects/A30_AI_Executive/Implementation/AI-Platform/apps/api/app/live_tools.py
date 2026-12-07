"""Live-data answer tools on free keyless sources: Wikipedia (web.search), Open-Meteo (weather.now),
open.er-api.com (fx.rate), CoinGecko (crypto.price). Fixed hosts only: owner text goes into query parameters, never into a URL host.
Every answer names its source and when the data was fetched or last updated. Any failure is one honest sentence, no raw errors."""
from __future__ import annotations

import re
import time
from datetime import datetime, timezone
from typing import Any, Callable

import httpx

_TIMEOUT = 6.0
_MAX_BYTES = 200_000
_CACHE: dict[str, tuple[float, Any]] = {}
_TTL = 300.0
_UNAVAILABLE = "I couldn't reach the live source right now, try again in a minute."

_WMO = {0: "clear sky", 1: "mostly clear", 2: "partly cloudy", 3: "overcast", 45: "fog", 48: "fog", 51: "light drizzle", 53: "drizzle", 55: "heavy drizzle",
        61: "light rain", 63: "rain", 65: "heavy rain", 71: "light snow", 73: "snow", 75: "heavy snow", 80: "rain showers", 81: "rain showers",
        82: "heavy showers", 95: "thunderstorm", 96: "thunderstorm with hail", 99: "thunderstorm with hail"}


def _get(url: str, params: dict[str, Any]) -> Any:
    key = url + "?" + "&".join(f"{k}={params[k]}" for k in sorted(params))
    hit = _CACHE.get(key)
    if hit and time.time() - hit[0] < _TTL:
        return hit[1]
    try:
        r = httpx.get(url, params=params, timeout=_TIMEOUT, headers={"User-Agent": "A30-assistant/1.0"}, follow_redirects=False)
        r.raise_for_status()
        if len(r.content) > _MAX_BYTES:
            raise ValueError(_UNAVAILABLE)
        data = r.json()
    except ValueError:
        raise
    except Exception as exc:  # noqa: BLE001
        raise ValueError(_UNAVAILABLE) from exc
    if len(_CACHE) > 100:
        _CACHE.clear()
    _CACHE[key] = (time.time(), data)
    return data


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def _need(args: dict[str, Any], k: str, limit: int = 120) -> str:
    v = re.sub(r"\s+", " ", str(args.get(k) or "")).strip()
    if not v:
        raise ValueError(f"{k} is required")
    return v[:limit]


def web_search(args: dict[str, Any]) -> str:
    q = _need(args, "query", 200)
    lang = "ar" if re.search(r"[\u0600-\u06FF]", q) else "en"
    base = f"https://{lang}.wikipedia.org/w/api.php"
    data = _get(base, {"action": "query", "list": "search", "srsearch": q, "srlimit": 3, "format": "json", "srprop": "snippet"})
    hits = (data.get("query") or {}).get("search") or []
    if not hits:
        return f"No Wikipedia result for '{q[:60]}'. I only search Wikipedia, not the whole web. (checked {_utc_now()})"
    title = str(hits[0].get("title") or "")
    ex = _get(base, {"action": "query", "prop": "extracts", "exintro": 1, "explaintext": 1, "exsentences": 2, "titles": title, "format": "json"})
    pages = (ex.get("query") or {}).get("pages") or {}
    text = next((str(p.get("extract") or "") for p in pages.values()), "").strip()
    text = re.sub(r"\s+", " ", text)[:400]
    others = ", ".join(str(h.get("title")) for h in hits[1:])
    out = f"{title}: {text}" if text else title
    return f"{out} (source: Wikipedia {lang}, checked {_utc_now()}; not a live news search)" + (f" Also: {others}." if others else "")


def weather_now(args: dict[str, Any]) -> str:
    place = _need(args, "place", 80)
    g = _get("https://geocoding-api.open-meteo.com/v1/search", {"name": place, "count": 1})
    res = (g.get("results") or [])
    if not res:
        raise ValueError(f"I couldn't find a place called '{place[:40]}'")
    p = res[0]
    w = _get("https://api.open-meteo.com/v1/forecast", {"latitude": p["latitude"], "longitude": p["longitude"],
             "current": "temperature_2m,weather_code,wind_speed_10m,relative_humidity_2m", "timezone": "auto"})
    c = w.get("current") or {}
    if "temperature_2m" not in c:
        raise ValueError(_UNAVAILABLE)
    desc = _WMO.get(int(c.get("weather_code") or 0), "mixed conditions")
    return (f"{p.get('name')}, {p.get('country', '')}: {c['temperature_2m']}°C, {desc}, wind {c.get('wind_speed_10m')} km/h, "
            f"humidity {c.get('relative_humidity_2m')}% (Open-Meteo, observed {str(c.get('time', ''))[:16].replace('T', ' ')} local time)")


def fx_rate(args: dict[str, Any]) -> str:
    a = _need(args, "from", 3).upper()
    b = _need(args, "to", 3).upper()
    if not (re.fullmatch(r"[A-Z]{3}", a) and re.fullmatch(r"[A-Z]{3}", b)):
        raise ValueError("use 3-letter currency codes like USD and EUR")
    try:
        amount = float(args.get("amount") or 1)
    except (TypeError, ValueError) as exc:
        raise ValueError("amount must be a number") from exc
    d = _get(f"https://open.er-api.com/v6/latest/{a}", {})
    rate = (d.get("rates") or {}).get(b)
    if d.get("result") != "success" or rate is None:
        raise ValueError(f"I have no rate for {a} to {b}")
    upd = str(d.get("time_last_update_utc") or "")[:25]
    return f"{amount:g} {a} = {amount * float(rate):,.4g} {b} (rate {float(rate):.6g}, reference rate updated {upd}; not a bank or market-street quote)"


def crypto_price(args: dict[str, Any]) -> str:
    coin = _need(args, "coin", 40).lower().replace(" ", "-")
    cur = str(args.get("currency") or "usd").lower()[:5]
    if not re.fullmatch(r"[a-z0-9-]+", coin) or not re.fullmatch(r"[a-z]{3,5}", cur):
        raise ValueError("use a coin id like bitcoin and a currency like usd")
    d = _get("https://api.coingecko.com/api/v3/simple/price", {"ids": coin, "vs_currencies": cur, "include_24hr_change": "true"})
    row = d.get(coin)
    if not row or cur not in row:
        raise ValueError(f"I couldn't find a price for '{coin}' in {cur.upper()}")
    ch = row.get(f"{cur}_24h_change")
    return f"{coin}: {row[cur]:,} {cur.upper()}" + (f", {ch:+.1f}% in 24h" if isinstance(ch, (int, float)) else "") + f" (CoinGecko, fetched {_utc_now()}, can lag a minute)"


TOOLS: dict[str, tuple[str, Callable[[dict[str, Any]], str]]] = {
    "web.search": ('{"query": str}  (live Wikipedia lookup with source and time; not full web search)', web_search),
    "weather.now": ('{"place": city name}  (current weather, Open-Meteo)', weather_now),
    "fx.rate": ('{"from": "USD", "to": "EUR", "amount": optional n}  (current reference exchange rate)', fx_rate),
    "crypto.price": ('{"coin": "bitcoin", "currency": "usd"}  (current price, CoinGecko)', crypto_price),
}
