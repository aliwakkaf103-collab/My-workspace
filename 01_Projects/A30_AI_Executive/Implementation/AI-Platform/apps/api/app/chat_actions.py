"""Conversational task and plan tools for the owner's Telegram chat (stage 2).

Gemini only proposes {tool, args}. This module owns the allowlist: unknown tools and bad args are refused, every call goes
through the same handlers and audit log as the web API, and outward or destructive tools wait for an explicit yes.
"""
from __future__ import annotations

import json
from typing import Any
from uuid import uuid4

from app.db import db_session
from app.deps import ApiError
from app.helpers import record_audit_event
from domain import AutonomyLevel, TenantContext

# name -> (args help, needs_confirm)
TOOLS: dict[str, tuple[str, bool]] = {
    "task.list": ('{"status": optional one of pending|running|completed|failed|cancelled|blocked, "limit": 1-15}', False),
    "task.get": ('{"ref": task id prefix or part of the title}', False),
    "task.create": ('{"title": str, "priority": 1-5 optional, "notes": str optional}', False),
    "task.retry": ('{"ref": task id prefix or part of the title}', False),
    "task.cancel": ('{"ref": task id prefix or part of the title}', True),
    "plan.preview": ('{"prompt": str}  (shows the plan A30 would make, creates nothing)', False),
}
TOOLS_PROMPT = " ".join(f"{k} {v[0]};" for k, v in TOOLS.items()) + " "


def needs_confirm(calls: list[dict[str, Any]]) -> bool:
    return any(TOOLS.get(str(c.get("tool")), ("", False))[1] for c in calls)


def describe(calls: list[dict[str, Any]]) -> str:
    return "; ".join(f"{c.get('tool')} {json.dumps(c.get('args') or {}, ensure_ascii=False)[:120]}" for c in calls)


def _body(resp: Any) -> dict[str, Any]:
    try:
        return json.loads(resp.body)["data"]
    except Exception:  # noqa: BLE001
        return {}


def _resolve(ctx: TenantContext, ref: Any) -> tuple[dict[str, Any] | None, str | None]:
    ref = str(ref or "").strip()
    if len(ref) < 2:
        return None, "Which task? Give me its title or id."
    with db_session(tenant_id=ctx.tenant_id) as conn:
        rows = [dict(r) for r in conn.execute(
            "SELECT id, title, status FROM tasks WHERE tenant_id = ? AND (id LIKE ? OR LOWER(title) LIKE ?) ORDER BY created_at DESC LIMIT 6",
            (ctx.tenant_id, ref.lower() + "%", "%" + ref.lower() + "%"),
        ).fetchall()]
    if not rows:
        return None, f"I found no task matching '{ref[:60]}'."
    if len(rows) > 1:
        return None, "More than one task matches, which one? " + " | ".join(f"{r['id'][:8]} {r['title'][:40]} ({r['status']})" for r in rows[:5])
    return rows[0], None


def run_call(request: Any, ctx: TenantContext, call: dict[str, Any]) -> str:
    from app import tasks_api
    from app.services.planner import build_execution_plan
    from contracts import TaskCancelRequest, TaskCreateRequest
    from domain.intent import parse_intent

    tool = str(call.get("tool"))
    args = call.get("args") if isinstance(call.get("args"), dict) else {}
    if tool not in TOOLS:
        return f"{tool}: not allowed"
    try:
        if tool == "task.list":
            status = args.get("status")
            limit = max(1, min(15, int(args.get("limit") or 8)))
            with db_session(tenant_id=ctx.tenant_id) as conn:
                q, p = "SELECT id, title, status, priority FROM tasks WHERE tenant_id = ?", [ctx.tenant_id]
                if status:
                    q += " AND status = ?"
                    p.append(str(status)[:30])
                rows = conn.execute(q + " ORDER BY created_at DESC LIMIT ?", p + [limit]).fetchall()
            return "\n".join(f"- {r['id'][:8]} {r['title'][:60]} [{r['status']}]" for r in rows) or "No tasks."
        if tool == "task.get":
            t, err = _resolve(ctx, args.get("ref"))
            if err:
                return err
            with db_session(tenant_id=ctx.tenant_id) as conn:
                r = conn.execute("SELECT title, status, priority, created_at, result FROM tasks WHERE id = ?", (t["id"],)).fetchone()
            return f"{r['title']}\nstatus: {r['status']}, priority {r['priority']}, created {str(r['created_at'])[:16]}\n{str(r['result'] or '')[:600]}"
        if tool == "task.create":
            with db_session(tenant_id=ctx.tenant_id) as conn:
                proj = conn.execute("SELECT id FROM projects WHERE tenant_id = ? ORDER BY created_at LIMIT 1", (ctx.tenant_id,)).fetchone()
            if not proj:
                return "Your account has no project yet."
            body = TaskCreateRequest(project_id=str(proj["id"]), title=str(args.get("title") or "")[:300], priority=int(args.get("priority") or 3),
                                     input={"source": "telegram", "notes": str(args.get("notes") or "")[:2000]})
            d = _body(tasks_api._create_task(request, body, None, ctx))
            return f"Task created: {body.title} ({str(d.get('id', ''))[:8]}, {d.get('status')})"
        if tool in ("task.retry", "task.cancel"):
            t, err = _resolve(ctx, args.get("ref"))
            if err:
                return err
            if tool == "task.retry":
                tasks_api._retry_task(request, t["id"], ctx)
                return f"Retry queued: {t['title'][:60]}"
            tasks_api._cancel_task(request, t["id"], TaskCancelRequest(reason="cancelled from Telegram"), ctx)
            return f"Cancelled: {t['title'][:60]}"
        if tool == "plan.preview":
            parsed = parse_intent(str(args.get("prompt") or "")[:1000])
            plan = build_execution_plan(parsed, scope="telegram", autonomy_level=AutonomyLevel.L1_SUGGEST, remaining_budget=0.0)
            return "Plan preview: " + json.dumps(plan.to_dict(), ensure_ascii=False, default=str)[:900]
    except ApiError as exc:
        return f"{tool}: {str(exc.message if hasattr(exc, 'message') else exc)[:120]}"
    except Exception as exc:  # noqa: BLE001
        return f"{tool}: failed ({type(exc).__name__})"
    return f"{tool}: not allowed"


def run_calls(request: Any, ctx: TenantContext, calls: list[dict[str, Any]], source: str) -> str:
    out = [run_call(request, ctx, c) for c in calls]
    with db_session(tenant_id=ctx.tenant_id) as conn:
        record_audit_event(conn, tenant_id=ctx.tenant_id, actor_type="user", actor_id=ctx.user_id, action="chat.action", resource_type="chat",
                           resource_id=source, outcome="success", correlation_id=ctx.correlation_id, trace_id=ctx.trace_id,
                           metadata={"calls": describe(calls)[:1000]})
    return "\n".join(out)
