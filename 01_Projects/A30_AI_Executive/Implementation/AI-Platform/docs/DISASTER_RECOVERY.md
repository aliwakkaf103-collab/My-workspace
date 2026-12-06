# Disaster Recovery & Backup Runbook (A30 AI Executive)

> **Status update 2026-12-03 (read this first; sections below were written 2026-11-30 and are partly outdated).** Production data lives in **Neon** (main branch; project identifiers are kept out of this public repo and passed to tooling via environment variables); the Render Postgres is an old copy that is suspended on 2026-12-24 and deleted about 2027-01-07. Do not remove `A30_NEON_MIGRATION_URL` or `MIGRATION_DATABASE_URL`. An encrypted `pg_dump` of each database is on the owner's cloud drive and a restore of a dump was proven on 2026-12-03 (47 tables matched, 3 differed only by rows added after the dump). A weekly Neon dump is scheduled as an Instinct backup task running `scripts/neon_backup.py`; verify a new encrypted dump lands on the owner's cloud drive after each run. The uptime-monitor GitHub workflow runs daily. GitHub Actions had been failing account-wide since 2026-11-30, but is healthy again as of 2026-12-04 (main CI and Android builds succeeding, e.g. run 47226802825), so the external monitor runs on schedule. See `01_Projects/A30_AI_Executive/AI_STATE.md` for the verified state.


- **Status:** Scripts and a CI-only restore test exist; a restore of a real dump was proven once (2026-12-03, 50 of 50 tables); a weekly Neon dump is scheduled; scheduled public-endpoint probes are configured; production backup and recovery are not yet verified as a repeating routine.
- **Last reviewed:** 2026-12-05 (Neon status in sections 1-2 reconciled with the 2026-12-03 status update; review log archived in `../../../../../03_Archive/review-notes-ai-platform-docs-2026-12-06.md`, task 342)

## 1. Recovery objectives and current evidence

> Note (lead, 2026-12-05): the Render-era statements in this section are history. Current state is in the status banner at the top of this page: production data is in Neon, and the Render Postgres is an old copy.

The following are **design targets, not achieved service levels**:

- **Target RPO:** <= 15 minutes.
- **Target RTO:** <= 30 minutes.

No production RPO or RTO has been measured. Do not advertise either target as currently met.

Current hosted prototype constraints:

- Render PostgreSQL 16 is on the Free plan and expires at `2026-12-24T14:15:50Z`.
- Render PostgreSQL has no verified production dump/restore drill, managed backup, or point-in-time recovery on this plan.
- A free Neon PostgreSQL 16 project (`A30 AI Executive`, `aws-us-east-1`) is provisioned. Production data lives in Neon (main branch), in database `a30_ai_platform_migrated`; the project also holds the default database `a30_ai_platform_db`. The Render PostgreSQL is an old copy (see the status update above).
- The Render PostgreSQL external IP allowlist remains empty. Do not open it to `0.0.0.0/0` to run a one-off backup.
- Render Key Value is Free with `persistenceMode=off`; treat it as volatile. The Docker Compose Redis AOF configuration does not apply to this hosted Render instance.
- The worker is co-hosted with the Free API service and is not an independent always-on worker.
- GitHub Actions workflow `.github/workflows/a30-uptime-monitor.yml` performs scheduled daily probes of the Cloudflare Pages frontend, Render API readiness, and the Pages-to-API proxy, with retries for Free-tier cold starts. This is basic endpoint availability checking only; it is not continuous telemetry, queue/worker monitoring, database monitoring, or a guaranteed alert-delivery service. Failed runs are visible in GitHub Actions; notification delivery depends on the repository owner's GitHub notification settings.

## 2. PostgreSQL backup procedure

> Note (lead, 2026-12-05): the migration to Neon is done. The steps below that describe it as pending are history; the banner at the top is current. The weekly encrypted dump is `scripts/neon_backup.py`; see `docs/BACKUP_STATUS.md` for what has actually run.

Scripts:

- `infra/backup/backup_postgres.sh`
- `infra/backup/restore_postgres.sh`

The backup script creates a PostgreSQL custom-format dump, SHA-256 checksum, and `pg_restore --list` readability check. The restore script verifies the checksum and restores into a separate verification database before checking tenant RLS enforcement.

The scripts and their restore path have been exercised in CI against an ephemeral PostgreSQL service. This is **not** evidence of a production backup, an off-site copy, a scheduled job, or a successful restore of the live Render database.

