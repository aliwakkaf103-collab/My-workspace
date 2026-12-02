"""Owner-only account purge (PostgreSQL): removes a user and any tenant they alone belong to.

FORCE-RLS tables hide other tenants' rows, so each tenant is purged inside a
tenant-scoped context. Tables are discovered from information_schema and
deleted with savepoints in repeated passes so foreign-key order never matters.
"""
from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger("a30.api")

MAX_PASSES = 8


def _tables_with_column(conn: Any, column: str) -> list[str]:
    rows = conn.execute(
        """
        SELECT c.table_name FROM information_schema.columns c
        JOIN information_schema.tables t ON t.table_schema = c.table_schema AND t.table_name = c.table_name
        WHERE c.table_schema = 'public' AND c.column_name = ? AND t.table_type = 'BASE TABLE'
        """,
        (column,),
    ).fetchall()
    return sorted(str(r["table_name"]) for r in rows)


def _delete_where(conn: Any, tables: list[str], column: str, value: str) -> list[str]:
    """Delete rows; return tables that still failed (FK order)."""
    pending: list[str] = []
    for table in tables:
        conn.execute("SAVEPOINT purge_sp")
        try:
            conn.execute(f'DELETE FROM "{table}" WHERE "{column}" = ?', (value,))
            conn.execute("RELEASE SAVEPOINT purge_sp")
        except Exception:
            conn.execute("ROLLBACK TO SAVEPOINT purge_sp")
            conn.execute("RELEASE SAVEPOINT purge_sp")
            pending.append(table)
    return pending


def purge_tenant(conn: Any, tenant_id: str) -> None:
    conn.set_tenant_context(tenant_id)
    tables = [t for t in _tables_with_column(conn, "tenant_id") if t != "tenants"]
    for _ in range(MAX_PASSES):
        tables = _delete_where(conn, tables, "tenant_id", tenant_id)
        if not tables:
            break
    if tables:
        raise RuntimeError(f"could not purge tenant tables: {','.join(tables)}")
    conn.execute("DELETE FROM tenants WHERE id = ?", (tenant_id,))


def purge_user(conn: Any, user_id: str, email: str) -> None:
    """Delete the user's solo tenants and the user row. Shared tenants are left."""
    # FORCE RLS hides memberships without a tenant context, so probe each tenant.
    tenant_ids = [str(r["id"]) for r in conn.execute("SELECT id FROM tenants").fetchall()]
    memberships: list[dict[str, str]] = []
    solo: list[str] = []
    for tid in tenant_ids:
        conn.set_tenant_context(tid)
        mine = conn.execute("SELECT 1 AS x FROM tenant_memberships WHERE user_id = ?", (user_id,)).fetchone()
        if not mine:
            continue
        memberships.append({"tenant_id": tid})
        n = conn.execute("SELECT COUNT(*) AS n FROM tenant_memberships WHERE tenant_id = ?", (tid,)).fetchone()
        if int(n["n"]) <= 1:
            solo.append(tid)
    for m in memberships:
        tid = str(m["tenant_id"])
        n = conn.execute("SELECT COUNT(*) AS n FROM tenant_memberships WHERE tenant_id = ?", (tid,)).fetchone()
        if int(n["n"]) <= 1:
            solo.append(tid)
    for m in memberships:
        conn.set_tenant_context(str(m["tenant_id"]))
        conn.execute("DELETE FROM tenant_memberships WHERE user_id = ?", (user_id,))
    conn.set_user_context(user_id)
    for tid in solo:
        purge_tenant(conn, tid)
        conn.set_user_context(user_id)
    conn.execute("DELETE FROM email_login_codes WHERE email = ?", (email,))
    for column in ("user_id", "owner_id", "created_by"):
        tables = [t for t in _tables_with_column(conn, column) if t not in ("users",)]
        for _ in range(MAX_PASSES):
            tables = _delete_where(conn, tables, column, user_id)
            if not tables:
                break
    conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
