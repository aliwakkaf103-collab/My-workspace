from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from app.db import DBConnection
from app.helpers import record_audit_event, utc_now
from app.observability import log_event, metrics


class BudgetExceededError(RuntimeError):
    pass


def get_or_create_budget(conn: DBConnection, tenant_id: str) -> dict[str, Any]:
    row = conn.execute("SELECT * FROM tenant_budgets WHERE tenant_id = ?", (tenant_id,)).fetchone()
    if row:
        out = dict(row)
        # psycopg returns uuid columns as UUID objects; the create path below
        # returns plain strings, so normalize for a consistent contract.
        for key in ("id", "tenant_id"):
            if key in out and out[key] is not None:
                out[key] = str(out[key])
        return out
    bid = str(uuid4())
    now = utc_now()
    conn.execute(
        """
        INSERT INTO tenant_budgets (id, tenant_id, daily_limit_usd, monthly_limit_usd, warn_threshold_pct, critical_threshold_pct, updated_at)
        VALUES (?, ?, 10.0, 200.0, 70, 90, ?)
        """,
        (bid, tenant_id, now),
    )
    return {
        "id": bid,
        "tenant_id": tenant_id,
        "daily_limit_usd": 10.0,
        "monthly_limit_usd": 200.0,
        "warn_threshold_pct": 70,
        "critical_threshold_pct": 90,
        "updated_at": now,
    }


def get_spend_summary(conn: DBConnection, tenant_id: str) -> dict[str, float]:
    now = datetime.now(timezone.utc)
    day_prefix = now.strftime("%Y-%m-%d")
    month_prefix = now.strftime("%Y-%m")

    rows = conn.execute(
        "SELECT cost_usd, created_at FROM usage_records WHERE tenant_id = ? AND is_actual = ?",
        (tenant_id, True if conn.dialect == "postgresql" else 1),
    ).fetchall()

    daily = 0.0
    monthly = 0.0
    for r in rows:
        ts = str(r["created_at"])
        cost = float(r["cost_usd"])
        if ts.startswith(month_prefix):
            monthly += cost
        if ts.startswith(day_prefix):
            daily += cost
    return {"daily_spend_usd": round(daily, 6), "monthly_spend_usd": round(monthly, 6)}


def check_budget_before_execution(conn: DBConnection, *, tenant_id: str, estimated_cost_usd: float = 0.0) -> dict[str, Any]:
    budget = get_or_create_budget(conn, tenant_id)
    spend = get_spend_summary(conn, tenant_id)
    daily_limit = float(budget["daily_limit_usd"])
    monthly_limit = float(budget["monthly_limit_usd"])

    if spend["daily_spend_usd"] + estimated_cost_usd > daily_limit:
        metrics.inc("budget.daily_exceeded")
        raise BudgetExceededError(f"Daily budget limit (${daily_limit:.2f}) exceeded")
    if spend["monthly_spend_usd"] + estimated_cost_usd > monthly_limit:
        metrics.inc("budget.monthly_exceeded")
        raise BudgetExceededError(f"Monthly budget limit (${monthly_limit:.2f}) exceeded")

    daily_pct = (spend["daily_spend_usd"] / daily_limit) * 100.0 if daily_limit > 0 else 0.0
    monthly_pct = (spend["monthly_spend_usd"] / monthly_limit) * 100.0 if monthly_limit > 0 else 0.0
    max_pct = max(daily_pct, monthly_pct)

    alert = None
    if max_pct >= float(budget["critical_threshold_pct"]):
        alert = "critical"
    elif max_pct >= float(budget["warn_threshold_pct"]):
        alert = "warning"

    if alert:
        log_event("budget.threshold_alert", tenant_id=tenant_id, level=alert, usage_pct=round(max_pct, 2))
        metrics.inc(f"budget.alert_{alert}")

    return {
        **spend,
        "daily_limit_usd": daily_limit,
        "monthly_limit_usd": monthly_limit,
        "remaining_daily_usd": round(max(0.0, daily_limit - spend["daily_spend_usd"]), 6),
        "remaining_monthly_usd": round(max(0.0, monthly_limit - spend["monthly_spend_usd"]), 6),
        "alert": alert,
    }


def record_actual_usage(
    conn: DBConnection,
    *,
    tenant_id: str,
    user_id: str | None,
    project_id: str | None,
    task_id: str | None,
    agent_key: str,
    provider: str,
    model: str,
    tokens_in: int,
    tokens_out: int,
    cost_usd: float,
    is_actual: bool = True,
) -> str:
    rec_id = str(uuid4())
    now = utc_now()
    actual_val = is_actual if conn.dialect == "postgresql" else int(is_actual)
    conn.execute(
        """
        INSERT INTO usage_records
            (id, tenant_id, user_id, project_id, task_id, agent_key, provider, model, tokens_in, tokens_out, cost_usd, is_actual, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (rec_id, tenant_id, user_id, project_id, task_id, agent_key, provider, model, tokens_in, tokens_out, cost_usd, actual_val, now),
    )
    record_audit_event(
        conn,
        tenant_id=tenant_id,
        actor_type="system",
        actor_id=user_id,
        action="usage.recorded",
        resource_type="usage_record",
        resource_id=rec_id,
        outcome="success",
        metadata={"provider": provider, "model": model, "tokens_in": tokens_in, "tokens_out": tokens_out, "cost_usd": cost_usd, "is_actual": is_actual},
    )
    metrics.inc("usage.tokens_in", tokens_in)
    metrics.inc("usage.tokens_out", tokens_out)
    return rec_id
