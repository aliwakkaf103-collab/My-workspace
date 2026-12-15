"""Estimated reading activity is not inferred from aggregate pageview counts."""
from __future__ import annotations

import calendar
from datetime import date, datetime, timezone
from functools import lru_cache
import re

from app import public_provider_http
from app.verified_source_reply import ProviderReply, ProviderStatus

_BASE = 'https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/ar.wikipedia.org/all-access/user/monthly/'
_POLICY = 'https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/documentation/access-policy.html'
_CMD = re.compile(r'^(?P<mode>arabic wikipedia monthly views|مشاهدات ويكيبيديا العربية)\s*:\s*(?P<month>[0-9]{4}-[0-9]{2})$', re.ASCII | re.I)


@lru_cache(maxsize=48)
def _count(month: date) -> tuple[int, str]:
    begin = f'{month:%Y%m}0100'
    last = f'{month:%Y%m}{calendar.monthrange(month.year, month.month)[1]:02d}00'
    url = f'{_BASE}{begin}/{last}'
    raw = public_provider_http.get(url, {})
    rows = raw.get('items') if isinstance(raw, dict) else None
    if not isinstance(rows, list) or len(rows) != 1 or not isinstance(row := rows[0], dict):
        raise ValueError('Expected one aggregate record')
    expected = dict(project='ar.wikipedia', access='all-access', agent='user', granularity='monthly', timestamp=begin)
    if any(row.get(k) != v for k, v in expected.items()) or type(n := row.get('views')) is not int or not 0 <= n < 10**12:
        raise ValueError('Unexpected project, date, filters or pageview count')
    return n, url


def _match(text: str):
    return _CMD.fullmatch(text.strip()) if len(text) <= 64 else None


def lookup(text: str, *, enabled: bool = True) -> str | None:
    if not (m := _match(text)):
        return None
    raw = m['month']
    ar = m['mode'] == 'مشاهدات ويكيبيديا العربية'
    if not enabled:
        return ProviderStatus('بحث مشاهدات ويكيبيديا مو مفعّل هون.' if ar else 'This Wikimedia lookup is not enabled here.')
    unavailable = ProviderStatus('ما قدرت أتأكد من مشاهدات ويكيبيديا العربية لهالشهر.' if ar else 'No verified Arabic Wikipedia pageview count for that month.')
    try:
        month = date.fromisoformat(raw + '-01')
        if not date(2015, 8, 1) <= month < datetime.now(timezone.utc).date().replace(day=1):
            return unavailable
        n, url = _count(month)
    except ValueError:
        return unavailable
    note = ('مشاهدات صفحات ويكيبيديا العربية بكل طرق الوصول، من فئة user عند ويكيميديا. العدد مو عدد أشخاص ولا زيارات من بلد معيّن.' if ar else
            'Arabic Wikipedia pageviews, all access methods, Wikimedia user-agent category. Not unique readers or traffic from a particular country.')
    return ProviderReply(f'{raw} | {n:,}\n{note}\nWikimedia Analytics API (CC0 1.0)\n{url}\n{_POLICY}', 'Wikimedia Analytics API')
