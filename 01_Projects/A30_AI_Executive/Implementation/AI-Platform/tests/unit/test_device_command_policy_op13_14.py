"""Ops 13/14 on top of op 12's queue: command timeouts/expiry + status transitions,
command-kind allowlist, and the approval policy for messages/calls/payments kinds."""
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
_DB_URL = f"sqlite:///{TEST_DB_FILE.name}"

from fastapi.testclient import TestClient  # noqa: E402
from app.db import db_session, init_db  # noqa: E402
from app.main import app  # noqa: E402
from app.rate_limit import api_rate_limiter, auth_rate_limiter  # noqa: E402

_PW = "Strong-DC14-Password-2026!"


def _register(client: TestClient, slug: str) -> dict[str, str]:
    email = f"{slug}@example.test"
    reg = client.post("/api/v1/auth/register", json={"email": email, "password": _PW, "display_name": slug, "tenant_name": f"{slug} WS", "tenant_slug": f"{slug}-ws"})
    assert reg.status_code == 201, reg.text
    login = TestClient(app, raise_server_exceptions=False).post("/api/v1/auth/session", json={"email": email, "password": _PW})
    assert login.status_code == 200, login.text
    return {"Authorization": f"Bearer {login.json()['data']['access_token']}"}


def _force_expire(command_id: str) -> None:
    with db_session() as conn:
        conn.execute("UPDATE device_commands SET expires_at = '2000-01-01T00:00:00Z' WHERE id = ?", (command_id,))


class ApiCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._old = os.environ.get("DATABASE_URL")
        os.environ["DATABASE_URL"] = _DB_URL
        auth_rate_limiter.reset()
        api_rate_limiter.reset()
        init_db(_DB_URL)
        cls.client = TestClient(app, raise_server_exceptions=False)
        # SQLite init_db rebuilds a clean DB per class; PG migrations do not,
        # so slugs must be unique per class to survive a shared PG database.
        tag = cls.__name__.replace("Test", "").lower()
        cls.slug_a = f"polalpha-{tag}"
        cls.a = _register(cls.client, cls.slug_a)
        cls.b = _register(cls.client, f"polbeta-{tag}")

    @classmethod
    def tearDownClass(cls) -> None:
        auth_rate_limiter.reset()
        api_rate_limiter.reset()
        if cls._old is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = cls._old
        if os.path.exists(TEST_DB_FILE.name):
            os.remove(TEST_DB_FILE.name)

    def setUp(self) -> None:
        auth_rate_limiter.reset()
        # Fresh device + paired device token per test: no queue state leaks between tests.
        self.device_id = self._device()
        self.device_hdrs = {"Authorization": f"Bearer {self._pair(self.device_id)}"}

    def req(self, method, path, hdrs=None, **kw):
        return TestClient(app, raise_server_exceptions=False).request(method, path, headers=hdrs if hdrs is not None else self.a, **kw)

    def _device(self) -> str:
        r = self.req("POST", "/api/v1/devices/enroll", json={"platform": "android", "device_name": "A30"})
        self.assertEqual(r.status_code, 201, r.text)
        return r.json()["data"]["id"]

    def _pair(self, device_id: str) -> str:
        code = self.req("POST", f"/api/v1/devices/{device_id}/pairing-code").json()["data"]["code"]
        r = self.req("POST", "/api/v1/devices/pair", hdrs={}, json={"tenant_slug": f"{self.slug_a}-ws", "code": code})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()["data"]["device_token"]

    def _queue(self, kind: str = "device.ping", hdrs=None, **over):
        body = {"kind": kind, "payload": {}}
        body.update(over)
        return self.req("POST", f"/api/v1/devices/{self.device_id}/commands", hdrs=hdrs, json=body)

    def _poll(self):
        return self.req("GET", "/api/v1/device/commands", hdrs=self.device_hdrs)

    def _result(self, command_id: str, **body):
        body.setdefault("status", "done")
        return self.req("POST", f"/api/v1/device/commands/{command_id}/result", hdrs=self.device_hdrs, json=body)

    def _decide(self, command_id: str, decision: str, hdrs=None):
        return self.req("POST", f"/api/v1/device-commands/{command_id}/decision", hdrs=hdrs, json={"decision": decision, "reason": decision})

    def test_phone_action_kinds_allowlisted_and_validated(self):
        kinds = {i["kind"]: i for i in self.req("GET", "/api/v1/device-commands/allowlist").json()["data"]["items"]}
        for k in ("device.open_app", "device.notify", "device.torch"):
            self.assertIn(k, kinds)
        ok = self._queue("device.open_app", payload={"package": "com.whatsapp"})
        self.assertEqual(ok.status_code, 201 if ok.status_code == 201 else 200, ok.text)
        self.assertEqual(ok.json()["data"]["status"], "queued")
        self.assertEqual(self._queue("device.open_app", payload={"package": "not a package"}).status_code, 422)
        self.assertEqual(self._queue("device.open_app", payload={}).status_code, 422)
        self.assertEqual(self._queue("device.notify", payload={"title": "t", "text": "hi"}).json()["data"]["status"], "queued")
        self.assertEqual(self._queue("device.notify", payload={"text": "x" * 301}).status_code, 422)
        self.assertEqual(self._queue("device.notify", payload={"title": "x" * 81, "text": "hi"}).status_code, 422)
        self.assertEqual(self._queue("device.torch", payload={"on": True}).json()["data"]["status"], "queued")
        self.assertEqual(self._queue("device.torch", payload={"on": "yes"}).status_code, 422)
        self.assertEqual(self._queue("messages.send", payload={}).json()["data"]["status"], "pending_approval")

    def _get(self, command_id: str) -> dict:
        items = self.req("GET", f"/api/v1/devices/{self.device_id}/commands").json()["data"]["items"]
        return next(i for i in items if i["id"] == command_id)

    def _set_role(self, role: str) -> None:
        me = self.req("GET", "/api/v1/me").json()["data"]
        uid, tid = me["user"]["id"], me["active_tenant_id"]
        with db_session(tenant_id=tid) as conn:  # RLS on PG filters the UPDATE without tenant context
            conn.set_user_context(uid)
            conn.execute("UPDATE tenant_memberships SET role = ? WHERE user_id = ? AND tenant_id = ?", (role, uid, tid))


