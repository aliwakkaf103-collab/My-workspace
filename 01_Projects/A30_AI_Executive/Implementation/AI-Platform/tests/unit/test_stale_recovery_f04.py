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
from datetime import datetime, timezone  # noqa: E402
from domain import AgentState, validate_agent_transition  # noqa: E402
from worker.stale_recovery import apply_recovery, plan_recovery  # noqa: E402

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

def _agent(conn, tid, aid, state, hb):
    conn.execute(
        "INSERT INTO agent_instances (id, tenant_id, project_id, definition_id, definition_version, state, last_heartbeat_at, operation_id, created_at, updated_at)"
        " VALUES (?, ?, 'p', 'd', 1, ?, ?, 'op', '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z')", (aid, tid, state, hb))


NOW = datetime(2026, 6, 1, 12, 0, 0, tzinfo=timezone.utc)


class TestRecovery(Base):
    def test_plan_and_apply(self):
        _agent(self.conn, self.tid, "s1", "running", "2026-06-01T11:55:00Z")
        _agent(self.conn, self.tid, "s2", "running", "2026-06-01T11:59:50Z")
        _agent(self.conn, self.tid, "s3", "degraded", "2026-06-01T11:00:00Z")
        _agent(self.conn, self.tid, "s4", "degraded", "2026-06-01T11:58:00Z")
        plan = {m["id"]: m["to"] for m in plan_recovery(self.conn, tenant_id=self.tid, now=NOW)}
        self.assertEqual(plan, {"s1": "degraded", "s3": "stopping"})
        apply_recovery(self.conn, tenant_id=self.tid, now=NOW)
        st = lambda i: self.conn.execute("SELECT state FROM agent_instances WHERE id=?", (i,)).fetchone()["state"]
        self.assertEqual((st("s1"), st("s2"), st("s3"), st("s4")), ("degraded", "running", "stopping", "degraded"))
        self.assertEqual(apply_recovery(self.conn, tenant_id=self.tid, now=NOW), [])  # idempotent on re-run for s1; s3 now stopping

    def test_all_planned_moves_are_legal_transitions(self):
        self.assertTrue(validate_agent_transition(AgentState.RUNNING, AgentState.DEGRADED))
        self.assertTrue(validate_agent_transition(AgentState.DEGRADED, AgentState.STOPPING))


if __name__ == "__main__":
    unittest.main()
