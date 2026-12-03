"""Voice calls are capped and /readyz has its own executor (health-check starvation, 2026-12-03)."""
import re
import unittest
from pathlib import Path

SRC = (Path(__file__).resolve().parents[2] / "apps/api/app/main.py").read_text()


class VoiceHealthIsolationTest(unittest.TestCase):
    def test_readyz_is_async_on_dedicated_executor(self):
        self.assertIn("_HEALTH_EXECUTOR = ThreadPoolExecutor(max_workers=2", SRC)
        self.assertRegex(SRC, r"async def health_ready\(request: Request\):")
        self.assertIn("run_in_executor(_HEALTH_EXECUTOR, _readiness_check, request)", SRC)

    def test_voice_routes_hold_a_slot(self):
        self.assertEqual(len(re.findall(r"with _voice_slot\(\):", SRC)), 2)

    def test_slot_cap_returns_503_when_full(self):
        from app import main

        held = []
        try:
            while main._VOICE_SLOTS.acquire(blocking=False):
                held.append(1)
            with self.assertRaises(Exception) as cm:
                with main._voice_slot():
                    pass
            self.assertEqual(getattr(cm.exception, "status_code", None), 503)
        finally:
            for _ in held:
                main._VOICE_SLOTS.release()


if __name__ == "__main__":
    unittest.main()
