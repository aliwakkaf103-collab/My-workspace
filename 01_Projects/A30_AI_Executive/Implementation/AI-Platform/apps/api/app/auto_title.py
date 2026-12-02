"""AI auto-titles for conversations.

After the first real exchange (one user message plus the assistant reply) a short title
(max 3 words, same language as the conversation) is generated with one cheap model call.
Rules:
  * only while the title is still the default or empty (never overwrites a user-typed or edited title);
  * the overwrite guard is also in the UPDATE statement itself, so a concurrent manual rename wins;
  * one attempt per conversation: it is only tried when the conversation has exactly one user message,
    so a failure keeps the default title and is never retried;
  * any error (provider, parsing, database) is swallowed and returns None.
"""

from __future__ import annotations

import re
from typing import Any, Callable

DEFAULT_TITLES: tuple[str, ...] = ("", "محادثة جديدة", "New conversation", "New Conversation")
MAX_WORDS = 3
MAX_CHARS = 40

TITLE_SYSTEM_PROMPT = (
    "أعطِ عنواناً قصيراً جداً لهذه المحادثة يلخص الفكرة الأساسية فيها، من كلمتين إلى ثلاث كلمات كحد أقصى. "
    "اكتب العنوان بنفس لغة المستخدم (إذا كتب بالعربية فالعنوان بالعربية). "
    "بدون علامات تنصيص، بدون نقطة في الآخر، بدون شرح. رد بالعنوان فقط. "
    "Give this conversation a title of 2-3 words maximum, in the user's language. Reply with the title only."
)

_QUOTES = "\"'`“”‘’«»„‟「」『』"
_TRAILING = ".،,;:!?؟…。 \t\n-–—"


def is_default_title(title: Any) -> bool:
    return str(title or "").strip() in DEFAULT_TITLES


def clean_title(raw: Any) -> str:
    """Normalise a model reply into a 1-3 word title; returns '' when nothing usable is left."""
    text = str(raw or "").strip()
    if not text:
        return ""
    text = text.splitlines()[0].strip()
    text = re.sub(r"^(?:title|العنوان)\s*[:：]\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"^[#*\-\s]+", "", text)
    text = text.strip(_QUOTES + " ")
    text = text.replace("*", "").strip(_QUOTES + " ")
    text = text.rstrip(_TRAILING).strip(_QUOTES + " ").rstrip(_TRAILING)
    words = text.split()
    if not words:
        return ""
    text = " ".join(words[:MAX_WORDS])
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS].rstrip()
    return text


def maybe_autotitle(
    conn: Any,
    tenant_id: str,
    conversation_id: str,
    user_text: str,
    reply_text: str,
    generate: Callable[[list[tuple[str, str]]], str],
) -> str | None:
    """Try to auto-name the conversation. Returns the new title, or None if nothing was changed.

    `generate` takes [(role, content), ...] and returns the model text; it may raise.
    """
    try:
        conv = conn.execute(
            "SELECT title FROM conversations WHERE id = ? AND tenant_id = ?", (conversation_id, tenant_id)
        ).fetchone()
        if not conv or not is_default_title(conv["title"]):
            return None
        counts = conn.execute(
            "SELECT COUNT(*) AS n FROM messages WHERE tenant_id = ? AND conversation_id = ? AND sender_type = 'user'",
            (tenant_id, conversation_id),
        ).fetchone()
        if int(counts["n"]) != 1:
            return None  # first exchange only: a failed attempt is not retried on later messages
        raw = generate(
            [
                ("system", TITLE_SYSTEM_PROMPT),
                ("user", f"{user_text[:600]}\n---\n{reply_text[:600]}"),
            ]
        )
        title = clean_title(raw)
        if not title or is_default_title(title):
            return None
        placeholders = ",".join("?" for _ in DEFAULT_TITLES)
        # The guard repeats in SQL so a manual rename made meanwhile is never overwritten.
        conn.execute(
            f"UPDATE conversations SET title = ?, updated_at = ? WHERE id = ? AND tenant_id = ? AND title IN ({placeholders})",
            (title, _now(), conversation_id, tenant_id, *DEFAULT_TITLES),
        )
        check = conn.execute(
            "SELECT title FROM conversations WHERE id = ? AND tenant_id = ?", (conversation_id, tenant_id)
        ).fetchone()
        return title if check and check["title"] == title else None
    except Exception:
        return None


def _now() -> str:
    from app.helpers import utc_now

    return utc_now()
