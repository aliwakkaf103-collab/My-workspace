"""M11 slice 1: GET /api/v1/usage/forecast, an advisory month-end cost projection.

Plain moving average over actual usage_records, no libraries. Every number ships with
its basis (window, days with spend, sample size) and a confidence label, because a
forecast on little data looks precise and is not. Read-only; never changes a budget.
"""
from __future__ import annotations

import calendar
import math
from datetime import date, datetime, timedelta, timezone
from typing import Any

from fastapi import Depends, Request

from app.db import db_session
from app.deps import require_perm
from app.envelope import ok_response
from domain import TenantContext

WINDOW_DAYS = 7
DEFAULT_MONTHLY_LIMIT_USD = 200.0


def _confidence(days_with_spend: int) -> str:
    if days_with_spend >= 5:
        return "medium"
    return "low"


def compute_forecast(daily: dict[str, float], today: date, monthly_limit_usd: float) -> dict[str, Any]:
    """daily maps ISO date -> actual spend; missing days count as zero."""
    window = [(today - timedelta(days=i)).isoformat() for i in range(WINDOW_DAYS - 1, -1, -1)]
    window_costs = [float(daily.get(d, 0.0)) for d in window]
    avg = sum(window_costs) / WINDOW_DAYS
    days_with_spend = sum(1 for c in window_costs if c > 0)
    month_prefix = today.strftime("%Y-%m")
    mtd = sum(float(v) for k, v in daily.items() if k.startswith(month_prefix) and k <= today.isoformat())
    days_in_month = calendar.monthrange(today.year, today.month)[1]
    remaining = days_in_month - today.day
    projected = mtd + avg * remaining
    exhausts_on: str | None = None
    if monthly_limit_usd > 0 and mtd < monthly_limit_usd <= projected and avg > 0:
        days_needed = math.ceil((monthly_limit_usd - mtd) / avg)
        exhausts_on = (today + timedelta(days=min(days_needed, remaining))).isoformat()
    return {
        "month": month_prefix,
        "month_to_date_usd": round(mtd, 6),
        "avg_daily_usd": round(avg, 6),
        "projected_month_end_usd": round(projected, 6),
        "monthly_limit_usd": monthly_limit_usd,
        "projected_pct_of_limit": round(projected / monthly_limit_usd * 100, 1) if monthly_limit_usd > 0 else None,
        "would_exceed_limit": bool(monthly_limit_usd > 0 and projected > monthly_limit_usd),
        "limit_reached_on": exhausts_on,
        "basis": {
            "method": "moving_average",
            "window_days": WINDOW_DAYS,
            "days_with_spend": days_with_spend,
            "remaining_days_in_month": remaining,
            "confidence": _confidence(days_with_spend),
            "advisory": True,
        },
    }


def register_cost_forecast(app) -> None:
    @app.get("/api/v1/usage/forecast", summary="Advisory month-end cost forecast", tags=["Usage"])
    def usage_forecast(request: Request, ctx: TenantContext = Depends(require_perm("usage:read"))):
        today = datetime.now(timezone.utc).date()
        since = date(today.year, today.month, 1)
        since = min(since, today - timedelta(days=WINDOW_DAYS - 1)).isoformat()
        with db_session(tenant_id=ctx.tenant_id) as conn:
            rows = conn.execute(
                "SELECT cost_usd, created_at FROM usage_records WHERE tenant_id = ? AND is_actual = ? AND created_at >= ?",
                (ctx.tenant_id, True if conn.dialect == "postgresql" else 1, since),
            ).fetchall()
            budget = conn.execute("SELECT monthly_limit_usd FROM tenant_budgets WHERE tenant_id = ?", (ctx.tenant_id,)).fetchone()
        daily: dict[str, float] = {}
        for r in rows:
            day = str(r["created_at"])[:10]
            daily[day] = daily.get(day, 0.0) + float(r["cost_usd"])
        limit = float(budget["monthly_limit_usd"]) if budget else DEFAULT_MONTHLY_LIMIT_USD
        return ok_response(request, compute_forecast(daily, today, limit))
