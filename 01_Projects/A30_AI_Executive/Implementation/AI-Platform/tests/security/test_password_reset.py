from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

ROOT_DIR = Path(__file__).resolve().parents[2]
for pkg in ("apps/api", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    p = str(ROOT_DIR / pkg)
    if p not in sys.path:
        sys.path.insert(0, p)

TEST_DB_FILE = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
TEST_DB_FILE.close()
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_FILE.name}"
os.environ["APP_ENV"] = "development"

from fastapi.testclient import TestClient  # noqa: E402
from app.db import db_session, init_db  # noqa: E402
from app.main import app  # noqa: E402
from app.rate_limit import auth_rate_limiter, password_reset_confirm_limiter, password_reset_request_limiter  # noqa: E402
from app.security import hash_token  # noqa: E402
from app.email import is_email_configured, send_password_reset_email  # noqa: E402


class TestPasswordResetFlow(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        init_db(os.environ["DATABASE_URL"])
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls) -> None:
        if os.path.exists(TEST_DB_FILE.name):
            os.remove(TEST_DB_FILE.name)

    def setUp(self) -> None:
        auth_rate_limiter.reset()
        password_reset_request_limiter.reset()
        password_reset_confirm_limiter.reset()
        self.mail_config = patch.dict(
            os.environ,
            {
                "SMTP_HOST": "smtp.example.test",
                "SMTP_PORT": "587",
                "SMTP_FROM_EMAIL": "no-reply@example.test",
                "SMTP_STARTTLS": "true",
                "PUBLIC_APP_URL": "https://app.example.test",
            },
        )
        self.mail_config.start()

    def tearDown(self) -> None:
        self.mail_config.stop()

    @patch("app.main.send_password_reset_email")
    def test_request_is_non_enumerating_and_stores_only_token_digest(self, send_mail) -> None:
        known = self.client.post("/api/v1/auth/password-reset/request", json={"email": "owner@ai-platform.local"})
        unknown = self.client.post("/api/v1/auth/password-reset/request", json={"email": "nobody@example.test"})

        self.assertEqual(known.status_code, 202)
        self.assertEqual(unknown.status_code, 202)
        self.assertEqual(known.json()["data"], unknown.json()["data"])
        send_mail.assert_called_once()
        raw_token = send_mail.call_args.kwargs["token"]
        self.assertGreaterEqual(len(raw_token), 32)

        with db_session() as conn:
            row = conn.execute(
                "SELECT token_hash, expires_at, used_at FROM password_reset_tokens WHERE token_hash = ?",
                (hash_token(raw_token),),
            ).fetchone()
        self.assertIsNotNone(row)
        self.assertNotEqual(row["token_hash"], raw_token)
        self.assertIsNone(row["used_at"])

    @patch("app.main.send_password_reset_email")
    def test_reset_changes_password_revokes_refresh_and_token_is_single_use(self, send_mail) -> None:
        login = self.client.post(
            "/api/v1/auth/session",
            json={"email": "owner@ai-platform.local", "password": "Admin123!"},
        )
        self.assertEqual(login.status_code, 200)
        old_refresh = login.json()["data"]["refresh_token"]
        old_access = login.json()["data"]["access_token"]

        requested = self.client.post(
            "/api/v1/auth/password-reset/request",
            json={"email": "owner@ai-platform.local"},
        )
        self.assertEqual(requested.status_code, 202)
        raw_token = send_mail.call_args.kwargs["token"]

        changed = self.client.post(
            "/api/v1/auth/password-reset/confirm",
            json={
                "token": raw_token,
                "password": "NewStrongPassword123!",
                "password_confirmation": "NewStrongPassword123!",
            },
        )
        self.assertEqual(changed.status_code, 200, changed.text)
        self.assertEqual(changed.json()["data"]["status"], "password_updated")

        old_login = self.client.post(
            "/api/v1/auth/session",
            json={"email": "owner@ai-platform.local", "password": "Admin123!"},
        )
        new_login = self.client.post(
            "/api/v1/auth/session",
            json={"email": "owner@ai-platform.local", "password": "NewStrongPassword123!"},
        )
        self.assertEqual(old_login.status_code, 401)
        self.assertEqual(new_login.status_code, 200)
        stale_access = self.client.get("/api/v1/me", headers={"Authorization": f"Bearer {old_access}"})
        fresh_access = self.client.get("/api/v1/me", headers={"Authorization": f"Bearer {new_login.json()['data']['access_token']}"})
        self.assertEqual(stale_access.status_code, 401)
        self.assertEqual(fresh_access.status_code, 200)

        replay = self.client.post(
            "/api/v1/auth/password-reset/confirm",
            json={
                "token": raw_token,
                "password": "AnotherStrongPassword123!",
                "password_confirmation": "AnotherStrongPassword123!",
            },
        )
        self.assertEqual(replay.status_code, 400)
        self.assertEqual(replay.json()["error"]["code"], "INVALID_RESET_TOKEN")

        revoked_refresh = self.client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh})
        self.assertEqual(revoked_refresh.status_code, 401)

    def test_expired_token_and_mismatched_password_are_rejected(self) -> None:
        token = "A" * 48
        token_id = str(uuid4())
        with db_session() as conn:
            user = conn.execute("SELECT id FROM users WHERE email = ?", ("owner@ai-platform.local",)).fetchone()
            conn.execute(
                """
                INSERT INTO password_reset_tokens (id, user_id, token_hash, expires_at, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (token_id, user["id"], hash_token(token), "2020-01-01T00:00:00Z", "2019-12-31T00:00:00Z"),
            )

        expired = self.client.post(
            "/api/v1/auth/password-reset/confirm",
            json={"token": token, "password": "NewStrongPassword123!", "password_confirmation": "NewStrongPassword123!"},
        )
        self.assertEqual(expired.status_code, 400)

        mismatch = self.client.post(
            "/api/v1/auth/password-reset/confirm",
            json={"token": token, "password": "NewStrongPassword123!", "password_confirmation": "DifferentPassword123!"},
        )
        self.assertEqual(mismatch.status_code, 422)


class TestResendEmailAdapter(unittest.TestCase):
    def test_resend_configuration_works_without_smtp_ports(self) -> None:
        with patch.dict(os.environ, {
            "EMAIL_PROVIDER": "resend",
            "RESEND_API_KEY": "re_test_key",
            "EMAIL_FROM_EMAIL": "A30 <no-reply@example.test>",
            "PUBLIC_APP_URL": "https://app.example.test",
            "APP_ENV": "production",
        }, clear=False):
            self.assertTrue(is_email_configured())

    def test_resend_sends_https_request_with_idempotency_key(self) -> None:
        from unittest.mock import MagicMock
        import json
        response = MagicMock()
        response.status_code = 200
        response.raise_for_status.return_value = None
        with patch.dict(os.environ, {
            "EMAIL_PROVIDER": "resend",
            "RESEND_API_KEY": "re_test_key",
            "EMAIL_FROM_EMAIL": "A30 <no-reply@example.test>",
            "PUBLIC_APP_URL": "https://app.example.test",
            "APP_ENV": "production",
        }, clear=False), patch("app.email.httpx.post", return_value=response) as post:
            send_password_reset_email(recipient="owner@example.test", display_name="Owner", token="T" * 48)
        self.assertEqual(post.call_args.args[0], "https://api.resend.com/emails")
        headers = post.call_args.kwargs["headers"]
        self.assertEqual(headers["Authorization"], "Bearer re_test_key")
        self.assertTrue(headers["Idempotency-Key"])
        payload = post.call_args.kwargs["json"]
        self.assertEqual(payload["to"], ["owner@example.test"])
        self.assertIn("T" * 48, payload["text"])

    def test_resend_error_does_not_expose_provider_response_body(self) -> None:
        import httpx
        request = httpx.Request("POST", "https://api.resend.com/emails")
        response = httpx.Response(401, request=request, text="secret provider detail")
        failure = httpx.HTTPStatusError("Unauthorized", request=request, response=response)
        with patch.dict(os.environ, {
            "EMAIL_PROVIDER": "resend",
            "RESEND_API_KEY": "re_test_key",
            "EMAIL_FROM_EMAIL": "A30 <no-reply@example.test>",
            "PUBLIC_APP_URL": "https://app.example.test",
            "APP_ENV": "production",
        }, clear=False), patch("app.email.httpx.post", side_effect=failure):
            with self.assertRaisesRegex(RuntimeError, "HTTP 401") as error:
                send_password_reset_email(recipient="owner@example.test", display_name="Owner", token="T" * 48)
        self.assertNotIn("secret provider detail", str(error.exception))

    def test_resend_rejects_non_https_public_origin_in_production(self) -> None:
        with patch.dict(os.environ, {
            "EMAIL_PROVIDER": "resend",
            "RESEND_API_KEY": "re_test_key",
            "EMAIL_FROM_EMAIL": "A30 <no-reply@example.test>",
            "PUBLIC_APP_URL": "http://app.example.test",
            "APP_ENV": "production",
        }, clear=False):
            self.assertFalse(is_email_configured())


if __name__ == "__main__":
    unittest.main()
