# Data safety (v0.1): backup, restore, export, delete

Evidence date 2026-12-04. Everything below was run on a local, throwaway PostgreSQL 16 with pgvector, not on Neon or Render production. In that local run `pgcrypto` and `citext` were stubbed (citext was a plain text domain), so slug case-insensitivity was not exercised.

## Restore rehearsal (`infra/backup/restore_rehearsal.py`)
Dump with `pg_dump -Fc`, restore with `--no-owner --no-privileges` (the same flags as `restore_postgres.sh`), then compare.
Result on the full migrated schema (revision 0037): 55 tables, same row counts, 48 forced-RLS tables, 49 policies, 117 indexes, the audit-immutability trigger and the alembic revision all survived.

**Finding:** `--no-privileges` drops every GRANT, so right after a restore `ai_app_user` (the runtime role) has 0 table grants instead of 218 and the app cannot read anything. `infra/backup/regrant_app_role.sql` re-applies them (same statements as the Render-to-Neon migration) and keeps `audit_events` append-only. `restore_postgres.sh` now runs it when the role exists. Run the rehearsal against any restore target before trusting it:
`ADMIN_URL=... SOURCE_DB=... PG_BIN=... python3 infra/backup/restore_rehearsal.py`.

Not done: a Neon branch rehearsal (needs Neon credentials), measured RPO/RTO on production. Do not claim either.

## Account deletion (`DELETE /api/v1/admin/accounts/{id}`, owner only)
- Before 2026-12-04 the purge always failed on real PostgreSQL (the app role cannot DELETE from `audit_events`) and the route fell back to "disabled": no data was erased.
- Now: all tenant data of the user's solo tenants is deleted. `audit_events` is append-only and is kept. A tenant that has audit rows is kept as a tombstone (`name` and `slug` become `deleted-<id>`, `status` is `deleted`); one without audit rows is deleted.
- In shared tenants the user's personal memory is deleted, rows authored by the user in NOT NULL columns (comments, plan gates, skill runs) are deleted, and nullable approver/reviewer columns are set to NULL, so other members keep their data.
- Audit rows keep `actor_id` (a bare UUID, no foreign key, no longer linked to a user) and `metadata`. `metadata` has no email keys, but free-text fields can hold user-typed text: `reason` (approvals, plan decisions, skill-template reasons), `title` (auto-generated conversation title) and `key` (user preference key). Treat them as possibly personal.
- There is no self-service "delete my account" route in v0.1. Deletion is an owner action.

## Export
- `GET /api/v1/memory/export` (own memory) and the conversation export are the user-facing exports.
- `scripts/backup_export.py` is the owner CLI. It now covers 17 more user-data tables (contacts, tasks comments/templates/reviews, settings, plan gates, devices, agent definitions and more). A unit test fails when a new table is neither exported nor listed with a reason in `EXPORT_EXCLUDED`.
- Never exported: credentials and tokens, tool connection config, document chunks and embeddings, attachment binaries, transient queues, security telemetry.

## Migration safety review
Chain 0001 to 0037, one head, all with downgrade (`scripts/migration_dryrun_check.py`: 0 problems). Verified on real PG16: upgrade head, downgrade to 0030 and back, downgrade to 0007 and back. 0030 to 0037 only add constant-default columns or new tables. 0021 (indexes) and 0024 (UPDATE then SET NOT NULL) take short locks, fine at current size. Revisit before tables get large.
