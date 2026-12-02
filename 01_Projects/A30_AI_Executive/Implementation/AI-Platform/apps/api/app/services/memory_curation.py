"""Automatic memory curation: promote valuable facts, skip duplicates and noise.

Ali's directive (Dec 2, 2026): replace the manual approve/reject queue with
automatic intelligent filtering. Facts that are clearly valuable and
conflict-free go active immediately; genuine conflicts, sensitive items and
low-confidence extractions stay in the review queue; exact/semantic duplicates
and noise are rejected automatically. Every automatic decision is recorded in
the item's provenance and the audit log, and Ali can override any of it through
the existing approve/reject/delete endpoints.
"""

from __future__ import annotations

import os
import re
from typing import Any

from providers.embeddings import cosine_similarity

_DECISION_PROMOTE = "promote"
_DECISION_REVIEW = "review"
_DECISION_REJECT = "reject"

_DUP_THRESHOLD = 0.85  # same value the chat extraction path uses for near-duplicates
_MIN_CONTENT_CHARS = 12  # shorter than this carries no durable fact
_NOISE_RE = re.compile(
    r"^(hi|hello|hey|ok|okay|thanks|thank you|yes|no|yep|nope|good morning|good night|مرحبا|اهلا|أهلا|هلا|شكرا|شكراً|تمام|اوكي|اوك|نعم|لا|اه|آه|صباح الخير|مساء الخير|يسلمو|يعطيك العافية|ماشي)[.!؟?\s]*$",
    re.IGNORECASE,
)


def auto_curate_enabled() -> bool:
    return os.getenv("A30_MEMORY_AUTOCURATE", "true").strip().lower() in {"1", "true", "yes", "on"}


def min_confidence() -> float:
    try:
        value = float(os.getenv("A30_MEMORY_AUTOCURATE_MIN_CONFIDENCE", "0.65"))
    except ValueError:
        return 0.65
    return max(0.0, min(1.0, value))


# Per-category confidence floors: a stated preference is worth keeping at lower
# confidence than a one-off task. Override with A30_MEMORY_MIN_CONFIDENCE_<CATEGORY>.
_CATEGORY_FLOOR_DELTA = {"preference": -0.10, "profile": -0.05, "task": 0.10}


def min_confidence_for(category: str) -> float:
    key = "A30_MEMORY_MIN_CONFIDENCE_" + re.sub(r"\W", "_", (category or "").upper())
    raw = os.getenv(key)
    if raw is not None:
        try:
            return max(0.0, min(1.0, float(raw)))
        except ValueError:
            pass
    return max(0.0, min(1.0, min_confidence() + _CATEGORY_FLOOR_DELTA.get((category or "").lower(), 0.0)))


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def is_noise(content: str) -> bool:
    """True when the content cannot carry a durable fact (empty, tiny, filler)."""
    normalized = _normalize(content)
    if len(normalized) < _MIN_CONTENT_CHARS:
        return True
    if not re.search(r"[^\W\d_]", normalized):
        return True  # digits/punctuation only, no words
    return bool(_NOISE_RE.match(normalized))


def decide_candidate(
    *,
    subject: str,
    content: str,
    confidence: float,
    sensitivity: str,
    embedding: list[float] | None,
    active_items: list[dict[str, Any]],
    coerce_embedding,
    category: str = "",
) -> dict[str, Any]:
    """Decide what should happen to a candidate memory item.

    active_items: rows with keys subject, category, content, embedding (JSON or list).
    Returns {"decision": promote|review|reject, "reason": str, "conflict_with_id": str|None}.
    """
    if is_noise(content):
        return {"decision": _DECISION_REJECT, "reason": "noise", "conflict_with_id": None}

    same_subject = [row for row in active_items if _normalize(str(row.get("subject") or "")) == _normalize(subject)]
    for row in same_subject:
        if _normalize(str(row.get("content") or "")) == _normalize(content):
            return {"decision": _DECISION_REJECT, "reason": "duplicate-of-active", "conflict_with_id": None}
    if same_subject:
        return {
            "decision": _DECISION_REVIEW,
            "reason": "conflict-with-active",
            "conflict_with_id": str(same_subject[0].get("id")) if same_subject[0].get("id") else None,
        }

    if embedding:
        for row in active_items:
            other = coerce_embedding(row.get("embedding"))
            if other and cosine_similarity(embedding, other) > _DUP_THRESHOLD:
                return {"decision": _DECISION_REJECT, "reason": "near-duplicate-of-active", "conflict_with_id": None}

    if str(sensitivity or "internal") in {"confidential", "restricted"}:
        return {"decision": _DECISION_REVIEW, "reason": "sensitive", "conflict_with_id": None}

    if float(confidence or 0.0) < min_confidence_for(category):
        return {"decision": _DECISION_REVIEW, "reason": "low-confidence", "conflict_with_id": None}

    return {"decision": _DECISION_PROMOTE, "reason": "clear-fact", "conflict_with_id": None}
