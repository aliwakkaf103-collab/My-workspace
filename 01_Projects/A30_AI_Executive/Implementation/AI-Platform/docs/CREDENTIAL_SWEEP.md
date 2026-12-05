# Expired credential sweep

The worker loop (`apps/worker/worker/main.py`, `run_credential_sweep_safely`) runs `apps/api/app/services/credential_sweep.py` once a day (`A30_CREDENTIAL_SWEEP_INTERVAL_SECONDS`, default 86400), first run at worker start.

- Deletes only rows whose `expires_at` is more than 14 days in the past (`A30_CREDENTIAL_SWEEP_MARGIN_DAYS`, minimum 1).
- Tables: `refresh_tokens`, `oauth_states`, `idempotency_records` (swept per tenant, RLS), `email_login_codes`, `password_reset_tokens`.
- Rows that are used or revoked but not yet expired are kept: refresh-token reuse detection reads them.
- At most 5000 rows per table per tenant per run (`email_login_codes` and `password_reset_tokens`: 5000 per table per run).
- Failures are logged as `worker.credential_sweep_failed` and never stop the worker. A run logs `worker.credential_sweep` with the total.
- Verified on PostgreSQL 16 (`tests/integration/test_credential_sweep_pg.py`) and on SQLite (`tests/unit/test_credential_sweep_b7.py`). The per-tenant sweep runs as the restricted `ai_app_user` role; the two global tables are swept as the connecting database role.

## Review notes (2026-12-05)

- Schedule: `apps/worker/worker/main.py` (`run_credential_sweep_safely`, main loop) calls `sweep_expired_credentials(dry_run=False)` every `A30_CREDENTIAL_SWEEP_INTERVAL_SECONDS` (default 86400), with the first run at worker start (`last_credential_sweep == 0.0`).
- Margin: `apps/api/app/services/credential_sweep.py` (`sweep_expired_credentials`) deletes only rows with `expires_at` before now minus `A30_CREDENTIAL_SWEEP_MARGIN_DAYS` (default 14, floored to 1 by `max(1, ...)`); covered by `test_margin_has_a_floor_of_one_day` in `tests/unit/test_credential_sweep_b7.py`.
- Tables: `TENANT_TABLES = (refresh_tokens, oauth_states, idempotency_records)` swept once per tenant via `db_session(tenant_id=...)`; `GLOBAL_TABLES = (email_login_codes, password_reset_tokens)` swept once. `refresh_tokens` is protected by FORCE RLS (`apps/api/app/main.py`, `refresh_session`).
- Cap: `BATCH_LIMIT = 5000` in `_sweep_table` applies per table per tenant for tenant tables, so the total per run can exceed 5000 across tenants; global tables are capped at 5000 per table per run.
- Kept rows: the delete predicate is only `expires_at < cutoff`, so used or revoked but unexpired rows stay; refresh-token reuse detection reads `refresh_tokens` in `apps/api/app/main.py` (`refresh_session`, `auth.refresh_reuse_detected`).
- Failure handling: `run_credential_sweep_safely` catches `BaseException`, logs `worker.credential_sweep_failed`, and returns `None`; a successful run logs `worker.credential_sweep` with the total. `KeyboardInterrupt`/`SystemExit` are re-raised, so only a shutdown signal stops the worker.
- Role: tenant-table sweeps run as `ai_app_user` (`apps/api/app/db.py`, `DBConnection.set_tenant_context`, `SET LOCAL ROLE ai_app_user`); the global-table sweep uses a plain `db_session()` with no tenant context, so it runs as the connecting `DATABASE_URL` role. The PostgreSQL test (`tests/integration/test_credential_sweep_pg.py`) runs in CI (`.github/workflows/a30-postgres-tests.yml`, `pgvector/pgvector:pg16`, `pytest tests/integration`) and connects as the `postgres` user, so the `ai_app_user` wording above applies to the per-tenant sweep only.
- No secret values or personal data appear in this document (checked 2026-12-05): only table names, environment-variable names, log-event names, and the role name.