class TestTimeoutsAndTransitions(ApiCase):
    """Op 13 on top of op 12: timeouts/expiry and status transitions."""

    def test_widened_phone_actions_allowlisted_low_risk_and_not_gated(self):
        kinds = {i["kind"]: i for i in self.req("GET", "/api/v1/device-commands/allowlist").json()["data"]["items"]}
        for k in ("device.vibrate", "device.clipboard_set", "device.open_url", "device.ring"):
            self.assertEqual(kinds[k]["risk"], "low", k)
            self.assertFalse(kinds[k]["requires_approval"], k)

    def test_vibrate_clipboard_url_ring_payloads_validated(self):
        queued = lambda kind, payload: self._queue(kind, payload=payload).json()["data"]["status"]  # noqa: E731
        self.assertEqual(queued("device.vibrate", {"ms": 2000}), "queued")
        for bad in ({}, {"ms": 0}, {"ms": 2001}, {"ms": -5}, {"ms": "500"}, {"ms": True}, {"ms": 1.5}):
            self.assertEqual(self._queue("device.vibrate", payload=bad).status_code, 422, bad)
        self.assertEqual(queued("device.clipboard_set", {"text": "x" * 300}), "queued")
        for bad in ({}, {"text": ""}, {"text": "   "}, {"text": "x" * 301}, {"text": 5}):
            self.assertEqual(self._queue("device.clipboard_set", payload=bad).status_code, 422, bad)
        self.assertEqual(queued("device.open_url", {"url": "https://example.com/path?q=1"}), "queued")
        for bad in (
            {}, {"url": ""}, {"url": "http://example.com"}, {"url": "javascript:alert(1)"}, {"url": "intent://x#Intent;end"},
            {"url": "file:///sdcard/x"}, {"url": "content://x/y"}, {"url": "https://u:p@example.com"}, {"url": "https://"},
            {"url": "example.com"}, {"url": "https://exa mple.com"}, {"url": "https://example.com:notaport"},
            {"url": "https://" + "a" * 2000}, {"url": 5},
        ):
            self.assertEqual(self._queue("device.open_url", payload=bad).status_code, 422, bad)
        self.assertEqual(queued("device.ring", {}), "queued")
        self.assertEqual(queued("device.ring", {"seconds": 20}), "queued")
        for bad in ({"seconds": 0}, {"seconds": 21}, {"seconds": "5"}, {"seconds": True}, {"seconds": 2.5}):
            self.assertEqual(self._queue("device.ring", payload=bad).status_code, 422, bad)

    def test_calls_messages_payments_still_gated_or_unknown(self):
        self.assertEqual(self._queue("calls.place", payload={"number": "1"}).json()["data"]["status"], "pending_approval")
        self.assertEqual(self._queue("messages.send", payload={"to": "x"}).json()["data"]["status"], "pending_approval")
        self.assertEqual(self._queue("payments.initiate", payload={}).json()["data"]["status"], "pending_approval")
        self.assertEqual(self._queue("device.dial", payload={}).status_code, 400)
        from app.device_command_policy import COMMAND_ALLOWLIST, command_requires_approval
        for k in COMMAND_ALLOWLIST:
            if k.startswith(("messages.", "calls.", "payments.")):
                self.assertTrue(command_requires_approval(k))

    def test_queue_sets_expiry_and_poll_delivers_then_result_completes(self) -> None:
        r = self._queue(timeout_seconds=300)
        self.assertEqual(r.status_code, 201, r.text)
        cmd = r.json()["data"]
        self.assertEqual(cmd["status"], "queued")
        self.assertTrue(cmd["expires_at"])
        items = self._poll().json()["data"]["items"]
        self.assertEqual([i["id"] for i in items], [cmd["id"]])
        self.assertEqual(items[0]["status"], "delivered")
        done = self._result(cmd["id"], result={"pong": True})
        self.assertEqual(done.status_code, 200, done.text)
        row = self._get(cmd["id"])
        self.assertEqual(row["status"], "done")
        self.assertEqual(row["result"], {"pong": True})
        self.assertTrue(row["completed_at"])

    def test_queued_command_expires_before_pickup(self) -> None:
        cmd_id = self._queue().json()["data"]["id"]
        _force_expire(cmd_id)
        self.assertEqual(self._poll().json()["data"]["items"], [])
        self.assertEqual(self._get(cmd_id)["status"], "expired")

    def test_delivered_command_expires_without_result(self) -> None:
        cmd_id = self._queue().json()["data"]["id"]
        self._poll()
        _force_expire(cmd_id)
        r = self._result(cmd_id)
        self.assertEqual(r.status_code, 409, r.text)
        self.assertEqual(self._get(cmd_id)["status"], "expired")

    def test_expired_command_cannot_be_decided(self) -> None:
        cmd_id = self._queue(command="messages.send").json()["data"]["id"]
        self._decide(cmd_id, "approved")
        _force_expire(cmd_id)
        self.assertEqual(self._decide(cmd_id, "approved").status_code, 409)

    def test_done_is_terminal(self) -> None:
        cmd_id = self._queue().json()["data"]["id"]
        self._poll()
        self._result(cmd_id)
        self.assertEqual(self._result(cmd_id).status_code, 404)


