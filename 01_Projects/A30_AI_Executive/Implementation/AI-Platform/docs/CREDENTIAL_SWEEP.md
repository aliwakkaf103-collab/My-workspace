# Expired credential sweep

The worker loop runs `app/services/credential_sweep.py` once a day (`A30_CREDENTIAL_SWEEP_INTERVAL_SECONDS`, default 86400).

- Deletes only rows whose `expires_at` is more than 14 days in the past (`A30_CREDENTIAL_SWEEP_MARGIN_DAYS`, minimum 1).
- Tables: `refresh_tokens`, `oauth_states`, `idempotency_records` (swept per tenant, RLS), `email_login_codes`, `password_reset_tokens`.
- Rows that are used or revoked but not yet expired are kept: refresh-token reuse detection reads them.
- At most 5000 rows per table per run.
- Failures are logged as `worker.credential_sweep_failed` and never stop the worker. A run logs `worker.credential_sweep` with the total.
- Verified on PostgreSQL 16 as the restricted `ai_app_user` role (`tests/integration/test_credential_sweep_pg.py`) and on SQLite (`tests/unit/test_credential_sweep_b7.py`).

## Free tier: in-API timer (no worker service)

Prod has no worker, so the API can run the same sweep itself. Off by default.

- `A30_CREDENTIAL_SWEEP_IN_API=1` starts one background thread in the API process. It runs about 2 minutes after start (`A30_CREDENTIAL_SWEEP_INITIAL_DELAY_SECONDS`), then once per `A30_CREDENTIAL_SWEEP_INTERVAL_SECONDS` (default 86400) while the process is awake. The free Render API sleeps when idle, so it also runs after each cold start. This is safe: the sweep is capped and idempotent.
- Default is a DRY RUN: it only counts. Logged as `api.credential_sweep` with `applied=false` and `n_<table>` counts.
- Real deletion needs `A30_CREDENTIAL_SWEEP_APPLY=1`. Only set it with the owner's approval.
- Failures log `api.credential_sweep_failed` and never affect requests.
