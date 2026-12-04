"""Conservative sweep of long-expired credential and replay rows.

Deletes only rows whose expires_at is older than a safety margin (default 14 days),
so nothing that can still be used, retried or investigated right after expiry is touched.
Rows that are merely used or revoked but not yet expired are left alone (refresh-token
reuse detection reads them). Each table is capped per run, so a first run on a big
table cannot hold a long lock. dry_run only counts.

Tables: refresh_tokens, oauth_states, idempotency_records (tenant RLS, swept per tenant),
email_login_codes, password_reset_tokens (no RLS, swept once).
"""
from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Any

from app.db import db_session

MARGIN_DAYS = max(1, int(os.getenv("A30_CREDENTIAL_SWEEP_MARGIN_DAYS", "14")))
BATCH_LIMIT = 5000
TENANT_TABLES = ("refresh_tokens", "oauth_states", "idempotency_records")
GLOBAL_TABLES = ("email_login_codes", "password_reset_tokens")


def _sweep_table(conn: Any, table: str, cutoff: str, dry_run: bool) -> int:
    if dry_run:
        row = conn.execute(f"SELECT COUNT(*) AS n FROM {table} WHERE expires_at < ?", (cutoff,)).fetchone()
        return min(int(row["n"]), BATCH_LIMIT)
    return int(
        conn.execute(
            f"DELETE FROM {table} WHERE id IN (SELECT id FROM {table} WHERE expires_at < ? LIMIT {BATCH_LIMIT})",
            (cutoff,),
        ).rowcount
    )


def sweep_expired_credentials(*, dry_run: bool = True, margin_days: int = MARGIN_DAYS) -> dict[str, Any]:
    margin_days = max(1, int(margin_days))
    cutoff = (datetime.now(timezone.utc) - timedelta(days=margin_days)).isoformat().replace("+00:00", "Z")
    report: dict[str, Any] = {"dry_run": dry_run, "margin_days": margin_days, "cutoff": cutoff, "deleted": {}}
    totals = {t: 0 for t in (*TENANT_TABLES, *GLOBAL_TABLES)}
    with db_session() as conn:
        tenant_ids = [str(r["id"]) for r in conn.execute("SELECT id FROM tenants").fetchall()]
        for table in GLOBAL_TABLES:
            totals[table] += _sweep_table(conn, table, cutoff, dry_run)
    for tid in tenant_ids:
        with db_session(tenant_id=tid) as conn:
            for table in TENANT_TABLES:
                totals[table] += _sweep_table(conn, table, cutoff, dry_run)
    report["deleted"] = totals
    report["total"] = sum(totals.values())
    return report


# ---- In-API timer (free tier has no worker service) ----------------------------------
# Opt-in: A30_CREDENTIAL_SWEEP_IN_API=1 starts one daemon thread in the API process.
# It waits INITIAL_DELAY, then runs once per interval while the process is awake.
# Default is a dry run (counts only). Real deletion needs A30_CREDENTIAL_SWEEP_APPLY=1.
INITIAL_DELAY_SECONDS = float(os.getenv("A30_CREDENTIAL_SWEEP_INITIAL_DELAY_SECONDS", "120"))
IN_API_INTERVAL_SECONDS = float(os.getenv("A30_CREDENTIAL_SWEEP_INTERVAL_SECONDS", "86400"))
_thread_started = False


def run_sweep_once_safely() -> dict[str, Any] | None:
    from app.observability import log_event

    apply = os.getenv("A30_CREDENTIAL_SWEEP_APPLY", "").strip() == "1"
    try:
        report = sweep_expired_credentials(dry_run=not apply)
        log_event("api.credential_sweep", applied=apply, total=int(report["total"]), **{f"n_{k}": v for k, v in report["deleted"].items()})
        return report
    except Exception as exc:  # noqa: BLE001 - must never affect the API
        log_event("api.credential_sweep_failed", error_type=type(exc).__name__)
        return None


def start_in_api_sweeper() -> bool:
    """Start the timer thread once if enabled. Returns True when a thread was started."""
    global _thread_started
    if _thread_started or os.getenv("A30_CREDENTIAL_SWEEP_IN_API", "").strip() != "1":
        return False
    import threading
    import time

    def _loop() -> None:
        time.sleep(max(0.0, INITIAL_DELAY_SECONDS))
        while True:
            run_sweep_once_safely()
            time.sleep(max(300.0, IN_API_INTERVAL_SECONDS))

    _thread_started = True
    threading.Thread(target=_loop, name="credential-sweep", daemon=True).start()
    return True
