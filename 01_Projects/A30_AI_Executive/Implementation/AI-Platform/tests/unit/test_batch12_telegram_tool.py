import json
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT_DIR = Path(__file__).resolve().parents[2]
for _pkg in ("apps/api", "apps/worker", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    _p = str(ROOT_DIR / _pkg)
    if _p not in sys.path:
        sys.path.insert(0, _p)

from app import telegram_channel as tg  # noqa: E402


class Batch12(unittest.TestCase):
    def test_link_previews_disabled(self):
        seen = []
        class R:
            def read(self, n): return b""
        def fake(req, timeout=0):
            seen.append(json.loads(req.data)); return R()
        with mock.patch.dict("os.environ", {"TELEGRAM_BOT_TOKEN": "T"}), mock.patch.object(tg.urllib.request, "urlopen", fake):
            self.assertTrue(tg._send_part("T", "1", "see https://a.com"))
        self.assertEqual(seen[0]["link_preview_options"], {"is_disabled": True})

    def test_typing_indicator_best_effort(self):
        calls = []
        class R:
            def read(self, n): return b""
        def ok(req, timeout=0):
            calls.append((req.full_url.rsplit("/", 1)[1], json.loads(req.data), timeout)); return R()
        with mock.patch.dict("os.environ", {"TELEGRAM_BOT_TOKEN": "T"}):
            with mock.patch.object(tg.urllib.request, "urlopen", ok):
                tg.send_typing("9")
            self.assertEqual(calls, [("sendChatAction", {"chat_id": "9", "action": "typing"}, 3)])
            with mock.patch.object(tg.urllib.request, "urlopen", side_effect=OSError("down")):
                tg.send_typing("9")  # must not raise
        with mock.patch.dict("os.environ", {"TELEGRAM_BOT_TOKEN": ""}), mock.patch.object(tg.urllib.request, "urlopen", side_effect=AssertionError):
            tg.send_typing("9")

    def test_truncated_reply_is_marked(self):
        parts = tg.split_message("x" * 30000)
        self.assertEqual(len(parts), 5)
        self.assertTrue(parts[-1].endswith("...(cut)"))
        self.assertFalse(tg.split_message("short")[0].endswith("(cut)"))

    def test_live_slash_commands_need_no_model(self):
        with mock.patch("app.answer_tools.run", side_effect=lambda t, a: f"{t}|{a}") as run:
            self.assertEqual(tg.live_command("/weather", "Damascus"), "weather.now|{'place': 'Damascus'}")
            self.assertEqual(tg.live_command("/search", "messi vs ronaldo"), "web.search|{'query': 'messi vs ronaldo'}")
            self.assertEqual(tg.live_command("/fx", "100 USD EUR"), "fx.rate|{'from': 'USD', 'to': 'EUR', 'amount': 100.0}")
            self.assertEqual(tg.live_command("/prayer", "Damascus Syria"), "prayer.times|{'city': 'Damascus', 'country': 'Syria'}")
            self.assertEqual(run.call_count, 4)
        self.assertIn("Usage", tg.live_command("/weather", ""))
        self.assertIn("Usage", tg.live_command("/fx", "100"))
        self.assertIn("Usage", tg.live_command("/prayer", "Damascus"))
        self.assertIsNone(tg.live_command("/other", "x"))
