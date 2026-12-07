"""Model-free routing of common live questions: weather, exchange rates, crypto, prayer times, holidays, 'who/what is X'.
No model call, so no free-tier quota and one predictable answer. Anything that does not match clearly returns None and goes to the brain."""
from __future__ import annotations

import re
from typing import Callable

from app import live_tools

_D = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
_AR_NORM = str.maketrans("أإآىة", "اايي" + "ه")


def _norm(t: str) -> str:
    return re.sub(r"\s+", " ", (t or "").translate(_D).translate(_AR_NORM)).strip(" ?؟!.،,").lower()


_PLACE = r"([^\d?؟!.،,]{2,40})"
_WEATHER = [
    re.compile(r"^(?:what(?:'s| is) the )?weather(?: like)?(?: today| now| right now)?(?: in| at| for)? " + _PLACE + r"$"),
    re.compile(r"^(?:how(?:'s| is) the )?weather in " + _PLACE + r"(?: today| now)?$"),
    re.compile(r"^(?:كيف |شو |ايش |كيف حال )?(?:الطقس|الجو)(?: اليوم| هلق| الان| الآن)?(?: ب| في| بال| عن| عند)? ?" + _PLACE + r"$"),
    re.compile(r"^(?:طقس|جو) " + _PLACE + r"$"),
]
_FORECAST = [re.compile(r"^(?:weather )?forecast(?: for| in)? " + _PLACE + r"$"), re.compile(r"^(?:توقعات الطقس|طقس الاسبوع|حالة الطقس للاسبوع)(?: ب| في)? ?" + _PLACE + r"$")]
_FX = [
    re.compile(r"^(?:convert )?([\d,.]+) ?([a-z]{3}|[^\d\s]{2,12}(?: [^\d\s]{2,10})?) (?:to|in|into|الى|الي|ب|بال) ?([a-z]{3}|[^\d\s]{2,12}(?: [^\d\s]{2,10})?)$"),
    re.compile(r"^(?:كم )?(?:يساوي |سعر )?([\d,.]+) ?([^\d\s]{2,12}(?: [^\d\s]{2,10})?) (?:بال|ب|الى|الي) ?([^\d\s]{2,12}(?: [^\d\s]{2,10})?)$"),
]
_CRYPTO = [re.compile(r"^(?:price of |what(?:'s| is) the price of |how much is )?(bitcoin|btc|ethereum|eth|solana|dogecoin|xrp|bnb|litecoin)(?: price| now| today)?$"),
           re.compile(r"^(?:سعر|كم سعر|بكم) ?(?:ال)?(بيتكوين|بتكوين|ايثيريوم)$")]
_PRAYER = [re.compile(r"^(?:prayer|salah|namaz) times?(?: in| for)? ([a-z ]{2,30}),? ([a-z ]{2,30})$"),
           re.compile(r"^(?:مواقيت|اوقات|موعد) الصلاه(?: ب| في)? ?([^\d\s]{2,20})[ ،,]+([^\d\s]{2,20})$")]
_HOLIDAY = [re.compile(r"^(?:next |upcoming )?(?:public )?holidays?(?: in| for)? ([a-z ]{2,25})$"), re.compile(r"^(?:العطل|عطل|اجازات|العطلات)(?: الرسميه| القادمه)?(?: في| ب)? ?([^\d\s]{2,20})$")]
_WHO = [
    re.compile(r"^(?:who (?:is|was|were)|what (?:is|are|was)|tell me about) (?!the time|the date|today|my |your |it\b|this\b|that\b|going|the weather|the price|a good|the best|the capital|the biggest|the tallest)([a-z0-9' .-]{3,50})$"),
    re.compile(r"^(?:من هو|من هي|مين هو|مين هي|ما هو|ما هي|شو هو|شو هي|ما هي|عرفني على|حدثني عن)(?! (?:انا|انت|الوقت|التاريخ|اليوم|افضل|اكبر|اطول|اغني)) ([^\d?؟]{2,40})$"),
]


_TAIL = re.compile(r"\s+(?:today|now|right now|اليوم|هلق|الان|الآن)$")


def _place(v: str) -> str:
    return _TAIL.sub("", v.strip()).strip()


def _city(v: str) -> str:
    v = v.strip(" ،,")
    return v[1:] if len(v) > 4 and v[0] == "ب" and re.search(r"[\u0600-\u06FF]", v) else v


def _first(pats: list[re.Pattern[str]], t: str) -> re.Match[str] | None:
    for p in pats:
        m = p.match(t)
        if m:
            return m
    return None


def route(text: str) -> tuple[str, dict] | None:
    """The live tool and arguments a message clearly asks for, or None."""
    t = _norm(text)
    if not t or len(t) > 90:
        return None
    if m := _first(_FORECAST, t):
        return "weather.forecast", {"place": _place(m.group(1)), "days": 3}
    if m := _first(_WEATHER, t):
        return "weather.now", {"place": _place(m.group(1))}
    if m := _first(_CRYPTO, t):
        return "crypto.price", {"coin": m.group(1).strip()}
    if m := _first(_PRAYER, t):
        return "prayer.times", {"city": _city(m.group(1)), "country": m.group(2).strip(" ،,")}
    if m := _first(_FX, t):
        return "fx.rate", {"amount": m.group(1), "from": m.group(2), "to": m.group(3)}
    if m := _first(_HOLIDAY, t):
        return "holiday.next", {"country": m.group(1).strip()}
    if m := _first(_WHO, t):
        return "wiki.summary", {"title": m.group(1).strip().title() if m.group(1).isascii() else m.group(1).strip()}
    return None


_TOOLS: dict[str, Callable[[dict], str]] = {
    "weather.now": live_tools.weather_now, "weather.forecast": live_tools.weather_forecast, "crypto.price": live_tools.crypto_price,
    "prayer.times": live_tools.prayer_times, "fx.rate": live_tools.fx_rate, "holiday.next": live_tools.holiday_next, "wiki.summary": live_tools.wiki_summary,
}


def answer(text: str) -> str | None:
    """The finished answer, or None when the message is not a clear live question or the source has nothing (the brain then takes over)."""
    r = route(text)
    if not r:
        return None
    try:
        return _TOOLS[r[0]](r[1])
    except ValueError:
        return None
