from __future__ import annotations

import asyncio
from contextlib import contextmanager
import json
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
from uuid import uuid4

ROOT_DIR = Path(__file__).resolve().parents[2]
for pkg in ("apps/api", "apps/worker", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    p = str(ROOT_DIR / pkg)
    if p not in sys.path:
        sys.path.insert(0, p)

TEST_DB_FILE = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
TEST_DB_FILE.close()
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_FILE.name}"
os.environ["APP_ENV"] = "development"

from app.db import db_session, init_db  # noqa: E402
from app.helpers import acknowledge_outbox_event, enqueue_outbox_event, utc_now  # noqa: E402
from providers import ToolGateway, ToolResult  # noqa: E402
from worker.event_bus import NatsJetStreamEventBus  # noqa: E402
from worker.main import _claim_task_ids, _handle_outbox_domain_event, check_stale_agent_heartbeats, consume_outbox_message, dead_letter_outbox_message, dispatch_outbox_events, process_pending_tasks, reclaim_expired_locks, run_forever  # noqa: E402
from worker.queue import RedisTaskQueue  # noqa: E402


class _FakeRedis:
    def __init__(self, *, alive: bool = True) -> None:
        self.alive = alive
        self.kv: dict[str, str] = {}
        self.zsets: dict[str, dict[str, float]] = {}
        self.sets: dict[str, set[str]] = {}
        self.lists: dict[str, list[str]] = {}
        self.streams: dict[str, list[dict[str, str]]] = {}

    def ping(self) -> bool:
        if not self.alive:
            raise ConnectionError("redis down")
        return True

    def set(self, k: str, v: str, nx: bool = False, ex: int | None = None) -> bool:
        if nx and k in self.kv:
            return False
        self.kv[k] = v
        return True

    def zadd(self, k: str, mapping: dict[str, float]) -> None:
        self.zsets.setdefault(k, {}).update(mapping)

    def sadd(self, k: str, v: str) -> None:
        self.sets.setdefault(k, set()).add(v)

    def zpopmin(self, k: str, count: int = 1):
        z = self.zsets.get(k, {})
        if not z:
            return []
        min_item = min(z.items(), key=lambda x: x[1])
        del z[min_item[0]]
        return [min_item]

    def delete(self, k: str) -> None:
        self.kv.pop(k, None)

    def rpush(self, k: str, v: str) -> None:
        self.lists.setdefault(k, []).append(v)

    def xadd(self, k: str, fields: dict[str, str], **kwargs) -> str:
        if not self.alive:
            raise ConnectionError("redis down")
        self.streams.setdefault(k, []).append(fields)
        return f"{len(self.streams[k])}-0"


class _FakeEventBus:
    def __init__(self, *, alive: bool = True) -> None:
        self.connected = alive
        self.events: list[dict[str, str]] = []

    async def publish_event(self, *, tenant_id: str, event_id: str, event_type: str, payload_json: str) -> str:
        if not self.connected:
            raise ConnectionError("NATS unavailable")
        self.events.append({
            "tenant_id": tenant_id,
            "event_id": event_id,
            "event_type": event_type,
            "payload": payload_json,
        })
        return f"A30_EVENTS:{len(self.events)}"




