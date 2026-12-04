"""H05 Log redaction helper: scrub secret-shaped values before they reach logs.

Wired into ``observability.log_event`` (every event field passes through
``redact_fields``). ``tests/unit/test_log_redaction_h05.py`` audits that no
log call passes a sensitive-looking keyword today.
"""

from __future__ import annotations

import re
from typing import Any

from policies import SECRET_PATTERNS

SENSITIVE_KEY_RE = re.compile(r"(password|passwd|secret|token|api_?key|authorization|cookie|credential|otp|code_hash|email|recipient)", re.IGNORECASE)
REDACTED = "[REDACTED]"

# Log-only patterns. SECRET_PATTERNS also refuses user content, so these extras live here: connection
# strings with credentials, key/value pairs whose key names a secret, and more provider key shapes.
LOG_ONLY_PATTERNS = [
    (re.compile(r"(?<=://)[^/\s:@]*:[^/\s@]+@"), REDACTED + "@"),  # scheme://user:password@host
    (
        re.compile(r"(?i)\b([\w-]*(?:token|secret|passwd|api[_-]?key|cookie|authorization)[\w-]*)(\s*[:=]\s*)[^\s,;&\"'}]+"),
        r"\1\2" + REDACTED,
    ),
    (re.compile(r"\bGOCSPX-[A-Za-z0-9_-]{20,}"), REDACTED),  # Google OAuth client secret
    (re.compile(r"\bgsk_[A-Za-z0-9]{20,}"), REDACTED),  # Groq
    (re.compile(r"\bre_[A-Za-z0-9]{20,}"), REDACTED),  # Resend
]


def redact_text(text: str) -> str:
    out = text
    for pattern in SECRET_PATTERNS:
        out = pattern.sub(REDACTED, out)
    for pattern, repl in LOG_ONLY_PATTERNS:
        out = pattern.sub(repl, out)
    return out


def _redact_value(value: Any) -> Any:
    if isinstance(value, str):
        return redact_text(value)
    if isinstance(value, dict):
        return redact_fields(value)
    if isinstance(value, (list, tuple)):
        return [_redact_value(v) for v in value]
    return value


def redact_fields(fields: dict[str, Any]) -> dict[str, Any]:
    clean: dict[str, Any] = {}
    for key, value in fields.items():
        if SENSITIVE_KEY_RE.search(str(key)):
            clean[key] = REDACTED
        else:
            clean[key] = _redact_value(value)
    return clean
