"""H05 Log redaction helper: scrub secret-shaped values before they reach logs.

Not yet wired into ``observability.log_event`` (shared file); a follow-up can call
``redact_fields`` there. ``tests/unit/test_log_redaction_h05.py`` audits that no
log call passes a sensitive-looking keyword today.
"""

from __future__ import annotations

import re
from typing import Any

from policies import SECRET_PATTERNS

SENSITIVE_KEY_RE = re.compile(r"(password|passwd|secret|token|api_?key|authorization|cookie|credential|otp|code_hash|email|recipient)", re.IGNORECASE)
REDACTED = "[REDACTED]"


def redact_text(text: str) -> str:
    out = text
    for pattern in SECRET_PATTERNS:
        out = pattern.sub(REDACTED, out)
    return out


def redact_fields(fields: dict[str, Any]) -> dict[str, Any]:
    clean: dict[str, Any] = {}
    for key, value in fields.items():
        if SENSITIVE_KEY_RE.search(str(key)):
            clean[key] = REDACTED
        elif isinstance(value, str):
            clean[key] = redact_text(value)
        elif isinstance(value, dict):
            clean[key] = redact_fields(value)
        elif isinstance(value, (list, tuple)):
            clean[key] = [redact_text(v) if isinstance(v, str) else v for v in value]
        else:
            clean[key] = value
    return clean
