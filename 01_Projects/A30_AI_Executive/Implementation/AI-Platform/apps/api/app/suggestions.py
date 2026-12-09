"""Deterministic next-step suggestions after a successful quick answer (batch 16, items 382-386).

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
}

# Failure-shaped first lines a quick-answer tool can return without raising. A suggestion
# never follows one of these.
_FAILURE_RE = re.compile(
    r"^(?:i couldn't|i have no|no wikipedia|i searched but|couldn't|unknown|use 3-letter|amount must|days must|"
    "ما قدرت|ما عندي|ما لقيت|استعمل رمز|المبلغ لازم|عدد الأيام)",
    re.IGNORECASE,
)


def suggestion_for(tool: str, ar: bool) -> str:
    """The follow-up offer for a tool, or ''. Pure lookup."""
    pair = SUGGEST_AFTER.get(tool)
    if not pair:
        return ""
    return pair[1] if ar else pair[0]


def for_answer(tool: str, out: str, ar: bool) -> str:
    """The offer to append after a successful answer; '' after failures or unmapped tools."""
    if not out or _FAILURE_RE.search(out.strip()):
        return ""
    return suggestion_for(tool, ar)
