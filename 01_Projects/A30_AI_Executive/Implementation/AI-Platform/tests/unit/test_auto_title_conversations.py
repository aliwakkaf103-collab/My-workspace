"""Auto-titles for conversations: default-only overwrite guard, Arabic/3-word cleanup, error fallback, API flow."""
from __future__ import annotations

import os
import sqlite3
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
from app.auto_title import clean_title, is_default_title, maybe_autotitle  # noqa: E402
from app.db import init_db  # noqa: E402
from app.main import app  # noqa: E402
from app.rate_limit import auth_rate_limiter  # noqa: E402


class TestCleanTitle(unittest.TestCase):
    def test_arabic_title_kept_and_trimmed(self) -> None:
        self.assertEqual(clean_title("خطة التسويق الشهرية الجديدة للمنتج"), "خطة التسويق الشهرية")

    def test_quotes_period_and_prefix_removed(self) -> None:
        self.assertEqual(clean_title('"Budget review."'), "Budget review")
        self.assertEqual(clean_title("«ميزانية المشروع».\nشرح زائد"), "ميزانية المشروع")
        self.assertEqual(clean_title("Title: **Trip planning**"), "Trip planning")
        self.assertEqual(clean_title("عنوان المحادثة؟"), "عنوان المحادثة")

    def test_empty_garbage_returns_empty(self) -> None:
        for raw in ("", "   ", '""', "...", None):
            self.assertEqual(clean_title(raw), "")

    def test_default_detection(self) -> None:
        self.assertTrue(is_default_title(""))
        self.assertTrue(is_default_title(" محادثة جديدة "))
        self.assertFalse(is_default_title("خطتي"))


class _Conn:
    """Tiny sqlite adapter with the row-dict access the app's connection exposes."""

    def __init__(self, title: str, user_messages: int = 1) -> None:
        self.c = sqlite3.connect(":memory:")
        self.c.row_factory = sqlite3.Row
        self.c.execute("CREATE TABLE conversations (id TEXT, tenant_id TEXT, title TEXT, updated_at TEXT)")
        self.c.execute("CREATE TABLE messages (tenant_id TEXT, conversation_id TEXT, sender_type TEXT)")
        self.c.execute("INSERT INTO conversations VALUES ('c1','t1',?,'x')", (title,))
        for _ in range(user_messages):
            self.c.execute("INSERT INTO messages VALUES ('t1','c1','user')")
        self.c.execute("INSERT INTO messages VALUES ('t1','c1','agent')")

    def execute(self, sql, params=()):
        return self.c.execute(sql, params)

    def title(self) -> str:
        return self.c.execute("SELECT title FROM conversations").fetchone()["title"]


class TestMaybeAutotitle(unittest.TestCase):
    def test_default_title_is_replaced_with_arabic_title(self) -> None:
        conn = _Conn("محادثة جديدة")
        got = maybe_autotitle(conn, "t1", "c1", "ابغى خطة تسويق", "تمام", lambda _m: "«خطة التسويق».")
        self.assertEqual(got, "خطة التسويق")
        self.assertEqual(conn.title(), "خطة التسويق")

    def test_user_title_is_never_overwritten(self) -> None:
        conn = _Conn("اجتماع الأحد")
        called = []
        got = maybe_autotitle(conn, "t1", "c1", "a", "b", lambda m: called.append(m) or "عنوان آخر")
        self.assertIsNone(got)
        self.assertEqual(conn.title(), "اجتماع الأحد")
        self.assertEqual(called, [])  # no model call is spent either

    def test_manual_rename_during_generation_wins(self) -> None:
        conn = _Conn("")

        def gen(_m):
            conn.execute("UPDATE conversations SET title = 'يدوي'")
            return "عنوان آلي"

        self.assertIsNone(maybe_autotitle(conn, "t1", "c1", "a", "b", gen))
        self.assertEqual(conn.title(), "يدوي")

    def test_provider_error_keeps_default_and_does_not_raise(self) -> None:
        conn = _Conn("محادثة جديدة")

        def boom(_m):
            raise RuntimeError("provider down")

        self.assertIsNone(maybe_autotitle(conn, "t1", "c1", "a", "b", boom))
        self.assertEqual(conn.title(), "محادثة جديدة")

    def test_empty_model_output_keeps_default(self) -> None:
        conn = _Conn("")
        self.assertIsNone(maybe_autotitle(conn, "t1", "c1", "a", "b", lambda _m: '""'))
        self.assertEqual(conn.title(), "")

    def test_only_first_exchange_is_attempted(self) -> None:
        conn = _Conn("محادثة جديدة", user_messages=2)
        called = []
        self.assertIsNone(maybe_autotitle(conn, "t1", "c1", "a", "b", lambda m: called.append(1) or "عنوان"))
        self.assertEqual(called, [])


class TestAutoTitleApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._old_db_url = os.environ.get("DATABASE_URL")
        os.environ["DATABASE_URL"] = _TEST_DB_URL
        init_db(_TEST_DB_URL)
        cls.client = TestClient(app)
        auth_rate_limiter.reset()
        slug = "auto-title"
        reg = cls.client.post(
            "/api/v1/auth/register",
            json={"email": f"{slug}@example.test", "password": "Strong-Chat-Password-2026!", "display_name": "T", "tenant_name": "T WS", "tenant_slug": slug},
        )
        assert reg.status_code == 201, reg.text
        login = cls.client.post("/api/v1/auth/session", json={"email": f"{slug}@example.test", "password": "Strong-Chat-Password-2026!"})
        assert login.status_code == 200, login.text
        cls.headers = {"Authorization": f"Bearer {login.json()['data']['access_token']}"}
        cls.project_id = cls.client.get("/api/v1/projects", headers=cls.headers).json()["data"]["items"][0]["id"]

    @classmethod
    def tearDownClass(cls) -> None:
        auth_rate_limiter.reset()
        if cls._old_db_url is not None:
            os.environ["DATABASE_URL"] = cls._old_db_url
        else:
            os.environ.pop("DATABASE_URL", None)
        if os.path.exists(TEST_DB_FILE.name):
            os.remove(TEST_DB_FILE.name)

    def _create(self, **extra) -> dict:
        r = self.client.post("/api/v1/conversations", json={"project_id": self.project_id, **extra}, headers=self.headers)
        self.assertEqual(r.status_code, 201, r.text)
        return r.json()["data"]

    def _titles(self) -> dict:
        items = self.client.get("/api/v1/conversations", headers=self.headers).json()["data"]["items"]
        return {i["id"]: i["title"] for i in items}

    def _send(self, conv_id: str, text: str, title_fn):
        import app.main as m

        orig_title, orig_reply = m._generate_title_text, m._generate_chat_reply
        m._generate_title_text = title_fn
        m._generate_chat_reply = lambda *a, **k: ("رد تجريبي", [])
        try:
            return self.client.post(f"/api/v1/conversations/{conv_id}/messages", json={"content": text}, headers=self.headers)
        finally:
            m._generate_title_text, m._generate_chat_reply = orig_title, orig_reply

    def test_create_without_title_uses_default_then_first_exchange_names_it(self) -> None:
        conv = self._create()
        self.assertEqual(conv["title"], "محادثة جديدة")
        posted = self._send(conv["id"], "ساعدني بخطة السفر لإسطنبول", lambda _p: "رحلة إسطنبول")
        self.assertEqual(posted.status_code, 202, posted.text)
        self.assertEqual(posted.json()["data"]["conversation_title"], "رحلة إسطنبول")
        self.assertEqual(self._titles()[conv["id"]], "رحلة إسطنبول")

    def test_typed_title_is_kept(self) -> None:
        conv = self._create(title="عنواني")
        posted = self._send(conv["id"], "مرحبا", lambda _p: "عنوان آلي")
        self.assertNotIn("conversation_title", posted.json()["data"])
        self.assertEqual(self._titles()[conv["id"]], "عنواني")

    def test_title_error_does_not_break_message(self) -> None:
        conv = self._create()

        def boom(_p):
            raise RuntimeError("down")

        posted = self._send(conv["id"], "مرحبا", boom)
        self.assertEqual(posted.status_code, 202)
        self.assertEqual(posted.json()["data"]["reply_status"], "sent")
        self.assertEqual(self._titles()[conv["id"]], "محادثة جديدة")
        # second exchange does not retry
        calls = []
        self._send(conv["id"], "سؤال ثاني", lambda _p: calls.append(1) or "عنوان")
        self.assertEqual(calls, [])
        self.assertEqual(self._titles()[conv["id"]], "محادثة جديدة")

    def test_manual_rename(self) -> None:
        conv = self._create()
        r = self.client.patch(f"/api/v1/conversations/{conv['id']}", json={"title": "  اسمي  "}, headers=self.headers)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._titles()[conv["id"]], "اسمي")
        self.assertEqual(self.client.patch("/api/v1/conversations/nope", json={"title": "x"}, headers=self.headers).status_code, 404)
        self.assertEqual(self.client.patch(f"/api/v1/conversations/{conv['id']}", json={"title": "   "}, headers=self.headers).status_code, 400)
        # a renamed conversation is not auto-titled afterwards
        self._send(conv["id"], "hello", lambda _p: "Auto")
        self.assertEqual(self._titles()[conv["id"]], "اسمي")


if __name__ == "__main__":
    unittest.main()