class TestWorkerConcurrencyAndResilienceP2(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        init_db(os.environ["DATABASE_URL"])
        with db_session() as conn:
            row = conn.execute("SELECT tenant_id, id, owner_id FROM projects LIMIT 1").fetchone()
            cls.tenant_id = str(row["tenant_id"])
            cls.project_id = str(row["id"])
            cls.user_id = str(row["owner_id"])

    @classmethod
    def tearDownClass(cls) -> None:
        if os.path.exists(TEST_DB_FILE.name):
            os.remove(TEST_DB_FILE.name)

    def _insert_task(self, *, title: str, status: str = "pending", deadline_at: str | None = None, plan_json: dict | None = None) -> str:
        tid = str(uuid4())
        with db_session() as conn:
            conn.execute(
                """
                INSERT INTO tasks (id, tenant_id, project_id, created_by, title, task_type, priority, status, input, plan_json, operation_id, deadline_at, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, 'research', 2, ?, '{"risk_level":"low","autonomy_level":2}', ?, ?, ?, '2026-11-23T00:00:00Z', '2026-11-23T00:00:00Z')
                """,
                (tid, self.tenant_id, self.project_id, self.user_id, title, status, json.dumps(plan_json or {}), str(uuid4()), deadline_at),
            )
        return tid

    def test_01_atomic_claim_prevents_parallel_duplicate_execution(self) -> None:
        tid = self._insert_task(title="Concurrent task")
        with db_session() as conn:
            c1 = _claim_task_ids(conn, self.tenant_id, "worker-A")
            c2 = _claim_task_ids(conn, self.tenant_id, "worker-B")
        claimed_a = [r["id"] for r in c1]
        claimed_b = [r["id"] for r in c2]
        self.assertIn(tid, claimed_a)
        self.assertNotIn(tid, claimed_b)

        # Clean up lock
        with db_session() as conn:
            conn.execute("UPDATE tasks SET status = 'completed', locked_by = NULL, lock_expires_at = NULL WHERE id = ?", (tid,))

    def test_02_expired_lock_recovery_and_dlq(self) -> None:
        tid = self._insert_task(title="Stuck task", status="running")
        with db_session() as conn:
            conn.execute(
                "UPDATE tasks SET locked_by = 'dead-worker', lock_expires_at = '2020-01-01T00:00:00Z', attempt_count = 2, max_attempts = 3 WHERE id = ?",
                (tid,),
            )
        fake_redis = _FakeRedis(alive=True)
        q = RedisTaskQueue(client=fake_redis)
        reclaimed = reclaim_expired_locks(self.tenant_id, queue=q)
        self.assertGreaterEqual(reclaimed, 1)

        with db_session() as conn:
            row = conn.execute("SELECT status, locked_by FROM tasks WHERE id = ?", (tid,)).fetchone()
            self.assertEqual(row["status"], "failed")
            self.assertIsNone(row["locked_by"])
            failed_event = conn.execute(
                "SELECT event_type, payload FROM outbox_events WHERE aggregate_id = ? AND tenant_id = ?",
                (tid, self.tenant_id),
            ).fetchone()
            self.assertEqual(failed_event["event_type"], "task.failed.v1")
            self.assertEqual(json.loads(failed_event["payload"])["data"]["failure_class"], "worker_lease_expired")
        self.assertIn(f"ai:dlq:{self.tenant_id}:tasks", fake_redis.lists)

    def test_03_cooperative_cancellation_saves_partial_steps(self) -> None:
        plan = {
            "steps": [
                {"step_id": "step-1", "order": 1, "tool_name": "knowledge_search"},
                {"step_id": "step-2", "order": 2, "tool_name": "calculator"},
            ]
        }
        tid = self._insert_task(title="Cancellable task", plan_json=plan)

        class CancellingGateway(ToolGateway):
            def execute(self, tool_name: str, payload: dict, allowed_tools=None) -> ToolResult:
                if payload.get("step_id") == "step-1":
                    with db_session() as c2:
                        c2.execute("UPDATE tasks SET cancel_requested_at = '2026-11-23T01:00:00Z' WHERE id = ?", (tid,))
                return super().execute(tool_name, payload, allowed_tools)

        process_pending_tasks(tool_gateway=CancellingGateway())
        with db_session() as conn:
            row = conn.execute("SELECT status, result FROM tasks WHERE id = ?", (tid,)).fetchone()
            self.assertEqual(row["status"], "cancelled")
            res = json.loads(row["result"])
            self.assertEqual(len(res["partial_steps"]), 1)

    def test_04_deadline_timeout_transitions_to_expired(self) -> None:
        tid = self._insert_task(title="Expired task", deadline_at="2020-01-01T00:00:00Z")
        process_pending_tasks()
        with db_session() as conn:
            row = conn.execute("SELECT status FROM tasks WHERE id = ?", (tid,)).fetchone()
            self.assertEqual(row["status"], "expired")

    def test_13_stale_agent_heartbeat_emits_state_change_event(self) -> None:
        definition_id = str(uuid4())
        instance_id = str(uuid4())
        operation_id = str(uuid4())
        with db_session() as conn:
            conn.execute(
                """INSERT INTO agent_definitions
                   (id, tenant_id, project_id, key, name, created_by, created_at, updated_at)
                   VALUES (?, ?, ?, 'heartbeat-test', 'Heartbeat Test', ?, ?, ?)""",
                (definition_id, self.tenant_id, self.project_id, self.user_id, "2026-12-01T00:00:00Z", "2026-12-01T00:00:00Z"),
            )
            conn.execute(
                """INSERT INTO agent_instances
                   (id, tenant_id, project_id, definition_id, definition_version, state, autonomy_level, config, operation_id, last_heartbeat_at, created_at, updated_at)
                   VALUES (?, ?, ?, ?, 1, 'running', 1, '{}', ?, '2020-01-01T00:00:00Z', ?, ?)""",
                (instance_id, self.tenant_id, self.project_id, definition_id, operation_id, "2026-12-01T00:00:00Z", "2026-12-01T00:00:00Z"),
            )

        marked = check_stale_agent_heartbeats()
        self.assertGreaterEqual(marked, 1)
        with db_session() as conn:
            instance = conn.execute("SELECT state FROM agent_instances WHERE id = ?", (instance_id,)).fetchone()
            self.assertEqual(instance["state"], "degraded")
            event = conn.execute(
                "SELECT event_type, payload FROM outbox_events WHERE aggregate_id = ? AND tenant_id = ?",
                (instance_id, self.tenant_id),
            ).fetchone()
            self.assertEqual(event["event_type"], "agent.state_changed.v1")
            payload = json.loads(event["payload"])
            self.assertEqual(payload["data"]["from"], "running")
            self.assertEqual(payload["data"]["to"], "degraded")

    def test_12_terminal_tool_failure_emits_failed_domain_event(self) -> None:
        plan = {"steps": [{"step_id": "step-1", "order": 1, "tool_name": "calculator"}]}
        task_id = self._insert_task(title="Terminal failure notification", plan_json=plan)
        with db_session() as conn:
            conn.execute("UPDATE tasks SET max_attempts = 1 WHERE id = ?", (task_id,))

        class FailingGateway(ToolGateway):
            def execute(self, tool_name: str, payload: dict, allowed_tools=None) -> ToolResult:
                return ToolResult(tool_name=tool_name, ok=False, output={}, error="forced test failure")

        fake_redis = _FakeRedis(alive=True)
        process_pending_tasks(tool_gateway=FailingGateway(), queue=RedisTaskQueue(client=fake_redis))
        with db_session() as conn:
            task = conn.execute("SELECT status FROM tasks WHERE id = ?", (task_id,)).fetchone()
            self.assertEqual(task["status"], "failed")
            event = conn.execute(
                "SELECT event_type, payload FROM outbox_events WHERE aggregate_id = ? AND tenant_id = ?",
                (task_id, self.tenant_id),
            ).fetchone()
            self.assertEqual(event["event_type"], "task.failed.v1")
            self.assertEqual(json.loads(event["payload"])["data"]["failure_class"], "execution_error")

    def test_05_outbox_replays_until_nats_inbox_commits_acknowledgement(self) -> None:
        with db_session(tenant_id=self.tenant_id) as conn:
            ev_id = enqueue_outbox_event(
                conn,
                tenant_id=self.tenant_id,
                source="ai.test",
                event_type="test.outage.v1",
                aggregate_type="task",
                aggregate_id=str(uuid4()),
                correlation_id=str(uuid4()),
                data={"ok": True},
            )

        down_bus = _FakeEventBus(alive=False)
        self.assertEqual(dispatch_outbox_events(event_bus=down_bus, require_broker=True), 0)
        with db_session(tenant_id=self.tenant_id) as conn:
            ev = conn.execute(
                "SELECT published_at, attempts, last_error, consumer_acknowledged_at FROM outbox_events WHERE id = ?",
                (ev_id,),
            ).fetchone()
            self.assertIsNone(ev["published_at"])
            self.assertIsNone(ev["consumer_acknowledged_at"])
            self.assertGreaterEqual(ev["attempts"], 1)
            self.assertEqual(ev["last_error"], "nats_jetstream_unavailable")
            conn.execute("UPDATE outbox_events SET next_attempt_at = '2020-01-01T00:00:00Z' WHERE id = ?", (ev_id,))

        first_bus = _FakeEventBus(alive=True)
        self.assertEqual(dispatch_outbox_events(event_bus=first_bus, require_broker=True), 1)
        self.assertEqual(first_bus.events[0]["event_id"], ev_id)
        with db_session(tenant_id=self.tenant_id) as conn:
            ev = conn.execute(
                "SELECT published_at, stream_message_id, attempts, last_error, consumer_acknowledged_at "
                "FROM outbox_events WHERE id = ?",
                (ev_id,),
            ).fetchone()
            self.assertIsNotNone(ev["published_at"])
            self.assertEqual(ev["stream_message_id"], "A30_EVENTS:1")
            self.assertIsNone(ev["consumer_acknowledged_at"])
            conn.execute("UPDATE outbox_events SET next_attempt_at = '2020-01-01T00:00:00Z' WHERE id = ?", (ev_id,))

        # A new broker connection simulates transport loss; the DB outbox republishes the same event ID.
        recovered_bus = _FakeEventBus(alive=True)
        self.assertEqual(dispatch_outbox_events(event_bus=recovered_bus, require_broker=True), 1)
        self.assertEqual(recovered_bus.events[0]["event_id"], first_bus.events[0]["event_id"])

        with db_session(tenant_id=self.tenant_id) as conn:
            event_row = conn.execute("SELECT payload FROM outbox_events WHERE id = ?", (ev_id,)).fetchone()
            event = json.loads(event_row["payload"])

        message = SimpleNamespace(
            subject=f"a30.events.{self.tenant_id}",
            data=json.dumps(event, ensure_ascii=False).encode("utf-8"),
        )
        asyncio.run(consume_outbox_message(message))
        asyncio.run(consume_outbox_message(message))  # duplicate delivery is idempotent

        with db_session(tenant_id=self.tenant_id) as conn:
            inbox = conn.execute(
                "SELECT event_id, tenant_id FROM inbox_events WHERE consumer_name = ? AND event_id = ?",
                ("a30-outbox-inbox-v1", ev_id),
            ).fetchall()
            self.assertEqual(len(inbox), 1)
            self.assertEqual(str(inbox[0]["tenant_id"]), self.tenant_id)
            acknowledged = conn.execute(
                "SELECT consumer_acknowledged_at FROM outbox_events WHERE id = ?",
                (ev_id,),
            ).fetchone()
            self.assertIsNotNone(acknowledged["consumer_acknowledged_at"])
            conn.execute("UPDATE outbox_events SET next_attempt_at = '2020-01-01T00:00:00Z' WHERE id = ?", (ev_id,))

        after_ack_bus = _FakeEventBus(alive=True)
        self.assertEqual(dispatch_outbox_events(event_bus=after_ack_bus, require_broker=True), 0)
        self.assertEqual(after_ack_bus.events, [])

    def test_local_outbox_sink_requires_explicit_opt_in(self) -> None:
        with db_session(tenant_id=self.tenant_id) as conn:
            event_id = enqueue_outbox_event(
                conn,
                tenant_id=self.tenant_id,
                source="ai.test",
                event_type="test.local-sink.v1",
                aggregate_type="task",
                aggregate_id=str(uuid4()),
                correlation_id=str(uuid4()),
                data={"safe": True},
            )

        with patch.dict(os.environ, {"NATS_URL": "", "A30_ALLOW_LOCAL_EVENT_SINK": "false"}):
            self.assertEqual(dispatch_outbox_events(), 0)
        with db_session(tenant_id=self.tenant_id) as conn:
            row = conn.execute(
                "SELECT consumer_acknowledged_at, published_at FROM outbox_events WHERE id = ?",
                (event_id,),
            ).fetchone()
            self.assertIsNone(row["consumer_acknowledged_at"])
            self.assertIsNone(row["published_at"])
            conn.execute("UPDATE outbox_events SET next_attempt_at = '2020-01-01T00:00:00Z' WHERE id = ?", (event_id,))

        with patch.dict(os.environ, {"NATS_URL": "", "A30_ALLOW_LOCAL_EVENT_SINK": "true"}):
            self.assertEqual(dispatch_outbox_events(), 1)
        with db_session(tenant_id=self.tenant_id) as conn:
            row = conn.execute(
                "SELECT consumer_acknowledged_at FROM outbox_events WHERE id = ?",
                (event_id,),
            ).fetchone()
            self.assertIsNotNone(row["consumer_acknowledged_at"])

    def test_06_consumer_rejects_subject_tenant_mismatch(self) -> None:
        with db_session(tenant_id=self.tenant_id) as conn:
            ev_id = enqueue_outbox_event(
                conn,
                tenant_id=self.tenant_id,
                source="ai.test",
                event_type="test.tenant.v1",
                aggregate_type="task",
                aggregate_id=str(uuid4()),
                correlation_id=str(uuid4()),
                data={"ok": True},
            )
            row = conn.execute("SELECT payload FROM outbox_events WHERE id = ?", (ev_id,)).fetchone()
            event = json.loads(row["payload"])
        message = SimpleNamespace(
            subject=f"a30.events.{uuid4()}",
            data=json.dumps(event).encode("utf-8"),
        )
        with self.assertRaises(ValueError):
            asyncio.run(consume_outbox_message(message))

    def test_07_production_worker_requires_broker_for_outbox_dispatch(self) -> None:
        observed: list[bool] = []

        class UnconfiguredBus:
            configured = False
            connected = False
            closed = False

            async def close(self) -> None:
                self.closed = True

        unconfigured_bus = UnconfiguredBus()

        async def capture_dispatch(*, event_bus=None, require_broker: bool = False) -> int:
            observed.append(require_broker)
            return 0

        production_settings = SimpleNamespace(is_production=True, model_provider="auto", worker_poll_interval=0)
        with (
            patch("worker.main.settings", production_settings),
            patch("worker.main.validate_security_config"),
            patch("worker.main.init_db"),
            patch("worker.main.RedisTaskQueue", return_value=object()),
            patch("worker.main.NatsJetStreamEventBus", return_value=unconfigured_bus),
            patch("worker.main.process_pending_tasks", return_value=0),
            patch("worker.main.dispatch_outbox_events_async", side_effect=capture_dispatch),
            patch("worker.main.check_stale_agent_heartbeats", side_effect=KeyboardInterrupt),
        ):
            with self.assertRaises(KeyboardInterrupt):
                asyncio.run(run_forever())

        self.assertEqual(observed, [True])
        self.assertTrue(unconfigured_bus.closed, "Worker shutdown must close the NATS connection")




    def test_08_production_nats_transport_rejects_plaintext_url(self) -> None:
        bus = NatsJetStreamEventBus(url="nats://localhost:4222", require_tls=True)
        with self.assertRaisesRegex(RuntimeError, "must use tls://"):
            asyncio.run(bus.connect(create_stream=False))


    def test_09_consumer_rejects_payload_tampering(self) -> None:
        with db_session(tenant_id=self.tenant_id) as conn:
            ev_id = enqueue_outbox_event(
                conn,
                tenant_id=self.tenant_id,
                source="ai.test",
                event_type="test.integrity.v1",
                aggregate_type="task",
                aggregate_id=str(uuid4()),
                correlation_id=str(uuid4()),
                data={"ok": True},
            )
            row = conn.execute("SELECT payload FROM outbox_events WHERE id = ?", (ev_id,)).fetchone()
            event = json.loads(row["payload"])
        event["data"]["ok"] = False
        message = SimpleNamespace(
            subject=f"a30.events.{self.tenant_id}",
            data=json.dumps(event, ensure_ascii=False).encode("utf-8"),
        )

        with self.assertRaisesRegex(ValueError, "does not match"):
            asyncio.run(consume_outbox_message(message))

        with db_session(tenant_id=self.tenant_id) as conn:
            inbox_rows = conn.execute(
                "SELECT event_id FROM inbox_events WHERE consumer_name = ? AND event_id = ?",
                ("a30-outbox-inbox-v1", ev_id),
            ).fetchall()
            outbox = conn.execute(
                "SELECT consumer_acknowledged_at FROM outbox_events WHERE id = ?",
                (ev_id,),
            ).fetchone()
            self.assertEqual(inbox_rows, [])
            self.assertIsNone(outbox["consumer_acknowledged_at"])


    def test_10_dead_letter_persists_once_and_stops_outbox_replay(self) -> None:
        with db_session(tenant_id=self.tenant_id) as conn:
            event_id = enqueue_outbox_event(
                conn,
                tenant_id=self.tenant_id,
                source="ai.test",
                event_type="test.permanent-failure.v1",
                aggregate_type="task",
                aggregate_id=str(uuid4()),
                correlation_id=str(uuid4()),
                data={"review": "required"},
            )
            event_row = conn.execute("SELECT payload FROM outbox_events WHERE id = ?", (event_id,)).fetchone()
            event = json.loads(event_row["payload"])

        message = SimpleNamespace(
            subject=f"a30.events.{self.tenant_id}",
            data=json.dumps(event, ensure_ascii=False).encode("utf-8"),
        )
        # Exception text is deliberately not copied into the durable review record.
        failure = RuntimeError("do-not-store-this-sensitive-exception-detail")
        asyncio.run(dead_letter_outbox_message(message, failure, 5))
        asyncio.run(dead_letter_outbox_message(message, failure, 6))

        with db_session(tenant_id=self.tenant_id) as conn:
            outbox = conn.execute(
                "SELECT consumer_acknowledged_at, dead_lettered_at, last_error FROM outbox_events WHERE id = ?",
                (event_id,),
            ).fetchone()
            dead_letters = conn.execute(
                "SELECT event_id, error_type, delivery_count, payload_sha256, payload "
                "FROM event_dead_letters WHERE consumer_name = ? AND tenant_id = ? AND dedupe_key = ?",
                ("a30-outbox-inbox-v1", self.tenant_id, event_id),
            ).fetchall()
            self.assertIsNone(outbox["consumer_acknowledged_at"])
            self.assertIsNotNone(outbox["dead_lettered_at"])
            self.assertEqual(outbox["last_error"], "consumer_permanent_failure")
            self.assertEqual(len(dead_letters), 1)
            self.assertEqual(dead_letters[0]["event_id"], event_id)
            self.assertEqual(dead_letters[0]["error_type"], "RuntimeError")
            self.assertEqual(dead_letters[0]["delivery_count"], 5)
            self.assertTrue(dead_letters[0]["payload_sha256"])
            self.assertNotIn("do-not-store-this-sensitive-exception-detail", dead_letters[0]["payload"])
            self.assertFalse(acknowledge_outbox_event(conn, tenant_id=self.tenant_id, event_id=event_id))

        broker = _FakeEventBus(alive=True)
        dispatch_outbox_events(event_bus=broker, require_broker=True)
        self.assertNotIn(event_id, [item["event_id"] for item in broker.events])

    def test_09_task_event_creates_one_notification_across_redelivery(self) -> None:
        task_id = self._insert_task(title="Notify on completion", status="completed")
        with db_session(tenant_id=self.tenant_id) as conn:
            event_id = enqueue_outbox_event(
                conn, tenant_id=self.tenant_id, source="ai.tasks", event_type="task.completed.v1",
                aggregate_type="task", aggregate_id=task_id, correlation_id=str(uuid4()),
                data={"task_id": task_id},
            )
            event_row = conn.execute("SELECT payload FROM outbox_events WHERE id = ?", (event_id,)).fetchone()
            event = json.loads(event_row["payload"])
        message = SimpleNamespace(subject=f"a30.events.{self.tenant_id}", data=json.dumps(event).encode("utf-8"))
        asyncio.run(consume_outbox_message(message))
        asyncio.run(consume_outbox_message(message))
        with db_session(tenant_id=self.tenant_id) as conn:
            rows = conn.execute("SELECT id, user_id, notification_type, title FROM notifications WHERE id = ? AND tenant_id = ?", (event_id, self.tenant_id)).fetchall()
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["user_id"], self.user_id)
            self.assertEqual(rows[0]["notification_type"], "task.completed.v1")
            self.assertEqual(rows[0]["title"], "Task completed")

    def test_10_approval_event_notifies_task_owner_without_exposing_reason(self) -> None:
        task_id = self._insert_task(title="Approval notification", status="awaiting_approval")
        approval_id = str(uuid4())
        with db_session(tenant_id=self.tenant_id) as conn:
            conn.execute(
                """INSERT INTO approval_requests
                   (id, tenant_id, project_id, task_id, action_type, risk_level, payload, payload_hash, reason, status, expires_at, created_at)
                   VALUES (?, ?, ?, ?, 'test.action', 'high', '{}', 'hash', 'private reason', 'pending', '2099-01-01T00:00:00Z', '2026-12-01T00:00:00Z')""",
                (approval_id, self.tenant_id, self.project_id, task_id),
            )
            event_id = enqueue_outbox_event(
                conn, tenant_id=self.tenant_id, source="ai.policies", event_type="approval.requested.v1",
                aggregate_type="approval_request", aggregate_id=approval_id, correlation_id=str(uuid4()),
                data={"approval_id": approval_id, "task_id": task_id, "risk_level": "high"},
            )
            event_row = conn.execute("SELECT payload FROM outbox_events WHERE id = ?", (event_id,)).fetchone()
            event = json.loads(event_row["payload"])
        message = SimpleNamespace(subject=f"a30.events.{self.tenant_id}", data=json.dumps(event).encode("utf-8"))
        asyncio.run(consume_outbox_message(message))
        with db_session(tenant_id=self.tenant_id) as conn:
            notification = conn.execute("SELECT user_id, title, body FROM notifications WHERE id = ? AND tenant_id = ?", (event_id, self.tenant_id)).fetchone()
            self.assertIsNotNone(notification)
            self.assertEqual(notification["user_id"], self.user_id)
            self.assertEqual(notification["title"], "Approval required")
            self.assertNotIn("private reason", notification["body"])

    def test_11_agent_and_memory_events_notify_only_their_owner(self) -> None:
        agent_definition_id = str(uuid4())
        agent_instance_id = str(uuid4())
        memory_id = str(uuid4())
        with db_session(tenant_id=self.tenant_id) as conn:
            conn.execute(
                """INSERT INTO agent_definitions
                   (id, tenant_id, project_id, key, name, created_by, created_at, updated_at)
                   VALUES (?, ?, ?, 'test-agent', 'Test agent', ?, '2026-12-01T00:00:00Z', '2026-12-01T00:00:00Z')""",
                (agent_definition_id, self.tenant_id, self.project_id, self.user_id),
            )
            conn.execute(
                """INSERT INTO agent_instances
                   (id, tenant_id, project_id, definition_id, definition_version, state, autonomy_level, config, operation_id, created_at, updated_at)
                   VALUES (?, ?, ?, ?, 1, 'queued', 1, '{}', ?, '2026-12-01T00:00:00Z', '2026-12-01T00:00:00Z')""",
                (agent_instance_id, self.tenant_id, self.project_id, agent_definition_id, str(uuid4())),
            )
            conn.execute(
                """INSERT INTO memory_items
                   (id, tenant_id, project_id, owner_user_id, subject, memory_type, status, content, sensitivity, confidence, source, provenance, created_at, updated_at)
                   VALUES (?, ?, ?, ?, 'private subject', 'fact', 'candidate', 'private memory content', 'internal', 0.8, 'test', '{}', '2026-12-01T00:00:00Z', '2026-12-01T00:00:00Z')""",
                (memory_id, self.tenant_id, self.project_id, self.user_id),
            )
            agent_event_id = enqueue_outbox_event(
                conn, tenant_id=self.tenant_id, source='ai.agents', event_type='agent.state_changed.v1',
                aggregate_type='agent_instance', aggregate_id=agent_instance_id, correlation_id=str(uuid4()),
                data={'instance_id': agent_instance_id, 'from': 'created', 'to': 'queued'},
            )
            memory_event_id = enqueue_outbox_event(
                conn, tenant_id=self.tenant_id, source='ai.memory', event_type='memory.candidate_created.v1',
                aggregate_type='memory_item', aggregate_id=memory_id, correlation_id=str(uuid4()),
                data={'memory_item_id': memory_id, 'category': 'fact'},
            )
            agent_event = json.loads(conn.execute('SELECT payload FROM outbox_events WHERE id = ?', (agent_event_id,)).fetchone()['payload'])
            memory_event = json.loads(conn.execute('SELECT payload FROM outbox_events WHERE id = ?', (memory_event_id,)).fetchone()['payload'])
            self.assertNotIn('private subject', json.dumps(memory_event))
            self.assertNotIn('private memory content', json.dumps(memory_event))
        for event in (agent_event, memory_event):
            message = SimpleNamespace(subject=f'a30.events.{self.tenant_id}', data=json.dumps(event).encode('utf-8'))
            asyncio.run(consume_outbox_message(message))
        with db_session(tenant_id=self.tenant_id) as conn:
            rows = conn.execute(
                'SELECT id, user_id, notification_type, body FROM notifications WHERE id IN (?, ?) AND tenant_id = ?',
                (agent_event_id, memory_event_id, self.tenant_id),
            ).fetchall()
            self.assertEqual(len(rows), 2)
            by_id = {row['id']: row for row in rows}
            self.assertEqual(by_id[agent_event_id]['user_id'], self.user_id)
            self.assertEqual(by_id[memory_event_id]['user_id'], self.user_id)
            self.assertEqual(by_id[agent_event_id]['notification_type'], 'agent.state_changed.v1')
            self.assertEqual(by_id[memory_event_id]['notification_type'], 'memory.candidate_created.v1')
            self.assertNotIn('private memory content', by_id[memory_event_id]['body'])
            self.assertNotIn('private subject', by_id[memory_event_id]['body'])


    def test_12_dead_letter_mismatched_payload_does_not_suppress_outbox(self) -> None:
        with db_session(tenant_id=self.tenant_id) as conn:
            event_id = enqueue_outbox_event(
                conn,
                tenant_id=self.tenant_id,
                source="ai.test",
                event_type="test.integrity-check.v1",
                aggregate_type="task",
                aggregate_id=str(uuid4()),
                correlation_id=str(uuid4()),
                data={"canonical": True},
            )
            event_row = conn.execute(
                "SELECT payload FROM outbox_events WHERE id = ?",
                (event_id,),
            ).fetchone()
            canonical_event = json.loads(event_row["payload"])

        altered_event = {
            **canonical_event,
            "data": {**canonical_event["data"], "tampered": True},
        }
        message = SimpleNamespace(
            subject=f"a30.events.{self.tenant_id}",
            data=json.dumps(altered_event, ensure_ascii=False).encode("utf-8"),
        )
        failure = RuntimeError("simulated payload mismatch")
        asyncio.run(dead_letter_outbox_message(message, failure, 5))
        asyncio.run(dead_letter_outbox_message(message, failure, 6))

        with db_session(tenant_id=self.tenant_id) as conn:
            outbox = conn.execute(
                "SELECT consumer_acknowledged_at, dead_lettered_at FROM outbox_events WHERE id = ?",
                (event_id,),
            ).fetchone()
            dead_letters = conn.execute(
                "SELECT event_id, dedupe_key, payload FROM event_dead_letters "
                "WHERE consumer_name = ? AND tenant_id = ? AND event_id = ?",
                ("a30-outbox-inbox-v1", self.tenant_id, event_id),
            ).fetchall()
            self.assertIsNone(outbox["consumer_acknowledged_at"])
            self.assertIsNone(outbox["dead_lettered_at"])
            self.assertEqual(len(dead_letters), 1)
            self.assertEqual(dead_letters[0]["event_id"], event_id)
            self.assertTrue(dead_letters[0]["dedupe_key"].startswith("sha256:"))
            self.assertTrue(json.loads(dead_letters[0]["payload"])["data"]["tampered"])

        broker = _FakeEventBus(alive=True)
        dispatch_outbox_events(event_bus=broker, require_broker=True)
        replayed = [
            item for item in broker.events
            if item["event_id"] == event_id
        ]
        self.assertEqual(len(replayed), 1)
        self.assertEqual(json.loads(replayed[0]["payload"]), canonical_event)




    def test_14_consumer_skips_event_already_marked_dead_lettered(self) -> None:
        task_id = self._insert_task(title="Do not notify a dead-lettered task", status="completed")
        with db_session(tenant_id=self.tenant_id) as conn:
            event_id = enqueue_outbox_event(
                conn,
                tenant_id=self.tenant_id,
                source="ai.tasks",
                event_type="task.completed.v1",
                aggregate_type="task",
                aggregate_id=task_id,
                correlation_id=str(uuid4()),
                data={"task_id": task_id},
            )
            event_row = conn.execute(
                "SELECT payload FROM outbox_events WHERE id = ? AND tenant_id = ?",
                (event_id, self.tenant_id),
            ).fetchone()
            conn.execute(
                "UPDATE outbox_events SET dead_lettered_at = ? WHERE id = ? AND tenant_id = ?",
                (utc_now(), event_id, self.tenant_id),
            )
            event = json.loads(event_row["payload"])

        message = SimpleNamespace(
            subject=f"a30.events.{self.tenant_id}",
            data=json.dumps(event, ensure_ascii=False).encode("utf-8"),
        )
        asyncio.run(consume_outbox_message(message))

        with db_session(tenant_id=self.tenant_id) as conn:
            self.assertEqual(
                conn.execute(
                    "SELECT event_id FROM inbox_events WHERE consumer_name = ? AND event_id = ?",
                    ("a30-outbox-inbox-v1", event_id),
                ).fetchall(),
                [],
            )
            self.assertEqual(
                conn.execute(
                    "SELECT id FROM notifications WHERE id = ? AND tenant_id = ?",
                    (event_id, self.tenant_id),
                ).fetchall(),
                [],
            )

    def test_15_stale_scan_does_not_override_a_newer_agent_heartbeat(self) -> None:
        definition_id = str(uuid4())
        instance_id = str(uuid4())
        with db_session(tenant_id=self.tenant_id) as conn:
            conn.execute(
                """INSERT INTO agent_definitions
                   (id, tenant_id, project_id, key, name, created_by, created_at, updated_at)
                   VALUES (?, ?, ?, 'heartbeat-race-test', 'Heartbeat Race Test', ?, ?, ?)""",
                (
                    definition_id,
                    self.tenant_id,
                    self.project_id,
                    self.user_id,
                    "2026-12-01T00:00:00Z",
                    "2026-12-01T00:00:00Z",
                ),
            )
            conn.execute(
                """INSERT INTO agent_instances
                   (id, tenant_id, project_id, definition_id, definition_version, state, autonomy_level, config, operation_id, last_heartbeat_at, created_at, updated_at)
                   VALUES (?, ?, ?, ?, 1, 'running', 1, '{}', ?, '2020-01-01T00:00:00Z', ?, ?)""",
                (
                    instance_id,
                    self.tenant_id,
                    self.project_id,
                    definition_id,
                    str(uuid4()),
                    "2026-12-01T00:00:00Z",
                    "2026-12-01T00:00:00Z",
                ),
            )

        @contextmanager
        def heartbeat_race_session(*args, **kwargs):
            with db_session(*args, **kwargs) as conn:
                original_execute = conn.execute

                def execute_with_race(sql, params=None):
                    cursor = original_execute(sql, params)
                    if "SELECT id, tenant_id, operation_id FROM agent_instances" in sql:
                        stale_rows = cursor.fetchall()
                        original_execute(
                            "UPDATE agent_instances SET last_heartbeat_at = ? WHERE id = ? AND tenant_id = ?",
                            (utc_now(), instance_id, self.tenant_id),
                        )
                        return SimpleNamespace(fetchall=lambda: stale_rows)
                    return cursor

                conn.execute = execute_with_race
                yield conn

        with (
            patch("worker.main._active_tenant_ids", return_value=[self.tenant_id]),
            patch("worker.main.db_session", side_effect=heartbeat_race_session),
        ):
            check_stale_agent_heartbeats()

        with db_session(tenant_id=self.tenant_id) as conn:
            instance = conn.execute(
                "SELECT state, last_heartbeat_at FROM agent_instances WHERE id = ? AND tenant_id = ?",
                (instance_id, self.tenant_id),
            ).fetchone()
            self.assertEqual(instance["state"], "running")
            self.assertGreater(instance["last_heartbeat_at"], "2020-01-01T00:00:00Z")
            self.assertEqual(
                conn.execute(
                    "SELECT id FROM outbox_events WHERE aggregate_type = 'agent_instance' AND aggregate_id = ? AND tenant_id = ?",
                    (instance_id, self.tenant_id),
                ).fetchall(),
                [],
            )

if __name__ == "__main__":
    unittest.main()
