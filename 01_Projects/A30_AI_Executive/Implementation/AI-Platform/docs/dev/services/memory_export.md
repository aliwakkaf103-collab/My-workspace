# memory_export — developer page

Source: `apps/api/app/services/memory_export.py` (33 lines, one public function).
Base commit: `35575ad`. Every claim below cites the function it was checked against.

## What it does

`export_memory` returns one tenant's own memory items as a portable JSON
payload. The module docstring states the scope: "a tenant's own memory as
portable JSON (no embeddings, no other tenants)".

`export_memory(conn, *, tenant_id, include_sensitive=False)` builds and
returns this dict:

| Key | Value |
| --- | --- |
| `format` | `"a30-memory-export/1"` |
| `exported_at` | `utc_now()` — ISO-8601 UTC timestamp ending in `Z` (`helpers.utc_now`) |
| `tenant_id` | the tenant the export was requested for |
| `count` | number of items included |
| `withheld_sensitive` | number of sensitive items left out |
| `items` | the exported memory items, in `created_at`, `id` order |

## Entry points

- `export_memory(conn: DBConnection, *, tenant_id: str, include_sensitive: bool = False) -> dict[str, Any]` — the only function in the module. `conn` is an `app.db.DBConnection` (`db.DBConnection.execute` translates `?` placeholders for PostgreSQL and passes them through for SQLite).

## What it reads

- `export_memory` reads one table, `memory_items`, with a single `SELECT`:
  `SELECT <_FIELDS> FROM memory_items WHERE tenant_id = ? AND status IN (?, ?, ?) ORDER BY created_at, id`.
- `_FIELDS` (13 columns): `id`, `subject`, `memory_type`, `category`,
  `status`, `content`, `sensitivity`, `confidence`, `source`, `provenance`,
  `created_at`, `updated_at`, `supersedes_id`. The `embedding` column is not
  selected, so no embeddings leave the database through this export.
- `EXPORT_STATUSES` limits the export to `active`, `candidate`, and
  `superseded` items. All values are bound parameters; only fixed fragments
  are interpolated (see the `# nosec B608` comment on the query in
  `export_memory`).
- `export_memory` calls `parse_json_field` (`helpers.parse_json_field`) on
  each row's `provenance`, defaulting to `{}` when the stored value is `NULL`.

## What it writes

Nothing. `export_memory` issues one `SELECT` and performs no `INSERT`,
`UPDATE`, or `DELETE`.

## Sensitive items

- When `include_sensitive` is `False` (the default), rows whose `sensitivity`
  is `confidential` or `restricted` are skipped and counted in
  `withheld_sensitive` instead of appearing in `items`.
- When `include_sensitive` is `True`, those rows are included like any other.

## Callers

- `main.export_memory_items` (`apps/api/app/main.py:3914`) is the only caller
  found. It serves `GET /api/v1/memory/export` (summary "Export my memory as
  JSON", tag `Memory`), requires the `memory_own` chat-user scope
  (`require_chat_user_scope("memory_own")`) and the `memory:read` permission
  (`require_perm("memory:read")`), opens a `db_session` for the caller's
  tenant, and calls `export_memory(conn, tenant_id=ctx.tenant_id)` — it does
  not pass `include_sensitive`, so over HTTP sensitive items are always
  withheld and counted. The result is returned with `ok_response`.
- `main.py:146` imports it: `from app.services.memory_export import export_memory`.

## Tests that cover it

No dedicated test file for this service was found at the paths probed (see
Review notes). No test result is claimed here — tests were read/listed, never
run.

## Review notes (2026-12-05)

- Test files probed and not found (all HTTP 404 at base `35575ad`):
  `apps/api/tests/test_memory_export.py`,
  `apps/api/tests/services/test_memory_export.py`,
  `apps/api/tests/test_export.py`,
  `apps/api/tests/test_memory.py`,
  `apps/api/tests/test_memory_items.py`,
  `apps/api/tests/test_memory_export_items.py`,
  `apps/api/tests/test_e03_memory.py`,
  `apps/api/tests/test_api_memory.py`,
  `apps/api/tests/test_memory_api.py`,
  `apps/api/tests/test_export_memory.py`,
  `apps/api/tests/test_memory_service.py`,
  `apps/api/app/tests/test_memory_export.py`,
  `apps/api/tests/test_services_memory.py`,
  `tests/test_memory_export.py`, `smoke.mjs`, `apps/api/smoke.mjs`.
  `apps/api/tests/conftest.py` also 404, so the test layout could not be
  confirmed from these probes.
- The GitHub API tree/contents listing was unavailable (rate limit exhausted,
  `remaining: 0`), so a test file under a different name or path cannot be
  ruled out. The statement above is "not found at the paths probed", not
  "no test exists".
- Sibling service pages to mirror for house style were not found either:
  `docs/dev/services/memory_items.md`, `docs/dev/services/README.md`, and
  `docs/dev/services/index.md` all 404 at base `35575ad`.
- `include_sensitive=True` has no caller in `main.py`; whether any other
  module calls `export_memory` was not exhaustively searched (only `main.py`
  was read for callers).
- The `memory_items` table is also read/written by other memory code (for
  example `_load_active_memory_items` in `main.py:3341`); this page covers
  only the export service, not the rest of the memory subsystem.
