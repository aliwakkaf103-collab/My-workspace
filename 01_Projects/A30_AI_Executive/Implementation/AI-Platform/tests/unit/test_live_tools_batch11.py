import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
for _pkg in ("apps/api", "apps/worker", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    _p = str(ROOT_DIR / _pkg)
    if _p not in sys.path:
        sys.path.insert(0, _p)
import unittest
from unittest import mock

from app import live_tools as lt
from app import answer_tools as at


def _fake(routes):
    def get(url, params):
        for k, v in routes.items():
            if k in url:
                if isinstance(v, Exception):
                    raise v
                return v(params) if callable(v) else v
        raise ValueError(lt._UNAVAILABLE)
    return get


class LiveTools(unittest.TestCase):
    def test_registered_and_prompt_fits(self):
        for t in ("web.search", "weather.now", "fx.rate", "crypto.price"):
            self.assertIn(t, at.TOOLS)
        from app import brain
        self.assertLess(len(brain.GUIDE) + len(brain.capabilities_text(__import__("app.chat_actions", fromlist=["x"]).TOOLS, {})), 16000)

    def test_weather(self):
        r = {"geocoding": {"results": [{"name": "Damascus", "country": "Syria", "latitude": 33.5, "longitude": 36.3}]},
             "forecast": {"current": {"temperature_2m": 13.2, "weather_code": 3, "wind_speed_10m": 5, "relative_humidity_2m": 60, "time": "2026-12-07T13:15"}}}
        with mock.patch.object(lt, "_get", _fake(r)):
            out = lt.weather_now({"place": "Damascus"})
        self.assertIn("13.2°C", out); self.assertIn("overcast", out); self.assertIn("observed 2026-12-07 13:15", out)

    def test_weather_unknown_place(self):
        with mock.patch.object(lt, "_get", _fake({"geocoding": {"results": []}})):
            with self.assertRaises(ValueError):
                lt.weather_now({"place": "zzzz"})

    def test_fx(self):
        r = {"open.er-api": {"result": "success", "rates": {"EUR": 0.5}, "time_last_update_utc": "Mon, 07 Dec 2026 00:02:31 +0000"}}
        with mock.patch.object(lt, "_get", _fake(r)):
            out = lt.fx_rate({"from": "usd", "to": "eur", "amount": 10})
        self.assertIn("10 USD = 5 EUR", out); self.assertIn("updated Mon, 07 Dec 2026", out)
        with self.assertRaises(ValueError):
            lt.fx_rate({"from": "us", "to": "eur"})

    def test_crypto(self):
        r = {"coingecko": {"bitcoin": {"usd": 47932, "usd_24h_change": -1.234}}}
        with mock.patch.object(lt, "_get", _fake(r)):
            out = lt.crypto_price({"coin": "Bitcoin"})
        self.assertIn("47,932 USD", out); self.assertIn("-1.2%", out)
        with mock.patch.object(lt, "_get", _fake(r)):
            with self.assertRaises(ValueError):
                lt.crypto_price({"coin": "nonexistent"})

    def test_search_and_miss(self):
        def api(p):
            if p.get("list") == "search":
                return {"query": {"search": [{"title": "Eiffel Tower"}, {"title": "Paris"}]}}
            return {"query": {"pages": {"1": {"extract": "A tower in Paris."}}}}
        with mock.patch.object(lt, "_get", _fake({"wikipedia": api})):
            out = lt.web_search({"query": "eiffel"})
        self.assertIn("Eiffel Tower: A tower in Paris.", out); self.assertIn("Wikipedia en", out); self.assertIn("Also: Paris", out)
        with mock.patch.object(lt, "_get", _fake({"wikipedia": {"query": {"search": []}}})):
            self.assertIn("only search Wikipedia", lt.web_search({"query": "qqq"}))

    def test_arabic_uses_ar_wiki_and_failure_is_clean(self):
        seen = []
        def api(p):
            seen.append(p); return {"query": {"search": []}}
        with mock.patch.object(lt, "_get", lambda u, p: (seen.append(u), api(p))[1]):
            lt.web_search({"query": "دمشق"})
        self.assertIn("https://ar.wikipedia.org/w/api.php", seen)
        with mock.patch.object(lt, "_get", _fake({})):
            self.assertIn("web.search: I couldn't reach", at.run("web.search", {"query": "x"}))

    def test_get_failure_is_clean_and_cached(self):
        lt._CACHE.clear()
        with mock.patch.object(lt.httpx, "get", side_effect=RuntimeError("secret internals")):
            with self.assertRaises(ValueError) as c:
                lt._get("https://example.invalid/x", {})
        self.assertNotIn("secret", str(c.exception))
        calls = []
        class R:
            content = b"{}"
            def raise_for_status(self): pass
            def json(self): return {"a": 1}
        with mock.patch.object(lt.httpx, "get", lambda *a, **k: (calls.append(1), R())[1]):
            lt._get("https://h/x", {"q": 1}); lt._get("https://h/x", {"q": 1})
        self.assertEqual(len(calls), 1)

    def test_telegram_web_search_runs_live_not_device(self):
        from app import telegram_channel as tc
        self.assertTrue(tc.wants_web_search("رو دور ع غوغل عن دمشق"))