class TestAllowlistAndApproval(ApiCase):
    """Op 14: kind allowlist + per-command approval for messages/calls/payments."""

    def test_allowlist_endpoint_marks_sensitive_kinds(self) -> None:
        r = self.req("GET", "/api/v1/device-commands/allowlist")
        self.assertEqual(r.status_code, 200, r.text)
        items = {i["kind"]: i for i in r.json()["data"]["items"]}
        self.assertIn("device.ping", items)
        for name, item in items.items():
            if name.startswith(("messages.", "calls.", "payments.", "device.ui_")):
                self.assertTrue(item["requires_approval"], name)
                self.assertEqual(item["risk"], "sensitive", name)
            else:
                self.assertFalse(item["requires_approval"], name)

    def test_unknown_kind_rejected(self) -> None:
        r = self._queue(kind="device.wipe")
        self.assertEqual(r.status_code, 400, r.text)
        self.assertEqual(r.json()["error"]["code"], "COMMAND_NOT_ALLOWED")

    def test_sensitive_kinds_need_approval(self) -> None:
        for kind in ("messages.send", "calls.place", "payments.initiate"):
            r = self._queue(kind=kind)
            self.assertEqual(r.status_code, 201, r.text)
            self.assertEqual(r.json()["data"]["status"], "pending_approval", kind)

    def test_pending_approval_is_invisible_to_device_until_approved(self) -> None:
        cmd_id = self._queue(kind="messages.send", payload={"to": "+100", "text": "hi"}).json()["data"]["id"]
        self.assertEqual(self._poll().json()["data"]["items"], [])
        r = self._decide(cmd_id, "approved")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["data"]["status"], "queued")
        items = self._poll().json()["data"]["items"]
        self.assertEqual([i["id"] for i in items], [cmd_id])
        self.assertEqual(self._result(cmd_id, result={"sent": True}).json()["data"]["status"], "done")

    def test_rejected_command_never_reaches_device(self) -> None:
        cmd_id = self._queue(kind="calls.place", payload={"to": "+100"}).json()["data"]["id"]
        r = self._decide(cmd_id, "rejected")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["data"]["status"], "rejected")
        self.assertEqual(self._poll().json()["data"]["items"], [])
        self.assertEqual(self._get(cmd_id)["status"], "rejected")

    def test_decision_on_non_pending_is_conflict(self) -> None:
        cmd_id = self._queue().json()["data"]["id"]
        self.assertEqual(self._decide(cmd_id, "approved").status_code, 409)

    def test_member_cannot_decide_but_owner_can_after(self) -> None:
        cmd_id = self._queue(kind="messages.send").json()["data"]["id"]
        self._set_role("member")
        try:
            # A member can still queue (device:write) but not decide (approval:decide).
            self.assertEqual(self._queue().status_code, 201)
            self.assertEqual(self._decide(cmd_id, "approved").status_code, 403)
        finally:
            self._set_role("owner")
        self.assertEqual(self._decide(cmd_id, "approved").status_code, 200)

    def test_reviewer_cannot_queue(self) -> None:
        self._set_role("reviewer")
        try:
            self.assertEqual(self._queue().status_code, 403)
        finally:
            self._set_role("owner")

    def test_other_tenant_cannot_decide(self) -> None:
        cmd_id = self._queue(kind="messages.send").json()["data"]["id"]
        self.assertEqual(self._decide(cmd_id, "approved", hdrs=self.b).status_code, 404)



