"""Offline quick-start examples for explicitly enabled public-source lookups."""
from __future__ import annotations

_HELP = {'public source examples', 'public data help', 'أمثلة مصادر عامة', 'امثلة مصادر عامة', 'مساعدة المصادر العامة'}
_EXAMPLES = (
    ('wiki-ar-pageviews', 'Arabic Wikipedia pageviews for one month', 'مشاهدات ويكيبيديا العربية بشهر محدد', 'arabic wikipedia monthly views: 2024-01', 'مشاهدات ويكيبيديا العربية: 2024-01'),
)


def lookup(text: str, enabled: bool, allowed: frozenset[str] | None) -> str | None:
    if len(text) > 70:
        return None
    key = ' '.join(text.strip().lower().split()).rstrip('?؟')
    if key not in _HELP:
        return None
    ar = any('\u0600' <= char <= '\u06ff' for char in key)
    if not enabled or not allowed:
        return 'ما في مصادر عامة مفعّلة لهالطلبات.' if ar else 'No public-source lookups are enabled for these requests.'
    examples = [(item[2], item[4]) if ar else (item[1], item[3]) for item in _EXAMPLES if item[0] in allowed]
    if not examples:
        return 'ما في أمثلة جاهزة للمصادر المفعّلة.' if ar else 'No examples are listed for the public sources currently enabled.'
    title = 'أمثلة للمصادر العامة المفعّلة' if ar else 'Examples for enabled public sources'
    return '\n'.join([title, *(f'{name}: {example}' for name, example in examples[:6])])
