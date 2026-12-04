"""Login-CSRF binding for Sign in with Google.

/api/v1/auth/google/start binds the signed state to a short-lived httpOnly
cookie (ai_gstate). Both callbacks must reject a state that does not match the
cookie in the calling browser, and the valid browser flow must be unchanged.
"""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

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

from fastapi.testclient import TestClient  # noqa: E402
from app.db import init_db  # noqa: E402
from app.main import app  # noqa: E402
from app.services.google_signin import issue_state  # noqa: E402

GOOGLE_ENV = {
    "GOOGLE_SIGNIN_CLIENT_ID": "test-client-id.apps.googleusercontent.com",
    "GOOGLE_SIGNIN_CLIENT_SECRET": "test-secret",
    "GOOGLE_SIGNIN_REDIRECT_URI": "https://app.example.test/auth/google/callback",
}
SECRET = os.environ.get("APP_SECRET_KEY", "dev-secret-change-in-production")
OWNER_EMAIL = "owner@ai-platform.local"


def fake_tokeninfo(url: str):
    return {
        "aud": GOOGLE_ENV["GOOGLE_SIGNIN_CLIENT_ID"],
        "sub": "google-sub-cookie-test",
        "email": OWNER_EMAIL,
        "email_verified": "true",
        "exp": "9999999999",
        "name": "Owner",
    }


def fail_if_exchanged(url: str, fields: dict):
    raise AssertionError("code exchange must not run when the state cookie check failed")


class TestGoogleSignInStateCookie(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        init_db(os.environ["DATABASE_URL"])
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls) -> None:
        if os.path.exists(TEST_DB_FILE.name):
            os.remove(TEST_DB_FILE.name)

    def setUp(self) -> None:
        self.client.cookies.clear()

    def test_01_start_sets_short_lived_httponly_cookie(self) -> None:
        with patch.dict(os.environ, GOOGLE_ENV):
            res = self.client.get("/api/v1/auth/google/start")
            self.assertEqual(res.status_code, 200)
            set_cookie = res.headers.get("set-cookie", "")
            self.assertIn("ai_gstate=", set_cookie)
            self.assertIn("HttpOnly", set_cookie)
            self.assertIn("Max-Age=600", set_cookie)
            self.assertIn("Path=/api/v1/auth/google", set_cookie)
            # Cookie value is the state itself, so the callback can compare them.
            self.assertIn(res.json()["data"]["state"], set_cookie)

    def test_02_post_callback_missing_cookie_rejected_before_exchange(self) -> None:
        with patch.dict(os.environ, GOOGLE_ENV):
            state = issue_state(SECRET)  # valid signature, but no browser cookie
            with patch("app.services.google_signin._http_post_form", side_effect=fail_if_exchanged):
                res = self.client.post("/api/v1/auth/google/callback", json={"code": "x", "state": state})
            self.assertEqual(res.status_code, 401)
            self.assertEqual(res.json()["error"]["code"], "UNAUTHENTICATED")

    def test_03_post_callback_mismatched_cookie_rejected_before_exchange(self) -> None:
        with patch.dict(os.environ, GOOGLE_ENV):
            self.client.get("/api/v1/auth/google/start")  # sets cookie for state A
            other_state = issue_state(SECRET)  # attacker-injected valid state B
            with patch("app.services.google_signin._http_post_form", side_effect=fail_if_exchanged):
                res = self.client.post("/api/v1/auth/google/callback", json={"code": "x", "state": other_state})
            self.assertEqual(res.status_code, 401)

    def test_04_get_callback_missing_cookie_redirects_state_error(self) -> None:
        with patch.dict(os.environ, GOOGLE_ENV):
            state = issue_state(SECRET)
            with patch("app.services.google_signin._http_post_form", side_effect=fail_if_exchanged):
                res = self.client.get(
                    "/api/v1/auth/google/callback",
                    params={"code": "x", "state": state},
                    follow_redirects=False,
                )
            self.assertEqual(res.status_code, 302)
            self.assertIn("google_error=state", res.headers["location"])

    def test_05_get_callback_mismatched_cookie_redirects_state_error(self) -> None:
        with patch.dict(os.environ, GOOGLE_ENV):
            self.client.get("/api/v1/auth/google/start")  # cookie for state A
            other_state = issue_state(SECRET)
            with patch("app.services.google_signin._http_post_form", side_effect=fail_if_exchanged):
                res = self.client.get(
                    "/api/v1/auth/google/callback",
                    params={"code": "x", "state": other_state},
                    follow_redirects=False,
                )
            self.assertEqual(res.status_code, 302)
            self.assertIn("google_error=state", res.headers["location"])

    def test_06_valid_flow_unchanged_and_cookie_consumed(self) -> None:
        with patch.dict(os.environ, GOOGLE_ENV):
            state = self.client.get("/api/v1/auth/google/start").json()["data"]["state"]

            def fake_post(url, fields):
                return {"id_token": "header.payload.sig", "access_token": "ya29.fake"}

            with patch("app.services.google_signin._http_post_form", side_effect=fake_post), patch(
                "app.services.google_signin._http_get_json", side_effect=fake_tokeninfo
            ):
                res = self.client.get(
                    "/api/v1/auth/google/callback",
                    params={"code": "google-auth-code", "state": state},
                    follow_redirects=False,
                )
            self.assertEqual(res.status_code, 302, res.text)
            self.assertIn("gt=", res.headers["location"])
            # Cookie is consumed: the response asks the browser to drop it.
            set_cookie = res.headers.get("set-cookie", "")
            self.assertIn("ai_gstate=", set_cookie)
            self.assertNotIn(state, set_cookie)


if __name__ == "__main__":
    unittest.main()