class ImplementedFlagTest(unittest.TestCase):
    """Audit item 6: the server allowlist marks which kinds the phone actually runs."""

    def test_every_entry_has_an_implemented_flag_and_yes_set_matches_the_phone(self) -> None:
        import re

        from app.device_command_policy import COMMAND_ALLOWLIST

        self.assertEqual(len(COMMAND_ALLOWLIST), 22)
        yes = {k for k, meta in COMMAND_ALLOWLIST.items() if meta.get("implemented") == "yes"}
        no = {k for k, meta in COMMAND_ALLOWLIST.items() if meta.get("implemented") == "no"}
        self.assertEqual(yes | no, set(COMMAND_ALLOWLIST))
        expected = {
            "device.open_app", "device.notify", "device.torch", "device.vibrate",
            "device.clipboard_set", "device.open_url", "device.ring",
            "device.ui_read", "device.ui_tap", "device.ui_type", "device.ui_key", "device.ui_scroll",
        }
        self.assertEqual(yes, expected)
        # Drift pin: the yes-set must equal the Android DeviceKinds.SUPPORTED set.
        models = (ROOT_DIR / "apps/android/app/src/main/java/com/a30/executive/phonecontrol/Models.kt").read_text()
        phone = set(re.findall(r'const val \w+ = "(device\.[a-z_]+)"', models))
        self.assertEqual(phone, expected)  # the parse must find exactly the 12 kinds
        self.assertEqual(yes, phone)

    def test_allowlist_endpoint_exposes_the_flag(self) -> None:
        # Same setup as ApiCase: force this file's DB (an earlier suite's engine
        # may still be bound) and reset limiters other suites may have tripped.
        os.environ["DATABASE_URL"] = _DB_URL
        auth_rate_limiter.reset()
        api_rate_limiter.reset()
        init_db(_DB_URL)
        client = TestClient(app, raise_server_exceptions=False)
        h = _register(client, "polimplflag-x7q")
        r = client.get("/api/v1/device-commands/allowlist", headers=h)
        self.assertEqual(r.status_code, 200, r.text)
        items = {i["kind"]: i for i in r.json()["data"]["items"]}
        self.assertTrue(items["device.ring"]["implemented"])
        self.assertFalse(items["messages.send"]["implemented"])
        self.assertFalse(items["payments.initiate"]["implemented"])


if __name__ == "__main__":
    unittest.main()
