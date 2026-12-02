from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
for pkg in ("apps/api", "apps/worker", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    p = str(ROOT_DIR / pkg)
    if p not in sys.path:
        sys.path.insert(0, p)

TEST_DB_FILE = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
TEST_DB_FILE.close()
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_FILE.name}"
os.environ["APP_ENV"] = "development"
os.environ["A30_LOCKDOWN"] = "false"

from app.db import get_connection, init_db  # noqa: E402
from app.helpers import utc_now  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402

from policies.security_headers import review_headers  # noqa: E402

# FINDING (I02): the API currently sends none of these headers. They are recorded here so the
# gap is visible and tracked; when a header is added (middleware in main.py, a shared file),
# remove it from this list and the test keeps guarding it.
API_KNOWN_MISSING = {"x-content-type-options", "x-frame-options", "referrer-policy", "content-security-policy"}


class TestReviewFunction(unittest.TestCase):
    def test_good_headers(self):
        good = {"X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer",
                "Strict-Transport-Security": "max-age=31536000; includeSubDomains", "Content-Security-Policy": "default-src 'self'"}
        self.assertEqual(review_headers(good), {"missing": [], "weak": []})

    def test_weak_and_missing(self):
        out = review_headers({"X-Content-Type-Options": "sniff", "Strict-Transport-Security": "max-age=60"})
        self.assertIn("x-content-type-options", out["weak"])
        self.assertIn("strict-transport-security", out["weak"])
        self.assertIn("x-frame-options", out["missing"])

    def test_http_skips_hsts(self):
        self.assertNotIn("strict-transport-security", review_headers({}, is_https=False)["missing"])

    def test_garbage_hsts_value_is_weak_not_crash(self):
        self.assertIn("strict-transport-security", review_headers({"Strict-Transport-Security": "max-age=abc"})["weak"])


class TestApiHeaders(unittest.TestCase):
    def test_api_header_gap_matches_known_list(self):
        resp = TestClient(app).get("/api/v1/health/live")
        result = review_headers(resp.headers, is_https=False)
        self.assertEqual(set(result["missing"]) | set(result["weak"]), API_KNOWN_MISSING,
                         "API headers changed: update API_KNOWN_MISSING (shrink it when you add a header)")


if __name__ == "__main__":
    unittest.main()
