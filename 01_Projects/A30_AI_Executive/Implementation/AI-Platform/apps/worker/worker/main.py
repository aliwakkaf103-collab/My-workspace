from __future__ import annotations

import asyncio
import hashlib
import json
import os
import signal
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

ROOT_DIR = Path(__file__).resolve().parents[3]
for pkg in ("apps/api", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    p = str(ROOT_DIR / pkg)
    if p not in sys.path:
        sys.path.insert(0, p)

from app.config import settings, validate_security_config
from app.analytics import capture_event
from app.db import DBConnection, db_session, init_db
from app.helpers import acknowledge_outbox_event, enqueue_outbox_event, hash_payload, parse_json_field, record_audit_event, record_dead_letter_event, record_inbox_event, utc_after, utc_now
from app.observability import log_event, metrics
from app.services.budget import BudgetExceededError, check_budget_before_execution, record_actual_usage
from app.services.knowledge import hybrid_knowledge_search
from app.services.planner import build_execution_plan, replan_on_failure
from worker.agents import resolve_agent_for_task, synthesize_with_agent
from providers.router import ModelRouter
from providers.tool_gateway import ProductionToolGateway
from domain import AutonomyLevel, RiskLevel
from domain.intent import parse_intent
from policies import authorize_action
from providers import MockModelProvider, ToolGateway
from worker.event_bus import NatsJetStreamEventBus
from worker.queue import RedisTaskQueue, compute_backoff_seconds


def _active_tenant_ids() -> list[str]:
    with db_session() as conn:
        rows = conn.execute("SELECT id FROM tenants WHERE status = 'active'").fetchall()
        return [str(r["id"]) for r in rows]


def _utc_plus_seconds(seconds: float) -> str:
    return (datetime.now(timezone.utc) + timedelta(seconds=seconds)).isoformat().replace("+00:00", "Z")

def _knowledge_search_tool(payload: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    """Search only the tenant/project attached to the task; never call a paid embedding API here."""
    conn = context.get("db_connection")
    tenant_id = context.get("tenant_id")
    project_id = context.get("project_id")
    memory_owner_user_id = context.get("memory_owner_user_id")
    if conn is None or not tenant_id or not project_id or not memory_owner_user_id:
        raise ValueError("Knowledge search requires an active tenant database session, project scope, and task owner")

    matches = hybrid_knowledge_search(
        conn,
        tenant_id=str(tenant_id),
        project_id=str(project_id),
        memory_owner_user_id=str(memory_owner_user_id),
        excluded_memory_sensitivities=("restricted",),
        query=str(payload["query"]),
        limit=10,
        use_embeddings=False,
    )
    return {"query": payload["query"], "matches": matches, "retrieval_mode": "project_scoped_keyword"}


def _document_reader_tool(payload: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    """Return bounded excerpts only from an indexed document in the task's tenant/project."""
    conn = context.get("db_connection")
    tenant_id = context.get("tenant_id")
    project_id = context.get("project_id")
    document_ref = str(payload.get("document_ref", "")).strip()
    if conn is None or not tenant_id or not project_id:
        raise ValueError("Document reading requires an active tenant database session and project scope")
    if not document_ref:
        raise ValueError("document_ref must identify an indexed document in the current project")

    rows = conn.execute(
        """
        SELECT d.id, d.filename, d.mime_type, dc.chunk_index, dc.content, dc.page_number, dc.section_title
        FROM documents d
        JOIN document_chunks dc ON dc.document_id = d.id AND dc.tenant_id = d.tenant_id
        WHERE d.id = ? AND d.tenant_id = ? AND d.project_id = ? AND d.status = 'indexed'
        ORDER BY dc.chunk_index ASC
        LIMIT 5
        """,
        (document_ref, str(tenant_id), str(project_id)),
    ).fetchall()
    if not rows:
        raise ValueError("Indexed document was not found in the current tenant/project")

    return {
        "document_id": str(rows[0]["id"]),
        "filename": str(rows[0]["filename"]),
        "mime_type": str(rows[0]["mime_type"]),
        "chunks": [
            {
                "chunk_index": int(row["chunk_index"]),
                "content": str(row["content"]),
                "page_number": row["page_number"],
                "section_title": row["section_title"],
            }
            for row in rows
        ],
        "untrusted_content": True,
    }



def reclaim_expired_locks(tenant_id: str, queue: RedisTaskQueue | None = None) -> int:
    """Recover tasks whose worker lease expired."""
    reclaimed = 0
    now = utc_now()
    q = queue or RedisTaskQueue()
    with db_session(tenant_id=tenant_id) as conn:
        stale = conn.execute(
            """
            SELECT id, attempt_count, max_attempts, operation_id, title
            FROM tasks
            WHERE tenant_id = ? AND lock_expires_at IS NOT NULL AND lock_expires_at < ?
              AND status IN ('running', 'retrying')
            """,
            (tenant_id, now),
        ).fetchall()
        for row in stale:
            attempts = int(row["attempt_count"]) + 1
            max_attempts = int(row["max_attempts"])
            if attempts >= max_attempts:
                conn.execute(
                    """
                    UPDATE tasks
                    SET status = 'failed', attempt_count = ?, locked_by = NULL, locked_at = NULL, lock_expires_at = NULL,
                        error_detail = ?, updated_at = ?
                    WHERE id = ? AND tenant_id = ?
                    """,
                    (attempts, json.dumps({"reason": "max_attempts_exceeded_after_lock_expiry"}), now, row["id"], tenant_id),
                )
                q.push_dlq(tenant_id=tenant_id, task_id=str(row["id"]), reason="max_attempts_exceeded_after_lock_expiry")
                enqueue_outbox_event(
                    conn,
                    tenant_id=tenant_id,
                    source="ai.tasks",
                    event_type="task.failed.v1",
                    aggregate_type="task",
                    aggregate_id=str(row["id"]),
                    correlation_id=str(row["operation_id"] or uuid4()),
                    data={"task_id": str(row["id"]), "failure_class": "worker_lease_expired", "attempt_count": attempts},
                )
                metrics.inc("tasks.failed")
            else:
                backoff = compute_backoff_seconds(attempts)
                conn.execute(
                    """
                    UPDATE tasks
                    SET status = 'retrying', attempt_count = ?, next_retry_at = ?,
                        locked_by = NULL, locked_at = NULL, lock_expires_at = NULL, updated_at = ?
                    WHERE id = ? AND tenant_id = ?
                    """,
                    (attempts, _utc_plus_seconds(backoff), now, row["id"], tenant_id),
                )
                metrics.inc("tasks.retried")
            log_event("task.lock_reclaimed", tenant_id=tenant_id, task_id=str(row["id"]), attempt=attempts)
            reclaimed += 1
    return reclaimed


def _claim_task_ids(conn: DBConnection, tenant_id: str, worker_id: str, *, lease_seconds: int = 60, limit: int = 10) -> list[dict[str, Any]]:
    now = utc_now()
    lease_until = _utc_plus_seconds(lease_seconds)

    if conn.dialect == "postgresql":
        rows = conn.execute(
            """
            SELECT * FROM tasks
            WHERE tenant_id = ?
              AND status IN ('pending', 'queued', 'running', 'retrying')
              AND (locked_by IS NULL OR lock_expires_at < ?)
              AND (next_retry_at IS NULL OR next_retry_at <= ?)
            ORDER BY priority ASC, created_at ASC
            FOR UPDATE SKIP LOCKED
            LIMIT ?
            """,
            (tenant_id, now, now, limit),
        ).fetchall()
        claimed: list[dict[str, Any]] = []
        for r in rows:
            conn.execute(
                "UPDATE tasks SET locked_by = ?, locked_at = ?, lock_expires_at = ?, updated_at = ? WHERE id = ? AND tenant_id = ?",
                (worker_id, now, lease_until, now, r["id"], tenant_id),
            )
            claimed.append(dict(r))
        return claimed

    # SQLite atomic claim via conditional UPDATE
    candidates = conn.execute(
        """
        SELECT id FROM tasks
        WHERE tenant_id = ?
          AND status IN ('pending', 'queued', 'running', 'retrying')
          AND (locked_by IS NULL OR lock_expires_at < ?)
          AND (next_retry_at IS NULL OR next_retry_at <= ?)
        ORDER BY priority ASC, created_at ASC
        LIMIT ?
        """,
        (tenant_id, now, now, limit),
    ).fetchall()
    claimed_rows: list[dict[str, Any]] = []
    for cand in candidates:
        cur = conn.execute(
            """
            UPDATE tasks
            SET locked_by = ?, locked_at = ?, lock_expires_at = ?, updated_at = ?
            WHERE id = ? AND tenant_id = ? AND (locked_by IS NULL OR lock_expires_at < ?)
            """,
            (worker_id, now, lease_until, now, cand["id"], tenant_id, now),
        )
        if cur.rowcount == 1:
            row = conn.execute("SELECT * FROM tasks WHERE id = ? AND tenant_id = ?", (cand["id"], tenant_id)).fetchone()
            if row:
                claimed_rows.append(dict(row))
    return claimed_rows


def _is_cancelled_or_timed_out(conn: DBConnection, task_id: str, tenant_id: str, deadline_at: str | None) -> str | None:
    row = conn.execute(
        "SELECT cancel_requested_at, status FROM tasks WHERE id = ? AND tenant_id = ?",
        (task_id, tenant_id),
    ).fetchone()
    if not row or row["cancel_requested_at"] is not None or row["status"] == "cancelled":
        return "cancelled"
    if deadline_at and str(deadline_at) < utc_now():
        return "expired"
    return None


def _default_model_provider() -> Any:
    if settings.is_production and os.getenv("MODEL_PROVIDER", settings.model_provider).lower() == "mock":
        raise RuntimeError("MockModelProvider is forbidden in production.")
    return MockModelProvider()


def process_pending_tasks(
    model_provider: Any | None = None,
    tool_gateway: Any | None = None,
    *,
    worker_id: str | None = None,
    queue: RedisTaskQueue | None = None,
    model_router: ModelRouter | None = None,
) -> int:
    router = model_router or (None if model_provider is not None else ModelRouter())
    prod_gateway = ProductionToolGateway(
        knowledge_search_handler=_knowledge_search_tool,
        document_reader_handler=_document_reader_tool,
    ) if tool_gateway is None else None
    w_id = worker_id or f"worker-{os.getpid()}"
    q = queue or RedisTaskQueue()
    processed = 0

    for tenant_id in _active_tenant_ids():
        reclaim_expired_locks(tenant_id, queue=q)

        with db_session(tenant_id=tenant_id) as conn:
            # 1. Unblock tasks whose dependencies are all completed
            blocked_tasks = conn.execute("SELECT id, tenant_id FROM tasks WHERE tenant_id = ? AND status = 'blocked'", (tenant_id,)).fetchall()
            for bt in blocked_tasks:
                incomplete = conn.execute(
                    """
                    SELECT COUNT(*) AS cnt
                    FROM task_dependencies td
                    JOIN tasks dep ON dep.id = td.depends_on_task_id
                    WHERE td.task_id = ? AND dep.status != 'completed'
                    """,
                    (bt["id"],),
                ).fetchone()["cnt"]
                if incomplete == 0:
                    conn.execute("UPDATE tasks SET status = 'pending', updated_at = ? WHERE id = ? AND tenant_id = ?", (utc_now(), bt["id"], tenant_id))
                    q.enqueue_task(tenant_id=tenant_id, task_id=str(bt["id"]))

            # 2. Claim tasks atomically and commit lease immediately so API cancellations are never blocked
            tasks = _claim_task_ids(conn, tenant_id, w_id)
            conn.commit()

            for task in tasks:
                task_id = str(task["id"])
                task_input = parse_json_field(task["input"], default={})
                plan = parse_json_field(task.get("plan_json"), default={})
                risk_level = RiskLevel(task_input.get("risk_level", "low"))
                autonomy = AutonomyLevel(int(task_input.get("autonomy_level", 2)))
                approved_row = conn.execute(
                    "SELECT id FROM approval_requests WHERE task_id = ? AND status = 'approved' LIMIT 1",
                    (task_id,),
                ).fetchone()

                decision = authorize_action(
                    scope=str(task["project_id"]),
                    allowed_actions={"research", "general", "analysis", "code", "memory", "schedule", "security_audit", "device_action", "communication"},
                    action_type=task["task_type"],
                    risk_level=risk_level,
                    autonomy_level=autonomy,
                    remaining_budget=float(task["budget_max_usd"]) - float(task["cost_usd"]),
                    estimated_cost=0.01,
                    approval_valid=approved_row is not None,
                )

                now = utc_now()
                if decision.decision == "DENY":
                    conn.execute(
                        "UPDATE tasks SET status = 'failed', locked_by = NULL, lock_expires_at = NULL, error_detail = ?, updated_at = ? WHERE id = ?",
                        (json.dumps({"reason": decision.reason}), now, task_id),
                    )
                    enqueue_outbox_event(
                        conn,
                        tenant_id=tenant_id,
                        source="ai.tasks",
                        event_type="task.failed.v1",
                        aggregate_type="task",
                        aggregate_id=task_id,
                        correlation_id=str(task["operation_id"]),
                        data={"task_id": task_id, "failure_class": "policy_denied"},
                    )
                    metrics.inc("tasks.denied")
                    continue

                if decision.decision == "WAIT_FOR_APPROVAL":
                    existing_req = conn.execute(
                        "SELECT id FROM approval_requests WHERE task_id = ? AND status = 'pending'",
                        (task_id,),
                    ).fetchone()
                    if not existing_req:
                        approval_id = str(uuid4())
                        conn.execute(
                            """
                            INSERT INTO approval_requests
                                (id, tenant_id, project_id, task_id, action_type, risk_level, payload, payload_hash, reason, status, expires_at, created_at)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?, ?)
                            """,
                            (
                                approval_id,
                                tenant_id,
                                task["project_id"],
                                task_id,
                                task["task_type"],
                                risk_level.value,
                                json.dumps(task_input, ensure_ascii=False),
                                hash_payload(task_input),
                                "Autonomy policy requires human approval",
                                utc_after(24),
                                now,
                            ),
                        )
                        conn.execute(
                            "UPDATE tasks SET status = 'awaiting_approval', locked_by = NULL, lock_expires_at = NULL, updated_at = ? WHERE id = ?",
                            (now, task_id),
                        )
                        enqueue_outbox_event(
                            conn,
                            tenant_id=tenant_id,
                            source="ai.policies",
                            event_type="approval.requested.v1",
                            aggregate_type="approval_request",
                            aggregate_id=approval_id,
                            correlation_id=str(task["operation_id"]),
                            data={"approval_id": approval_id, "task_id": task_id, "risk_level": risk_level.value},
                        )
                    else:
                        conn.execute("UPDATE tasks SET locked_by = NULL, lock_expires_at = NULL WHERE id = ?", (task_id,))
                    continue

                # Build plan if not already attached
                if not plan or not plan.get("steps"):
                    parsed = parse_intent(task["title"])
                    plan = build_execution_plan(
                        parsed,
                        scope=str(task["project_id"]),
                        autonomy_level=autonomy,
                        remaining_budget=float(task["budget_max_usd"]) - float(task["cost_usd"]),
                    ).to_dict()
                    conn.execute("UPDATE tasks SET plan_json = ?, status = 'running', started_at = COALESCE(started_at, ?) WHERE id = ?", (json.dumps(plan, ensure_ascii=False), now, task_id))

                # Step-by-step execution with cooperative cancellation & timeout checks
                step_results: list[dict[str, Any]] = []
                total_tokens = 0
                total_cost = 0.0
                aborted_status: str | None = None
                step_failed_error: str | None = None

                steps = sorted(plan.get("steps", []), key=lambda s: int(s.get("order", 0)))
                if not steps:
                    steps = [{"step_id": "step-1", "order": 1, "tool_name": "knowledge_search", "title": task["title"]}]

                for step in steps:
                    abort_reason = _is_cancelled_or_timed_out(conn, task_id, tenant_id, task.get("deadline_at"))
                    if abort_reason:
                        aborted_status = abort_reason
                        break

                    tool_name = step.get("tool_name", "knowledge_search")
                    try:
                        agent_spec = resolve_agent_for_task(task["task_type"])
                        tool_payload = {"query": task["title"], "step_id": str(step.get("step_id", "step-1"))}
                        if tool_name == "calculator":
                            tool_payload = {"expression": "1 + 1", "step_id": str(step.get("step_id", "step-1"))}
                        elif tool_name == "document_reader":
                            document_ref = task_input.get("document_id") or task_input.get("document_ref") or ""
                            tool_payload = {"document_ref": str(document_ref)[:255], "step_id": str(step.get("step_id", "step-1"))}

                        if prod_gateway is not None:
                            tool_res = prod_gateway.execute(
                                tool_name,
                                tool_payload,
                                tenant_id=tenant_id,
                                allowed_tools=agent_spec.allowed_tools,
                                autonomy_level=autonomy,
                                remaining_budget_usd=float(task["budget_max_usd"]) - float(task["cost_usd"]),
                                approval_valid=approved_row is not None,
                                context={
                                    "db_connection": conn,
                                    "tenant_id": tenant_id,
                                    "project_id": str(task["project_id"]),
                                    "memory_owner_user_id": str(task["created_by"]),
                                },
                            )
                        else:
                            tool_res = tool_gateway.execute(tool_name, tool_payload)
                        if not tool_res.ok:
                            raise RuntimeError(tool_res.error or f"Tool {tool_name} failed")
                        record_audit_event(
                            conn,
                            tenant_id=tenant_id,
                            actor_type="agent",
                            actor_id=None,
                            action="tool.executed",
                            resource_type="tool",
                            resource_id=tool_name,
                            outcome="success",
                            correlation_id=str(task["operation_id"]),
                            metadata={"step_id": step.get("step_id")},
                        )
                        step_results.append({"step_id": step.get("step_id"), "tool": tool_name, "ok": True, "output": tool_res.output})
                    except Exception as exc:
                        step_failed_error = str(exc)
                        plan = replan_on_failure(plan, str(step.get("step_id", "step-1")), step_failed_error)
                        break

                if aborted_status:
                    partial = {"partial_steps": step_results, "reason": aborted_status}
                    conn.execute(
                        """
                        UPDATE tasks
                        SET status = ?, result = ?, locked_by = NULL, lock_expires_at = NULL, updated_at = ?
                        WHERE id = ? AND tenant_id = ?
                        """,
                        (aborted_status, json.dumps(partial, ensure_ascii=False), utc_now(), task_id, tenant_id),
                    )
                    metrics.inc(f"tasks.{aborted_status}")
                    log_event(f"task.{aborted_status}", tenant_id=tenant_id, task_id=task_id, completed_steps=len(step_results))
                    enqueue_outbox_event(
                        conn,
                        tenant_id=tenant_id,
                        source="ai.tasks",
                        event_type=f"task.{aborted_status}.v1",
                        aggregate_type="task",
                        aggregate_id=task_id,
                        correlation_id=str(task["operation_id"]),
                        data={"task_id": task_id, "completed_steps": len(step_results)},
                    )
                    capture_event(
                        f"task_{aborted_status}",
                        str(task["created_by"]),
                        {"task_type": task["task_type"], "completed_steps": len(step_results)},
                    )
                    processed += 1
                    continue

                if step_failed_error:
                    attempts = int(task["attempt_count"]) + 1
                    max_attempts = int(task.get("max_attempts") or 3)
                    if attempts >= max_attempts:
                        conn.execute(
                            """
                            UPDATE tasks
                            SET status = 'failed', attempt_count = ?, plan_json = ?, error_detail = ?,
                                locked_by = NULL, lock_expires_at = NULL, updated_at = ?
                            WHERE id = ?
                            """,
                            (attempts, json.dumps(plan, ensure_ascii=False), json.dumps({"error": step_failed_error}), utc_now(), task_id),
                        )
                        q.push_dlq(tenant_id=tenant_id, task_id=task_id, reason="execution_error", payload={"step_results": step_results})
                        enqueue_outbox_event(
                            conn,
                            tenant_id=tenant_id,
                            source="ai.tasks",
                            event_type="task.failed.v1",
                            aggregate_type="task",
                            aggregate_id=task_id,
                            correlation_id=str(task["operation_id"]),
                            data={"task_id": task_id, "failure_class": "execution_error", "attempt_count": attempts},
                        )
                        metrics.inc("tasks.failed")
                        capture_event(
                            "task_failed",
                            str(task["created_by"]),
                            {"task_type": task["task_type"], "failure_class": "execution_error", "attempt_count": attempts},
                        )
                    else:
                        backoff = compute_backoff_seconds(attempts)
                        conn.execute(
                            """
                            UPDATE tasks
                            SET status = 'retrying', attempt_count = ?, plan_json = ?, next_retry_at = ?,
                                error_detail = ?, locked_by = NULL, lock_expires_at = NULL, updated_at = ?
                            WHERE id = ?
                            """,
                            (attempts, json.dumps(plan, ensure_ascii=False), _utc_plus_seconds(backoff), json.dumps({"error": step_failed_error}), utc_now(), task_id),
                        )
                        metrics.inc("tasks.retried")
                    log_event("task.step_failed", tenant_id=tenant_id, task_id=task_id, attempt=attempts, error=step_failed_error)
                    processed += 1
                    continue

                # Check tenant budget before model synthesis
                agent_spec = resolve_agent_for_task(task["task_type"])
                try:
                    budget_info = check_budget_before_execution(conn, tenant_id=tenant_id, estimated_cost_usd=0.001)
                except BudgetExceededError as b_exc:
                    conn.execute(
                        "UPDATE tasks SET status = 'failed', error_detail = ?, locked_by = NULL, lock_expires_at = NULL, updated_at = ? WHERE id = ?",
                        (json.dumps({"reason": str(b_exc)}), utc_now(), task_id),
                    )
                    enqueue_outbox_event(
                        conn,
                        tenant_id=tenant_id,
                        source="ai.tasks",
                        event_type="task.failed.v1",
                        aggregate_type="task",
                        aggregate_id=task_id,
                        correlation_id=str(task["operation_id"]),
                        data={"task_id": task_id, "failure_class": "budget_exceeded"},
                    )
                    metrics.inc("tasks.budget_blocked")
                    capture_event(
                        "task_failed",
                        str(task["created_by"]),
                        {"task_type": task["task_type"], "failure_class": "budget_exceeded"},
                    )
                    continue

                if router is not None:
                    synth = synthesize_with_agent(
                        agent=agent_spec,
                        tenant_id=tenant_id,
                        task_title=task["title"],
                        step_outputs=step_results,
                        router=router,
                        remaining_budget_usd=min(float(task["budget_max_usd"]) - float(task["cost_usd"]), budget_info["remaining_daily_usd"]),
                    )
                    total_tokens += int(synth["tokens_in"]) + int(synth["tokens_out"])
                    total_cost += float(synth["cost_usd"])
                    record_actual_usage(
                        conn,
                        tenant_id=tenant_id,
                        user_id=str(task["created_by"]),
                        project_id=str(task["project_id"]),
                        task_id=task_id,
                        agent_key=agent_spec.agent_key,
                        provider=synth["provider"],
                        model=synth["model"],
                        tokens_in=int(synth["tokens_in"]),
                        tokens_out=int(synth["tokens_out"]),
                        cost_usd=float(synth["cost_usd"]),
                        is_actual=bool(synth["is_actual_usage"]),
                    )
                    result_payload = {
                        "summary": synth["summary"],
                        "provider": synth["provider"],
                        "model": synth["model"],
                        "agent_key": synth["agent_key"],
                        "route_reason": synth["route_reason"],
                        "tokens_used": total_tokens,
                        "steps": step_results,
                    }
                else:
                    model_res = model_provider.generate(
                        prompt=f"{task['title']}: {json.dumps(task_input, ensure_ascii=False)}",
                        context={"steps": step_results},
                    )
                    total_tokens += model_res.tokens_used
                    total_cost += model_res.cost_usd
                    result_payload = {
                        "summary": model_res.content,
                        "model": model_res.model,
                        "tokens_used": total_tokens,
                        "steps": step_results,
                    }
                done_at = utc_now()
                conn.execute(
                    """
                    UPDATE tasks
                    SET status = 'completed', result = ?, plan_json = ?, attempt_count = attempt_count + 1,
                        cost_usd = cost_usd + ?, completed_at = ?, locked_by = NULL, lock_expires_at = NULL, updated_at = ?
                    WHERE id = ?
                    """,
                    (json.dumps(result_payload, ensure_ascii=False), json.dumps(plan, ensure_ascii=False), total_cost, done_at, done_at, task_id),
                )
                record_audit_event(
                    conn,
                    tenant_id=tenant_id,
                    actor_type="system",
                    actor_id=None,
                    action="task.completed",
                    resource_type="task",
                    resource_id=task_id,
                    outcome="success",
                    correlation_id=str(task["operation_id"]),
                    metadata={"cost_usd": total_cost, "worker_id": w_id},
                )
                enqueue_outbox_event(
                    conn,
                    tenant_id=tenant_id,
                    source="ai.tasks",
                    event_type="task.completed.v1",
                    aggregate_type="task",
                    aggregate_id=task_id,
                    correlation_id=str(task["operation_id"]),
                    data={"task_id": task_id, "cost_usd": total_cost},
                )
                metrics.inc("tasks.completed")
                capture_event(
                    "task_completed",
                    str(task["created_by"]),
                    {
                        "task_type": task["task_type"],
                        "cost_usd": round(total_cost, 6),
                        "tokens_used": total_tokens,
                    },
                )
                log_event("task.completed", tenant_id=tenant_id, task_id=task_id, worker_id=w_id, cost_usd=total_cost)
                processed += 1
    return processed


def _handle_outbox_domain_event(conn: DBConnection, *, tenant_id: str, event: dict[str, Any], event_id: str) -> bool:
    """Apply the local, idempotent user-facing effect for a supported domain event.

    Notification creation shares the inbox/outbox transaction, so a broker redelivery
    cannot create duplicate notifications or acknowledge an event before its effect commits.
    """
    event_type = str(event.get("type", "")).strip()
    data = event.get("data") if isinstance(event.get("data"), dict) else {}
    correlation_id = str(event.get("correlationid", ""))
    user_id: str | None = None
    resource_type = ""
    resource_id = ""
    title = ""
    body = ""

    task_titles = {
        "task.created.v1": "Task created",
        "task.planned.v1": "Task planned",
        "task.completed.v1": "Task completed",
        "task.failed.v1": "Task failed",
        "task.cancelled.v1": "Task cancelled",
        "task.expired.v1": "Task expired",
    }
    if event_type in task_titles:
        resource_type = "task"
        resource_id = str(data.get("task_id") or str(event.get("subject", "")).removeprefix("task/"))
        task = conn.execute(
            "SELECT id, created_by, title FROM tasks WHERE id = ? AND tenant_id = ?",
            (resource_id, tenant_id),
        ).fetchone()
        if task is None:
            raise ValueError("Task event references no task in its tenant")
        user_id = str(task["created_by"])
        title = task_titles[event_type]
        task_title = str(task["title"])[:180]
        if event_type == "task.failed.v1":
            body = f"Your task '{task_title}' failed. Open it to review the details."
        elif event_type == "task.completed.v1":
            body = f"Your task '{task_title}' completed successfully."
        elif event_type == "task.cancelled.v1":
            body = f"Your task '{task_title}' was cancelled."
        elif event_type == "task.expired.v1":
            body = f"Your task '{task_title}' expired."
        elif event_type == "task.planned.v1":
            body = f"Your task '{task_title}' has been planned."
        else:
            body = f"Your task '{task_title}' was created."
    elif event_type in {"approval.requested.v1", "approval.decided.v1"}:
        resource_type = "approval_request"
        resource_id = str(data.get("approval_id") or str(event.get("subject", "")).removeprefix("approval_request/"))
        approval = conn.execute(
            "SELECT id, project_id, task_id, agent_instance_id, risk_level FROM approval_requests WHERE id = ? AND tenant_id = ?",
            (resource_id, tenant_id),
        ).fetchone()
        if approval is None:
            raise ValueError("Approval event references no approval request in its tenant")
        user_id = None
        if approval["task_id"]:
            task = conn.execute(
                "SELECT created_by FROM tasks WHERE id = ? AND tenant_id = ?",
                (approval["task_id"], tenant_id),
            ).fetchone()
            user_id = str(task["created_by"]) if task else None
        if user_id is None and approval["agent_instance_id"]:
            agent = conn.execute(
                """SELECT d.created_by FROM agent_instances i
                   JOIN agent_definitions d ON d.id = i.definition_id AND d.tenant_id = i.tenant_id
                   WHERE i.id = ? AND i.tenant_id = ?""",
                (approval["agent_instance_id"], tenant_id),
            ).fetchone()
            user_id = str(agent["created_by"]) if agent else None
        if user_id is None:
            project = conn.execute(
                "SELECT owner_id FROM projects WHERE id = ? AND tenant_id = ?",
                (approval["project_id"], tenant_id),
            ).fetchone()
            user_id = str(project["owner_id"]) if project else None
        if user_id is None:
            raise ValueError("Approval event has no valid tenant-scoped notification recipient")
        if event_type == "approval.requested.v1":
            title = "Approval required"
            body = f"An action requires your approval (risk: {str(approval['risk_level'])[:32]})."
        else:
            decision = str(data.get("decision", "recorded"))[:32]
            title = "Approval decision recorded"
            body = f"Your approval request was {decision}."
    elif event_type == "agent.state_changed.v1":
        resource_type = "agent_instance"
        resource_id = str(data.get("instance_id") or str(event.get("subject", "")).removeprefix("agent_instance/"))
        agent = conn.execute(
            """SELECT d.created_by FROM agent_instances i
               JOIN agent_definitions d ON d.id = i.definition_id AND d.tenant_id = i.tenant_id
               WHERE i.id = ? AND i.tenant_id = ?""",
            (resource_id, tenant_id),
        ).fetchone()
        if agent is None:
            raise ValueError("Agent event references no agent instance in its tenant")
        user_id = str(agent["created_by"])
        old_state = str(data.get("from", "unknown"))[:32]
        new_state = str(data.get("to", "unknown"))[:32]
        title = "Agent state changed"
        body = f"Your agent changed state from {old_state} to {new_state}."
    elif event_type == "memory.candidate_created.v1":
        resource_type = "memory_item"
        resource_id = str(data.get("memory_item_id") or str(event.get("subject", "")).removeprefix("memory_item/"))
        memory = conn.execute(
            "SELECT owner_user_id FROM memory_items WHERE id = ? AND tenant_id = ?",
            (resource_id, tenant_id),
        ).fetchone()
        if memory is None:
            raise ValueError("Memory event references no memory item in its tenant")
        user_id = str(memory["owner_user_id"]) if memory["owner_user_id"] else None
        if user_id is None:
            return False
        title = "Memory candidate created"
        body = "A new memory candidate is ready for your review."
    else:
        # The inbox still records other versioned events; no user-facing effect is defined for them yet.
        return False

    payload = json.dumps(
        {
            "event_id": event_id,
            "event_type": event_type,
            "correlation_id": correlation_id,
            "resource_type": resource_type,
            "resource_id": resource_id,
        },
        ensure_ascii=False,
        separators=(",", ":"),
    )
    conn.execute(
        """INSERT INTO notifications
           (id, tenant_id, user_id, notification_type, title, body, payload, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT (id) DO NOTHING""",
        (event_id, tenant_id, user_id, event_type, title, body, payload, utc_now()),
    )
    return True

async def consume_outbox_message(message: Any) -> None:
    """Persist a tenant-scoped inbox receipt and outbox acknowledgement atomically."""
    parts = str(message.subject).split(".")
    if len(parts) != 3 or parts[:2] != ["a30", "events"]:
        raise ValueError("NATS event subject is outside the A30 tenant event namespace")

    tenant_id = str(UUID(parts[2]))
    event = json.loads(message.data.decode("utf-8"))
    if not isinstance(event, dict):
        raise ValueError("CloudEvent payload must be a JSON object")

    event_id = str(UUID(str(event.get("id", ""))))
    event_tenant_id = str(UUID(str(event.get("tenantid", ""))))
    if event_tenant_id != tenant_id:
        raise ValueError("CloudEvent tenant does not match its NATS subject")

    event_type = str(event.get("type", "")).strip()
    source = str(event.get("source", "")).strip()
    subject = str(event.get("subject", "")).strip()
    correlation_id = str(event.get("correlationid", "")).strip()
    if not all((event_type, source, subject, correlation_id)):
        raise ValueError("CloudEvent is missing required routing metadata")

    payload_json = json.dumps(event, ensure_ascii=False, separators=(",", ":"))
    with db_session(tenant_id=tenant_id) as conn:
        outbox_query = (
            "SELECT payload, consumer_acknowledged_at, dead_lettered_at "
            "FROM outbox_events WHERE id = ? AND tenant_id = ?"
        )
        if conn.dialect == "postgresql":
            # Serialize successful consumption against terminal dead-letter handling.
            outbox_query += " FOR UPDATE"
        outbox = conn.execute(outbox_query, (event_id, tenant_id)).fetchone()
        if outbox is None:
            raise ValueError("NATS event has no matching tenant outbox record")
        stored_payload = outbox["payload"]
        if isinstance(stored_payload, str):
            stored_payload = json.loads(stored_payload)
        if stored_payload != event:
            raise ValueError("NATS event payload does not match its durable outbox record")

        # A previously acknowledged or dead-lettered event may be redelivered after
        # a broker acknowledgement was lost. Do not re-apply its domain effect.
        if outbox["consumer_acknowledged_at"] is not None or outbox["dead_lettered_at"] is not None:
            return

        _handle_outbox_domain_event(conn, tenant_id=tenant_id, event=event, event_id=event_id)

        record_inbox_event(
            conn,
            consumer_name="a30-outbox-inbox-v1",
            tenant_id=tenant_id,
            event_id=event_id,
            event_type=event_type,
            source=source,
            subject=subject,
            correlation_id=correlation_id,
            payload_json=payload_json,
        )
        if outbox["consumer_acknowledged_at"] is None:
            if not acknowledge_outbox_event(conn, tenant_id=tenant_id, event_id=event_id):
                raise RuntimeError("Outbox acknowledgement could not be committed")


async def dead_letter_outbox_message(message: Any, error: Exception, delivery_count: int) -> None:
    """Persist a terminal consumer failure before allowing JetStream to acknowledge it."""
    parts = str(message.subject).split(".")
    if len(parts) != 3 or parts[:2] != ["a30", "events"]:
        raise ValueError("NATS event subject is outside the A30 tenant event namespace")

    tenant_id = str(UUID(parts[2]))
    payload_bytes = bytes(message.data)
    payload_text = payload_bytes.decode("utf-8", errors="replace")
    payload_sha256 = hashlib.sha256(payload_bytes).hexdigest()
    try:
        event = json.loads(payload_text)
    except (TypeError, ValueError):
        event = {}
    if not isinstance(event, dict):
        event = {}

    event_id = None
    try:
        event_id = str(UUID(str(event.get("id", ""))))
    except (TypeError, ValueError, AttributeError):
        event_id = None

    event_type = str(event.get("type", "")).strip()[:255]
    dedupe_key = event_id or f"sha256:{payload_sha256}"
    with db_session(tenant_id=tenant_id) as conn:
        outbox = None
        if event_id:
            query = (
                "SELECT payload, consumer_acknowledged_at, dead_lettered_at "
                "FROM outbox_events WHERE id = ? AND tenant_id = ?"
            )
            if conn.dialect == "postgresql":
                query += " FOR UPDATE"
            candidate = conn.execute(query, (event_id, tenant_id)).fetchone()
            if candidate and (
                candidate["consumer_acknowledged_at"] is not None
                or candidate["dead_lettered_at"] is not None
            ):
                return

            if candidate is not None:
                stored_payload = candidate["payload"]
                if isinstance(stored_payload, str):
                    try:
                        stored_payload = json.loads(stored_payload)
                    except (TypeError, ValueError):
                        stored_payload = None
                if stored_payload == event:
                    outbox = candidate
                else:
                    # A malformed or altered broker payload must never suppress the
                    # canonical outbox event merely because it reuses its event ID.
                    dedupe_key = f"sha256:{payload_sha256}"
                    log_event(
                        "outbox.dead_letter_source_mismatch",
                        tenant_id=tenant_id,
                        event_id=event_id,
                        payload_sha256=payload_sha256,
                    )

        record_dead_letter_event(
            conn,
            consumer_name="a30-outbox-inbox-v1",
            tenant_id=tenant_id,
            dedupe_key=dedupe_key,
            event_id=event_id,
            event_type=event_type,
            subject=str(message.subject),
            payload_text=payload_text,
            payload_sha256=payload_sha256,
            error_type=type(error).__name__,
            delivery_count=delivery_count,
        )
        if outbox is not None:
            updated = conn.execute(
                """
                UPDATE outbox_events
                SET dead_lettered_at = ?, last_error = ?
                WHERE id = ? AND tenant_id = ?
                  AND consumer_acknowledged_at IS NULL AND dead_lettered_at IS NULL
                """,
                (utc_now(), "consumer_permanent_failure", event_id, tenant_id),
            )
            if updated.rowcount != 1:
                raise RuntimeError("Outbox dead-letter state could not be committed")


async def dispatch_outbox_events_async(
    event_bus: NatsJetStreamEventBus | None = None,
    *,
    require_broker: bool = False,
) -> int:
    """Publish due outbox rows to JetStream, replaying until the inbox commits an acknowledgement."""
    dispatched = 0
    broker_up = event_bus is not None and event_bus.connected
    local_sink_allowed = (
        event_bus is None
        and not settings.is_production
        and not require_broker
        and not os.getenv("NATS_URL", "").strip()
        and os.getenv("A30_ALLOW_LOCAL_EVENT_SINK", "").strip().lower() in {"1", "true", "yes"}
    )

    for tenant_id in _active_tenant_ids():
        with db_session(tenant_id=tenant_id) as conn:
            now = utc_now()
            query = """
                SELECT * FROM outbox_events
                WHERE tenant_id = ? AND consumer_acknowledged_at IS NULL
                  AND dead_lettered_at IS NULL AND next_attempt_at <= ?
                ORDER BY created_at ASC LIMIT 50
            """
            if conn.dialect == "postgresql":
                query += " FOR UPDATE SKIP LOCKED"
            events = conn.execute(query, (tenant_id, now)).fetchall()
            for ev in events:
                payload_str = ev["payload"] if isinstance(ev["payload"], str) else json.dumps(ev["payload"], ensure_ascii=False)
                message_id = None
                if broker_up:
                    try:
                        message_id = await event_bus.publish_event(
                            tenant_id=tenant_id,
                            event_id=str(ev["id"]),
                            event_type=str(ev["event_type"]),
                            payload_json=payload_str,
                        )
                    except Exception as exc:
                        log_event(
                            "outbox.nats_publish_failed",
                            tenant_id=tenant_id,
                            event_type=str(ev["event_type"]),
                            error_type=type(exc).__name__,
                        )

                if message_id:
                    attempts = int(ev["attempts"]) + 1
                    next_attempt_at = _utc_plus_seconds(compute_backoff_seconds(attempts))
                    updated = conn.execute(
                        """
                        UPDATE outbox_events
                        SET published_at = ?, stream_message_id = ?, attempts = ?,
                            next_attempt_at = ?, last_error = NULL
                        WHERE id = ? AND tenant_id = ?
                          AND consumer_acknowledged_at IS NULL AND dead_lettered_at IS NULL
                        """,
                        (now, message_id, attempts, next_attempt_at, ev["id"], tenant_id),
                    )
                    if updated.rowcount == 1:
                        dispatched += 1
                        metrics.inc("outbox.published")
                    continue

                if local_sink_allowed:
                    updated = conn.execute(
                        """
                        UPDATE outbox_events
                        SET published_at = ?, consumer_acknowledged_at = ?, attempts = attempts + 1,
                            stream_message_id = NULL, last_error = NULL
                        WHERE id = ? AND tenant_id = ?
                          AND consumer_acknowledged_at IS NULL AND dead_lettered_at IS NULL
                        """,
                        (now, now, ev["id"], tenant_id),
                    )
                    if updated.rowcount == 1:
                        dispatched += 1
                    continue

                attempts = int(ev["attempts"]) + 1
                conn.execute(
                    """
                    UPDATE outbox_events
                    SET attempts = ?, next_attempt_at = ?, last_error = ?
                    WHERE id = ? AND tenant_id = ?
                          AND consumer_acknowledged_at IS NULL AND dead_lettered_at IS NULL
                    """,
                    (
                        attempts,
                        _utc_plus_seconds(compute_backoff_seconds(attempts)),
                        "nats_jetstream_unavailable",
                        ev["id"],
                        tenant_id,
                    ),
                )
                metrics.inc("outbox.retry_scheduled")
    return dispatched


def dispatch_outbox_events(
    queue: RedisTaskQueue | None = None,
    *,
    event_bus: NatsJetStreamEventBus | None = None,
    require_broker: bool = False,
) -> int:
    """Synchronous test/maintenance wrapper around the async JetStream dispatcher."""
    _ = queue  # Redis remains the task queue; it is no longer the event transport.
    return asyncio.run(dispatch_outbox_events_async(event_bus=event_bus, require_broker=require_broker))

def check_stale_agent_heartbeats() -> int:
    marked = 0
    cutoff = (datetime.now(timezone.utc) - timedelta(seconds=settings.heartbeat_stale_seconds)).isoformat().replace("+00:00", "Z")
    for tenant_id in _active_tenant_ids():
        with db_session(tenant_id=tenant_id) as conn:
            stale = conn.execute(
                "SELECT id, tenant_id, operation_id FROM agent_instances WHERE tenant_id = ? AND state = 'running' AND last_heartbeat_at < ?",
                (tenant_id, cutoff),
            ).fetchall()
            now = utc_now()
            for row in stale:
                updated = conn.execute(
                    """
                    UPDATE agent_instances
                    SET state = 'degraded', updated_at = ?
                    WHERE id = ? AND tenant_id = ? AND state = 'running'
                      AND last_heartbeat_at < ?
                    """,
                    (now, row["id"], tenant_id, cutoff),
                )
                # A heartbeat may arrive after the stale-row scan. Only emit a
                # state-change event if this worker actually won the transition.
                if updated.rowcount != 1:
                    continue
                enqueue_outbox_event(
                    conn,
                    tenant_id=tenant_id,
                    source="ai.agents",
                    event_type="agent.state_changed.v1",
                    aggregate_type="agent_instance",
                    aggregate_id=str(row["id"]),
                    correlation_id=str(row["operation_id"] or uuid4()),
                    data={"instance_id": str(row["id"]), "from": "running", "to": "degraded", "reason": "heartbeat_timeout"},
                )
                marked += 1
    return marked


async def run_forever(stop_event: asyncio.Event | None = None) -> None:
    validate_security_config()
    init_db()
    q = RedisTaskQueue()
    event_bus = NatsJetStreamEventBus(require_tls=settings.is_production)
    stop = stop_event or asyncio.Event()
    loop = asyncio.get_running_loop()
    installed_signals: list[signal.Signals] = []
    for signum in (signal.SIGTERM, signal.SIGINT):
        try:
            loop.add_signal_handler(signum, stop.set)
            installed_signals.append(signum)
        except (NotImplementedError, RuntimeError):
            # Tests and non-POSIX event loops can stop the worker through stop_event.
            pass

    provider_name = os.getenv("MODEL_PROVIDER", settings.model_provider).strip().lower()
    log_event(
        "worker.started",
        worker_id=f"worker-{os.getpid()}",
        provider=provider_name,
        redis_configured=bool(os.getenv("REDIS_URL", "").strip()),
        nats_configured=event_bus.configured,
        poll_interval_seconds=settings.worker_poll_interval,
    )
    last_heartbeat = 0.0
    last_nats_connect_attempt = -30.0
    try:
        while not stop.is_set():
            try:
                now_monotonic = time.monotonic()
                if (
                    event_bus.configured
                    and not event_bus.connected
                    and now_monotonic - last_nats_connect_attempt >= 30
                ):
                    last_nats_connect_attempt = now_monotonic
                    try:
                        await event_bus.connect(create_stream=not settings.is_production)
                    except Exception as exc:
                        log_event("worker.nats_connect_failed", error_type=type(exc).__name__)

                processed = process_pending_tasks(queue=q)
                if event_bus.connected:
                    dispatched = await dispatch_outbox_events_async(
                        event_bus=event_bus,
                        require_broker=settings.is_production,
                    )
                    consumed = await event_bus.consume_batch(
                        consume_outbox_message,
                        limit=10,
                        dead_letter_handler=dead_letter_outbox_message,
                        max_delivery_attempts=5,
                    )
                else:
                    dispatched = await dispatch_outbox_events_async(
                        event_bus=None,
                        require_broker=settings.is_production,
                    )
                    consumed = 0

                stale_agents = check_stale_agent_heartbeats()
                now = time.monotonic()
                if processed or dispatched or consumed or stale_agents or now - last_heartbeat >= 60:
                    log_event(
                        "worker.heartbeat",
                        worker_id=f"worker-{os.getpid()}",
                        processed_tasks=processed,
                        dispatched_events=dispatched,
                        consumed_events=consumed,
                        stale_agents_marked=stale_agents,
                    )
                    last_heartbeat = now
            except Exception as exc:
                log_event(
                    "worker.loop_failed",
                    worker_id=f"worker-{os.getpid()}",
                    error_type=type(exc).__name__,
                )

            if not stop.is_set():
                try:
                    await asyncio.wait_for(
                        stop.wait(),
                        timeout=max(0.05, float(settings.worker_poll_interval)),
                    )
                except asyncio.TimeoutError:
                    pass
    finally:
        for signum in installed_signals:
            loop.remove_signal_handler(signum)
        try:
            await event_bus.close()
        except Exception as exc:
            log_event("worker.shutdown_failed", error_type=type(exc).__name__)
        log_event("worker.stopped", worker_id=f"worker-{os.getpid()}")


if __name__ == "__main__":
    asyncio.run(run_forever())
