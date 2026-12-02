"""Regression test: posting a conversation message makes A30 answer.

Found 2026-12-02: Ali sent two chat messages in the live app and got no
reply — post_message only stored the user message; no code path generated
an assistant reply. The endpoint now generates and stores A30's reply in
the same request, so the client's reload-after-send shows it.
"""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
for pkg in ("apps/api", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    p = str(ROOT_DIR / pkg)
    if p not in sys.path:
        sys.path.insert(0, p)

TEST_DB_FILE = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
TEST_DB_FILE.close()
_TEST_DB_URL = f"sqlite:///{TEST_DB_FILE.name}"

from fastapi.testclient import TestClient  # noqa: E402
from app.db import init_db  # noqa: E402
from app.main import app  # noqa: E402
from app.rate_limit import auth_rate_limiter  # noqa: E402


class TestChatReply(unittest.TestCase):
    # The whole suite runs in one process against one IP, and auth endpoints
    # share a 20-requests/minute window. Use a single register+login for both
    # tests and hand a clean window back to sibling modules afterwards.
    @classmethod
    def setUpClass(cls) -> None:
        # DATABASE_URL is read dynamically per connection, so scope the
        # override to this test class and restore it afterwards; mutating
        # the shared env at import time breaks sibling test modules.
        cls._old_db_url = os.environ.get("DATABASE_URL")
        os.environ["DATABASE_URL"] = _TEST_DB_URL
        init_db(_TEST_DB_URL)
        cls.client = TestClient(app)
        auth_rate_limiter.reset()
        slug = "chat-reply"
        reg = cls.client.post(
            "/api/v1/auth/register",
            json={
                "email": f"{slug}@example.test",
                "password": "Strong-Chat-Password-2026!",
                "display_name": "Chat",
                "tenant_name": "Chat WS",
                "tenant_slug": slug,
            },
        )
        assert reg.status_code == 201, reg.text
        login = cls.client.post("/api/v1/auth/session", json={"email": f"{slug}@example.test", "password": "Strong-Chat-Password-2026!"})
        assert login.status_code == 200, login.text
        cls.headers = {"Authorization": f"Bearer {login.json()['data']['access_token']}"}

    @classmethod
    def tearDownClass(cls) -> None:
        auth_rate_limiter.reset()
        if cls._old_db_url is not None:
            os.environ["DATABASE_URL"] = cls._old_db_url
        else:
            os.environ.pop("DATABASE_URL", None)
        if os.path.exists(TEST_DB_FILE.name):
            os.remove(TEST_DB_FILE.name)

    def _new_conversation(self) -> str:
        c = self.client
        projects = c.get("/api/v1/projects", headers=self.headers).json()["data"]["items"]
        self.assertTrue(projects)
        conv = c.post("/api/v1/conversations", json={"project_id": projects[0]["id"], "title": "t"}, headers=self.headers)
        self.assertEqual(conv.status_code, 201, conv.text)
        return conv.json()["data"]["id"]

    def test_post_message_generates_assistant_reply(self) -> None:
        c = self.client
        conv_id = self._new_conversation()
        posted = c.post(f"/api/v1/conversations/{conv_id}/messages", json={"content": "كيفك"}, headers=self.headers)
        self.assertEqual(posted.status_code, 202, posted.text)
        data = posted.json()["data"]
        self.assertEqual(data["reply_status"], "sent")
        self.assertTrue(data["reply_content"])

        msgs = c.get(f"/api/v1/conversations/{conv_id}/messages", headers=self.headers).json()["data"]["items"]
        senders = [m["sender_type"] for m in msgs]
        self.assertEqual(senders, ["user", "agent"])

    def test_reply_failure_still_accepts_user_message(self) -> None:
        import app.main as main_module

        c = self.client
        conv_id = self._new_conversation()
        original = main_module._generate_chat_reply
        main_module._generate_chat_reply = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("provider down"))
        try:
            posted = c.post(f"/api/v1/conversations/{conv_id}/messages", json={"content": "مين انت"}, headers=self.headers)
        finally:
            main_module._generate_chat_reply = original
        self.assertEqual(posted.status_code, 202, posted.text)
        self.assertEqual(posted.json()["data"]["reply_status"], "unavailable")
        msgs = c.get(f"/api/v1/conversations/{conv_id}/messages", headers=self.headers).json()["data"]["items"]
        self.assertEqual([m["sender_type"] for m in msgs], ["user"])


    def test_secret_like_message_is_rejected_before_storage_or_model_call(self) -> None:
        import app.main as main_module

        c = self.client
        conv_id = self._new_conversation()
        original = main_module._generate_chat_reply
        called = False

        def should_not_run(*args, **kwargs):
            nonlocal called
            called = True
            raise AssertionError("secret-like content must be rejected before provider invocation")

        main_module._generate_chat_reply = should_not_run
        try:
            posted = c.post(
                f"/api/v1/conversations/{conv_id}/messages",
                json={"content": "password=not-a-real-secret"},
                headers=self.headers,
            )
        finally:
            main_module._generate_chat_reply = original

        self.assertEqual(posted.status_code, 400, posted.text)
        self.assertFalse(called)
        messages = c.get(
            f"/api/v1/conversations/{conv_id}/messages",
            headers=self.headers,
        ).json()["data"]["items"]
        self.assertEqual(messages, [])


    def test_legacy_credential_pattern_in_history_blocks_provider_forwarding(self) -> None:
        import app.main as main_module
        from app.db import db_session
        from uuid import uuid4

        c = self.client
        conv_id = self._new_conversation()
        with db_session() as conn:
            conversation = conn.execute(
                "SELECT tenant_id FROM conversations WHERE id = ?",
                (conv_id,),
            ).fetchone()
            tenant_id = str(conversation["tenant_id"])
            max_seq = conn.execute(
                "SELECT COALESCE(MAX(sequence_no), 0) AS max_seq FROM messages WHERE conversation_id = ?",
                (conv_id,),
            ).fetchone()["max_seq"]
            conn.execute(
                """
                INSERT INTO messages
                    (id, tenant_id, conversation_id, sequence_no, sender_type, sender_id, content, attachments, created_at)
                VALUES (?, ?, ?, ?, 'agent', NULL, ?, '[]', ?)
                """,
                (
                    str(uuid4()),
                    tenant_id,
                    conv_id,
                    int(max_seq) + 1,
                    "password=legacy-not-a-real-secret",
                    "2026-12-02T00:00:00Z",
                ),
            )

        original = main_module._get_chat_router
        called = False

        class Router:
            def generate_with_fallback(self, **kwargs):
                nonlocal called
                called = True
                raise AssertionError("credential-like history must not reach a model provider")

        main_module._get_chat_router = lambda: Router()
        try:
            posted = c.post(
                f"/api/v1/conversations/{conv_id}/messages",
                json={"content": "hello"},
                headers=self.headers,
            )
        finally:
            main_module._get_chat_router = original

        self.assertEqual(posted.status_code, 202, posted.text)
        self.assertEqual(posted.json()["data"]["reply_status"], "unavailable")
        self.assertFalse(called)
        messages = c.get(
            f"/api/v1/conversations/{conv_id}/messages",
            headers=self.headers,
        ).json()["data"]["items"]
        self.assertEqual([m["sender_type"] for m in messages], ["agent", "user"])


if __name__ == "__main__":
    unittest.main()