### Controlled Render-to-Neon migration

The migration utility `infra/backup/migrate_render_to_neon.py` is implemented and wired into `apps/api/render_entrypoint.py`. The API image includes PostgreSQL 16 client tools. When `A30_NEON_MIGRATION_URL` is configured, startup takes a consistent custom-format dump through Render's internal migration connection, restores it into the dedicated Neon database, recreates the restricted `ai_app_user` role, compares normalized schema definitions, table row counts, and Alembic revision, then writes a completion marker. The source Render database is never modified. A dedicated `A30_MAINTENANCE_MODE` switch blocks API traffic and pauses the co-hosted worker during cutover.

The migration utility passed its isolated PostgreSQL 16 integration test in GitHub Actions run [46507910680](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46507910680), including schema, row-count, role, RLS, and Alembic checks. **The production database was copied to Neon; production data lives in Neon (see the 2026-12-03 status update above).** The Render service environment values (`A30_NEON_MIGRATION_URL`, `A30_MAINTENANCE_MODE`) are live service state, not repo-verifiable, so no value for them is stated here; verify them in the Render dashboard before any further migration step.

The credential step for the migration — the Neon owner connection string for database `a30_ai_platform_migrated` as the Render API service environment variable `A30_NEON_MIGRATION_URL` — was completed before the 2026-12-03 status update above; do not remove that variable (or `MIGRATION_DATABASE_URL`). Keep that value in Render's secret environment only; do not commit it or paste it into chat. The encrypted backup and the restore proof the migration was waiting on are done: an encrypted dump is on the owner's cloud drive and a restore was proven on 2026-12-03 (see the status update above). The connected tools cannot safely transfer the privileged Neon connection string into Render's secret store automatically.

Before production acceptance:

1. Complete the controlled Neon migration only after `A30_NEON_MIGRATION_URL` is stored in Render and maintenance mode is enabled. — Done 2026-12-03: production data lives in Neon (db `a30_ai_platform_migrated`); see the status update above.
2. Select an approved durable backup destination and retention policy.
3. Run a least-privilege backup from an authorized network path without broadening the database IP allowlist.
4. Copy the encrypted dump and checksum outside the hosting account.
5. Restore into an isolated database using the documented procedure.
6. Verify schema/migrations, tenant RLS, row counts, ownership, and application connectivity.
7. Record timestamps, dump size, checksum, restore duration, and measured RPO/RTO.
8. Schedule backups and alerts only after the destination, access, retention, and cost are approved.

## 3. Redis / event transport recovery

The current Render Key Value service has persistence disabled. Do not assume AOF replay, durable Redis Streams, or recovery of queued events after a restart.

The application stores outbox rows in PostgreSQL and publishes them to Redis Streams. In production, the publisher must require a reachable broker before marking an outbox row as published; when Redis is unavailable, it must leave the row unpublished and schedule a retry. This protects against loss during a broker outage, but it does **not** make Redis a durable event broker: no durable consumer acknowledgement path is currently evidenced, and volatile Redis data can still disappear after publication.

Do not use the current Redis stream as the only record for business-critical events. The architecture's durable event-transport requirement (NATS JetStream or an equivalent managed durable broker) remains an implementation gate. Redis may remain an ephemeral cache/coordination layer only where data loss is acceptable.

## 4. Recovery acceptance checklist

- [ ] Production PostgreSQL dump completed and checksum verified.
- [ ] Neon target populated from a verified source dump; schema, row counts, sequences, roles, and tenant RLS compared. (Target populated 2026-12-03 — production data lives in Neon; row counts proven by the 2026-12-03 restore, 47 identical of 50 tables, 3 differing only by rows written after the dump. The full schema/sequences/roles/RLS comparison after restore is still open, so this item stays unchecked.)
- [ ] Encrypted off-site copy stored outside GitHub and the hosting account.
- [ ] Restore completed in an isolated target.
- [ ] Tenant RLS and application-role restrictions verified after restore.
- [ ] Backup schedule, retention, failure alerts, and access controls validated.
- [ ] Durable event broker and consumer acknowledgement/replay tested.
- [ ] API and worker recovery tested after process restart and host interruption.
- [ ] Measured RPO/RTO meet approved objectives.
- [ ] Recovery evidence and rollback steps recorded in the operations record.

A green CI backup test or healthy readiness endpoint does not satisfy these production recovery gates.
