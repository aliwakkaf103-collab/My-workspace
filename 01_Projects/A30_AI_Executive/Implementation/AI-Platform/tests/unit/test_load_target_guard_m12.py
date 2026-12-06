"""M12: the load-test harness must refuse production hosts."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "load"))
from target_guard import PRODUCTION_HOSTS, assert_safe_target  # noqa: E402


class TestTargetGuard(unittest.TestCase):
    def test_production_hosts_refused(self):
        for host in PRODUCTION_HOSTS:
            with self.assertRaises(ValueError):
                assert_safe_target(f"https://{host}")
            with self.assertRaises(ValueError):
                assert_safe_target(f"https://{host.upper()}/api/v1/livez")

    def test_local_and_staging_allowed(self):
        self.assertEqual(assert_safe_target("http://127.0.0.1:8000"), "127.0.0.1")
        self.assertEqual(assert_safe_target("https://a30-staging.onrender.com"), "a30-staging.onrender.com")

    def test_garbage_refused(self):
        for bad in ("", "not a url", "http://"):
            with self.assertRaises(ValueError):
                assert_safe_target(bad)

    def test_locustfile_only_reads(self):
        src = (Path(__file__).resolve().parents[1] / "load" / "locustfile.py").read_text()
        for verb in (".post(", ".put(", ".delete(", ".patch("):
            self.assertNotIn(verb, src)


if __name__ == "__main__":
    unittest.main()


class TestRailwayAndPagesHostsRefused(unittest.TestCase):
    def test_current_production_hosts_are_refused(self):
        for host in ("my-workspace-production-9596ca2f.up.railway.app", "a30-ai-executive.pages.dev"):
            with self.assertRaises(ValueError):
                assert_safe_target(f"https://{host}/")
        self.assertEqual(assert_safe_target("http://127.0.0.1:8000"), "127.0.0.1")
