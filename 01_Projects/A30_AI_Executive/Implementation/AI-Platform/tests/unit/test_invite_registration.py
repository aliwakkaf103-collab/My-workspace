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
# Lockdown env is pinned in setUpClass and restored in tearDownClass so this
# module does not leak lockdown state into the rest of the suite.

from fastapi.testclient import TestClient  # noqa: E402
from app.db import init_db  # noqa: E402
from app.main import app  # noqa: E402
from app.rate_limit import api_rate_limiter, auth_rate_limiter  # noqa: E402

OWNER_EMAIL = "owner@ai-platform.local"


class TestInviteRegistration(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # Other test modules may flip these at import time; pin them at run time.
        # This class makes many auth calls; do not let them exhaust the shared
        # per-IP buckets for the rest of the suite.
        auth_rate_limiter.reset()
        api_rate_limiter.reset()
        cls._saved_lockdown = os.environ.get("A30_LOCKDOWN")
        cls._saved_allowlist = os.environ.get("A30_LOCKDOWN_ALLOWED_EMAILS")
        os.environ["A30_LOCKDOWN"] = "true"
        os.environ["A30_LOCKDOWN_ALLOWED_EMAILS"] = "owner@ai-platform.local"
        init_db(os.environ["DATABASE_URL"])
        cls.client = TestClient(app)
        res = cls.client.post("/api/v1/auth/session", json={"email": OWNER_EMAIL, "password": "Admin123!"})
        assert res.status_code == 200, res.text
        cls.owner_hdrs = {"Authorization": f"Bearer {res.json()['data']['access_token']}"}

    @classmethod
    def tearDownClass(cls) -> None:
        auth_rate_limiter.reset()
        api_rate_limiter.reset()
        if cls._saved_lockdown is None:
            os.environ.pop("A30_LOCKDOWN", None)
        else:
            os.environ["A30_LOCKDOWN"] = cls._saved_lockdown
        if cls._saved_allowlist is None:
            os.environ.pop("A30_LOCKDOWN_ALLOWED_EMAILS", None)
        else:
            os.environ["A30_LOCKDOWN_ALLOWED_EMAILS"] = cls._saved_allowlist
        if os.path.exists(TEST_DB_FILE.name):
            os.remove(TEST_DB_FILE.name)

    def _register(self, email: str, slug: str, invite: str | None = None):
        payload = {
            "email": email,
            "password": "Strong-Invite-Password-2026!",
            "display_name": "Invited User",
            "tenant_name": "Invited Workspace",
            "tenant_slug": slug,
        }
        if invite:
            payload["invite_code"] = invite
        return self.client.post("/api/v1/auth/register", json=payload)

    def test_01_registration_closed_without_invite(self) -> None:
        res = self._register("stranger@example.test", "stranger-ws")
        self.assertEqual(res.status_code, 403)
        self.assertEqual(res.json()["error"]["code"], "REGISTRATION_CLOSED")

    def test_02_owner_creates_invite_and_guest_registers(self) -> None:
        created = self.client.post(
            "/api/v1/admin/invites", json={"max_uses": 1, "note": "family"}, headers=self.owner_hdrs
        )
        self.assertEqual(created.status_code, 201, created.text)
        code = created.json()["data"]["code"]

        res = self._register("sister@example.test", "sister-ws", invite=code)
        self.assertEqual(res.status_code, 201, res.text)

        # The invited account logs in and calls authed endpoints despite the lockdown.
        login = self.client.post("/api/v1/auth/session", json={"email": "sister@example.test", "password": "Strong-Invite-Password-2026!"})
        self.assertEqual(login.status_code, 200, login.text)
        token = login.json()["data"]["access_token"]
        projects = self.client.get("/api/v1/projects", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(projects.status_code, 200, projects.text)

    def test_03_invite_single_use_enforced(self) -> None:
        created = self.client.post("/api/v1/admin/invites", json={"max_uses": 1}, headers=self.owner_hdrs)
        code = created.json()["data"]["code"]
        first = self._register("guest1@example.test", "guest1-ws", invite=code)
        self.assertEqual(first.status_code, 201, first.text)
        second = self._register("guest2@example.test", "guest2-ws", invite=code)
        self.assertEqual(second.status_code, 403)
        self.assertEqual(second.json()["error"]["code"], "REGISTRATION_CLOSED")

    def test_04_bad_invite_rejected(self) -> None:
        res = self._register("guest3@example.test", "guest3-ws", invite="not-a-real-code")
        self.assertEqual(res.status_code, 403)

    def test_05_revoked_invite_rejected(self) -> None:
        created = self.client.post("/api/v1/admin/invites", json={"max_uses": 5}, headers=self.owner_hdrs)
        data = created.json()["data"]
        revoked = self.client.post(f"/api/v1/admin/invites/{data['id']}/revoke", headers=self.owner_hdrs)
        self.assertEqual(revoked.status_code, 200)
        res = self._register("guest4@example.test", "guest4-ws", invite=data["code"])
        self.assertEqual(res.status_code, 403)

    def test_06_invites_endpoint_is_owner_only(self) -> None:
        # The invited (non-allowlisted) account cannot manage invites.
        login = self.client.post("/api/v1/auth/session", json={"email": "sister@example.test", "password": "Strong-Invite-Password-2026!"})
        hdrs = {"Authorization": f"Bearer {login.json()['data']['access_token']}"}
        res = self.client.get("/api/v1/admin/invites", headers=hdrs)
        self.assertEqual(res.status_code, 403)
        res = self.client.post("/api/v1/admin/invites", json={}, headers=hdrs)
        self.assertEqual(res.status_code, 403)

    def test_07_list_invites_hides_raw_codes(self) -> None:
        res = self.client.get("/api/v1/admin/invites", headers=self.owner_hdrs)
        self.assertEqual(res.status_code, 200)
        items = res.json()["data"]["items"]
        self.assertTrue(items)
        for item in items:
            self.assertNotIn("code", item)
            self.assertNotIn("code_hash", item)


if __name__ == "__main__":
    unittest.main()
