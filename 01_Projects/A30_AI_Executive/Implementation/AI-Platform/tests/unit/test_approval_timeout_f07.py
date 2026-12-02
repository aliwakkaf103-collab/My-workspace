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
from worker.approval_timeout import expire_pending_approvals  # noqa: E402

class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db(os.environ["DATABASE_URL"])
        cls.conn = get_connection()
        cls.conn.execute("PRAGMA foreign_keys = OFF")
        cls.tid = cls.conn.execute("SELECT id FROM tenants LIMIT 1").fetchone()["id"]

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        os.path.exists(TEST_DB_FILE.name) and os.remove(TEST_DB_FILE.name)

def _task(conn, tid, task_id, status):
    conn.execute(
        "INSERT INTO tasks (id, tenant_id, project_id, created_by, title, status, operation_id, created_at, updated_at)"
        " VALUES (?, ?, 'p', 'u', 't', ?, 'op', '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z')", (task_id, tid, status))


def _appr(conn, tid, aid, task_id, status, expires):
    conn.execute(
        "INSERT INTO approval_requests (id, tenant_id, project_id, task_id, action_type, risk_level, payload_hash, status, expires_at, created_at)"
        " VALUES (?, ?, 'p', ?, 'external_notify', 'high', 'h', ?, ?, '2026-01-01T00:00:00Z')", (aid, tid, task_id, status, expires))


class TestApprovalTimeout(Base):
    def test_expiry(self):
        _task(self.conn, self.tid, "t1", "awaiting_approval")
        _task(self.conn, self.tid, "t2", "awaiting_approval")
        _task(self.conn, self.tid, "t3", "completed")
        _appr(self.conn, self.tid, "a1", "t1", "pending", "2020-01-01T00:00:00Z")
        _appr(self.conn, self.tid, "a2", "t2", "pending", "2999-01-01T00:00:00Z")
        _appr(self.conn, self.tid, "a3", "t3", "pending", "2020-01-01T00:00:00Z")
        _appr(self.conn, self.tid, "a4", None, "approved", "2020-01-01T00:00:00Z")
        out = expire_pending_approvals(self.conn, tenant_id=self.tid)
        self.assertEqual(sorted(out["expired_approvals"]), ["a1", "a3"])
        self.assertEqual(out["expired_tasks"], ["t1"])  # completed task stays completed (illegal transition)
        q = lambda tbl, i: self.conn.execute(f"SELECT status FROM {tbl} WHERE id=?", (i,)).fetchone()["status"]
        self.assertEqual((q("approval_requests", "a2"), q("approval_requests", "a4")), ("pending", "approved"))
        self.assertEqual((q("tasks", "t1"), q("tasks", "t2"), q("tasks", "t3")), ("expired", "awaiting_approval", "completed"))

    def test_second_run_is_noop_and_scoped(self):
        self.assertEqual(expire_pending_approvals(self.conn, tenant_id="nobody"), {"expired_approvals": [], "expired_tasks": []})


if __name__ == "__main__":
    unittest.main()
