"""S05-S07: session list, revoke one session, logout-all. Kept out of main.py on purpose.

A "session" is one refresh-token family (family_id). Rotation inserts a new row in the same
family, so created = oldest row, last_used = newest row, active = any unrevoked, unexpired row.
"""
from __future__ import annotations

from typing import Any

from fastapi import Depends, FastAPI, Request

from app.db import db_session, utc_now
from app.deps import ApiError, TenantContext, get_current_context
from app.envelope import ok_response
from app.helpers import is_past, iso_ts, record_audit_event, require_uuid
from app.security import hash_token

MAX_ROWS = 2000


def _current_family(conn: Any, request: Request, tenant_id: str, user_id: str) -> str | None:
    raw = request.cookies.get("ai_refresh_token")
    if not raw:
        return None
    row = conn.execute(
        "SELECT family_id FROM refresh_tokens WHERE token_hash = ? AND tenant_id = ? AND user_id = ?",
        (hash_token(raw), tenant_id, user_id),
    ).fetchone()
    return str(row["family_id"]) if row else None


def list_active_sessions(conn: Any, tenant_id: str, user_id: str, current_family: str | None) -> list[dict[str, Any]]:
    rows = conn.execute(
        "SELECT family_id, device_id, created_at, expires_at, revoked_at FROM refresh_tokens "
        "WHERE tenant_id = ? AND user_id = ? ORDER BY created_at DESC LIMIT ?",
        (tenant_id, user_id, MAX_ROWS),
    ).fetchall()
    fams: dict[str, dict[str, Any]] = {}
    for r in rows:
        fid = str(r["family_id"])
        f = fams.setdefault(fid, {"id": fid, "device_id": None, "created_at": None, "last_used_at": None, "active": False})
        created = iso_ts(r["created_at"])
        if f["last_used_at"] is None or created > f["last_used_at"]:
            f["last_used_at"] = created
        if f["created_at"] is None or created < f["created_at"]:
            f["created_at"] = created
        if r["device_id"] and not f["device_id"]:
            f["device_id"] = str(r["device_id"])
        if r["revoked_at"] is None and not is_past(r["expires_at"]):
            f["active"] = True
    out = [{**f, "current": f["id"] == current_family} for f in fams.values() if f["active"]]
    for f in out:
        del f["active"]
    out.sort(key=lambda f: f["last_used_at"] or "", reverse=True)
    return out


def revoke_family(conn: Any, tenant_id: str, user_id: str, family_id: str) -> int:
    res = conn.execute(
        "UPDATE refresh_tokens SET revoked_at = ? WHERE tenant_id = ? AND user_id = ? AND family_id = ? AND revoked_at IS NULL",
        (utc_now(), tenant_id, user_id, family_id),
    )
    return int(res.rowcount or 0)


def get_sessions(request: Request, ctx: TenantContext = Depends(get_current_context)):
    with db_session(tenant_id=ctx.tenant_id) as conn:
        current = _current_family(conn, request, ctx.tenant_id, ctx.user_id)
        items = list_active_sessions(conn, ctx.tenant_id, ctx.user_id, current)
    return ok_response(request, {"items": items})


def delete_session(session_id: str, request: Request, ctx: TenantContext = Depends(get_current_context)):
    """S06: revoke one of MY sessions. Unknown, foreign or already-revoked ids are a 404 (no existence leak)."""
    fid = require_uuid(session_id, "session_id")
    with db_session(tenant_id=ctx.tenant_id) as conn:
        current = _current_family(conn, request, ctx.tenant_id, ctx.user_id)
        if revoke_family(conn, ctx.tenant_id, ctx.user_id, fid) == 0:
            raise ApiError(404, "NOT_FOUND", "Session not found")
        record_audit_event(
            conn,
            tenant_id=ctx.tenant_id,
            actor_type="user",
            actor_id=ctx.user_id,
            action="auth.session.revoked",
            resource_type="session",
            resource_id=fid,
            outcome="success",
            correlation_id=ctx.correlation_id,
        )
    return ok_response(request, {"status": "revoked", "id": fid, "was_current": fid == current})


def register_sessions(app: FastAPI) -> None:
    app.get("/api/v1/auth/sessions", summary="List my active sessions", tags=["Auth"])(get_sessions)
    app.delete("/api/v1/auth/sessions/{session_id}", summary="Revoke one of my sessions", tags=["Auth"])(delete_session)
