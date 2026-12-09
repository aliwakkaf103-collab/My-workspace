"""Deterministic next-step suggestions after a successful quick answer (batch 16, items 382-386;
round two in batch 20, items: failure honesty, coverage, observability).

After a tool answers, one short follow-up offer can point the owner at a real next step.
Every mapping names a capability that actually exists; a suggestion is an offer, never a
push, never a claim something was done. At most one per answer, and never after an error.
"""
from __future__ import annotations

import re

# tool -> (English offer, Syrian-Arabic offer). Every target is a real tool or op.
SUGGEST_AFTER: dict[str, tuple[str, str]] = {
    "task.create": ("Want a due date or a priority on it?", "بدك تحددلها موعد أو أولوية؟"),
    "eid.countdown": ("Want a reminder before it?", "بدك تذكير قبل ما يجي؟"),
    "weather.now": ("Want tomorrow's forecast too?", "بدك توقع بكرة كمان؟"),
    "fx.rate": ("Want another amount or currency?", "بدك تحول مبلغ تاني أو عملة تانية؟"),
    "number.words_ar": ("Want the digits in the other shape too?", "بدك الأرقام بالشكل التاني كمان؟"),
    # batch 20 coverage: every target below is verified a real tool or op.
    "weather.forecast": ("Want the whole 7-day outlook?", "بدك توقع الـ ٧ أيام كامل؟"),
    "prayer.times": ("Want the qibla direction too?", "بدك اتجاه القبلة كمان؟"),
    "sun.times": ("Want today's weather too?", "بدك طقس اليوم كمان؟"),
    "holiday.next": ("Want the full year's list?", "بدك قائمة عطل السنة كلها؟"),
    "hijri.today": ("Want the countdown to Eid?", "بدك العد التنازلي للعيد؟"),
    "time.until": ("Want a reminder when it arrives?", "بدك تذكير لما يوصل؟"),
    "pomodoro.plan": ("Want a reminder when each block ends?", "بدك تذكير بنهاية كل فترة؟"),
    "water.intake": ("Want a daily reminder?", "بدك تذكير يومي؟"),
    "ideal.weight": ("Want your protein goal too?", "بدك هدف البروتين كمان؟"),
    "onerm.calc": ("Want your heart-rate zones too?", "بدك مناطق نبض القلب كمان؟"),
    "time.world": ("Want the time in another city?", "بدك الوقت بمدينة تانية؟"),
    "unit.convert": ("Want another unit or value?", "بدك تحول وحدة أو قيمة تانية؟"),
    "crypto.price": ("Want it in another currency?", "بدك ياه بعملة تانية؟"),
    "news.headlines": ("Want me to search for more on one of them?", "بدك ابحثلك عن تفاصيل زيادة عن واحدة منهن؟"),
    "wiki.summary": ("Want the latest news on it too?", "بدك آخر الأخبار عنه كمان؟"),
    "epoch.convert": ("Want the other direction too?", "بدك التحويل بالاتجاه التاني؟"),
    "digit.convert": ("Want it in Arabic words too?", "بدك ياه تفقيط بالعربي كمان؟"),
    "tip.calc": ("Want it split per person?", "بدك تقسمها عالأشخاص؟"),
}

# Capability each offer points at (drift-pinned against the real registries).
SUGGEST_TARGET: dict[str, str] = {
    "task.create": "task.update",
    "eid.countdown": "task.create",
    "weather.now": "weather.forecast",
    "fx.rate": "fx.rate",
    "number.words_ar": "digit.convert",
    "weather.forecast": "weather.forecast",
    "prayer.times": "qibla.direction",
    "sun.times": "weather.now",
    "holiday.next": "holiday.list",
    "hijri.today": "eid.countdown",
    "time.until": "task.create",
    "pomodoro.plan": "task.create",
    "water.intake": "task.create",
    "ideal.weight": "protein.goal",
    "onerm.calc": "heart.zones",
    "time.world": "time.world",
    "unit.convert": "unit.convert",
    "crypto.price": "crypto.price",
    "news.headlines": "web.search",
    "wiki.summary": "news.headlines",
    "epoch.convert": "epoch.convert",
    "digit.convert": "number.words_ar",
    "tip.calc": "tip.calc",
}

OFFER_MAX = 120

# Failure-shaped first lines a quick-answer tool can return without raising. A suggestion
# never follows one of these.
_FAILURE_RE = re.compile(
    r"^(?:i couldn't|i have no|no wikipedia|i searched but|couldn't|unknown|use 3-letter|amount must|days must|"
    r"i'm searching too fast|use a 2-letter|year must|no more public holidays|that number is not valid|"
    "ما قدرت|ما عندي|ما لقيت|استعمل رمز|المبلغ لازم|عدد الأيام|"
    "عم أبحث|الرقم غير|ما في عطل|السنة لازم)",
    re.IGNORECASE,
)

# Answer content that already satisfies the offer, per tool (item: no redundant offers).
_SUPPRESS_IF: dict[str, tuple[str, ...]] = {
    "tip.calc": ("per person",),
}


def suggestion_for(tool: str, ar: bool) -> str:
    """The follow-up offer for a tool, or ''. Pure lookup."""
    pair = SUGGEST_AFTER.get(tool)
    if not pair:
        return ""
    return pair[1] if ar else pair[0]


def last_offer_of(text: str) -> str:
    """The offer a bot message ended with, or '' - used to suppress an immediate repeat."""
    tail = (text or "").strip()
    if not tail:
        return ""
    for pair in SUGGEST_AFTER.values():
        for offer in pair:
            if tail.endswith(offer):
                return offer
    return ""


def for_answer(tool: str, out: str, ar: bool, last_offer: str = "") -> str:
    """The offer to append after a successful answer; '' after failures, unmapped tools,
    an answer that already satisfies the offer, or the same offer twice in a row."""
    if not out or _FAILURE_RE.search(out.strip()):
        return ""
    offer = suggestion_for(tool, ar)
    if not offer:
        return ""
    suppressed = _SUPPRESS_IF.get(tool, ())
    if any(marker in out for marker in suppressed):
        return ""
    if last_offer and offer == last_offer:
        return ""
    if len(out) + 1 + len(offer) > 700:  # REPLY_MAX: the offer is dropped whole, never severed
        return ""
    return offer
