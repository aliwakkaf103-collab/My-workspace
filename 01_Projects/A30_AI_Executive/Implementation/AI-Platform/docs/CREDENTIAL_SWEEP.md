# Expired credential sweep

The worker loop runs `app/services/credential_sweep.py` once a day (`A30_CREDENTIAL_SWEEP_INTERVAL_SECONDS`, default 86400).

- Deletes only rows whose `expires_at` is more than 14 days in the past (`A30_CREDENTIAL_SWEEP_MARGIN_DAYS`, minimum 1).
- Tables: `refresh_tokens`, `oauth_states`, `idempotency_records` (swept per tenant, RLS), `email_login_codes`, `password_reset_tokens`.
- Rows that are used or revoked but not yet expired are kept: refresh-token reuse detection reads them.
- At most 5000 rows per table per run.
- Failures are logged as `worker.credential_sweep_failed` and never stop the worker. A run logs `worker.credential_sweep` with the total.
- Verified on PostgreSQL 16 as the restricted `ai_app_user` role (`tests/integration/test_credential_sweep_pg.py`) and on SQLite (`tests/unit/test_credential_sweep_b7.py`).
