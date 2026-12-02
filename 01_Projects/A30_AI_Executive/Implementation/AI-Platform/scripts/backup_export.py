#!/usr/bin/env python3
"""H07 Manual backup export (free, no cloud): dump the user's own data tables to one JSON file.

Reads through the app's DB layer (SQLite or PostgreSQL per DATABASE_URL).  Only
an allowlist of data tables is exported; secret-looking columns (password hashes,
token hashes, secrets) and embedding vectors are dropped. Credential tables
(refresh/OAuth/reset/email-code/invite tokens) are never exported.  The output file is mode 0600.

  python scripts/backup_export.py backup.json [--tenant TENANT_ID]
"""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for pkg in ("apps/api", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    sys.path.insert(0, str(ROOT / pkg))

EXPORT_TABLES = (
    "tenants", "users", "tenant_memberships", "projects", "tasks", "conversations", "messages",
    "memory_items", "documents", "skills", "usage_records", "notifications", "audit_events",
)
TENANT_COLUMN_TABLES_EXCLUDED = {"tenants", "users"}
DROP_COLUMN_RE = re.compile(r"(password|hash|secret|token|embedding)", re.IGNORECASE)


def clean_row(row: dict) -> dict:
    return {k: v for k, v in row.items() if not DROP_COLUMN_RE.search(k)}


def export(conn, tenant_id: str | None = None) -> dict:
    data: dict[str, list[dict]] = {}
    for table in EXPORT_TABLES:
        if tenant_id and table not in TENANT_COLUMN_TABLES_EXCLUDED:
            cur = conn.execute(f"SELECT * FROM {table} WHERE tenant_id = ?", (tenant_id,))
        else:
            cur = conn.execute(f"SELECT * FROM {table}")
        data[table] = [clean_row(dict(r)) for r in cur.fetchall()]
    return {
        "format": "a30-backup/1",
        "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "tenant_id": tenant_id,
        "counts": {t: len(v) for t, v in data.items()},
        "tables": data,
    }


def write_private(path: Path, payload: dict) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1, default=str)


def main(argv: list[str]) -> int:
    from app.db import get_connection

    if not argv:
        print("usage: backup_export.py OUTPUT.json [--tenant ID]", file=sys.stderr)
        return 2
    tenant = argv[argv.index("--tenant") + 1] if "--tenant" in argv else None
    conn = get_connection()
    try:
        payload = export(conn, tenant)
    finally:
        conn.close()
    write_private(Path(argv[0]), payload)
    print("exported", sum(payload["counts"].values()), "rows from", len(payload["counts"]), "tables")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
