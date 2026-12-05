# Disaster Recovery & Backup Runbook (A30 AI Executive)

> **Status update 2026-12-03 (read this first; sections below were written 2026-11-30 and are partly outdated).** Production data lives in **Neon** (main branch; project identifiers are kept out of this public repo and passed to tooling via environment variables); the Render Postgres is an old copy that is suspended on 2026-12-24 and deleted about 2027-01-07. Do not remove `A30_NEON_MIGRATION_URL` or `MIGRATION_DATABASE_URL`. An encrypted `pg_dump` of each database is on the owner's cloud drive and a restore of a dump was proven on 2026-12-03 (47 tables matched, 3 differed only by rows added after the dump). A weekly Neon dump is scheduled as an Instinct backup task running `scripts/neon_backup.py`; verify a new encrypted dump lands on the owner's cloud drive after each run. The uptime-monitor GitHub workflow runs daily. GitHub Actions had been failing account-wide since 2026-11-30, but is healthy again as of 2026-12-04 (main CI and Android builds succeeding, e.g. run 47226802825), so the external monitor runs on schedule. See `AI_STATE.md` for the verified state.


- **Status:** Scripts and a CI-only restore test exist; scheduled public-endpoint probes are configured; production backup and recovery are not operationally verified.
- **Last reviewed:** 2026-11-30

## 1. Recovery objectives and current evidence

The following are **design targets, not achieved service levels**:

- **Target RPO:** <= 15 minutes.
- **Target RTO:** <= 30 minutes.

No production RPO or RTO has been measured. Do not advertise either target as currently met.

Current hosted prototype constraints:

- Render PostgreSQL 16 is on the Free plan and expires at `2026-12-24T14:15:50Z`.
- Render PostgreSQL has no verified production dump/restore drill, managed backup, or point-in-time recovery on this plan.
- A free Neon PostgreSQL 16 project (`A30 AI Executive`, `aws-us-east-1`) is provisioned. It contains the default empty database `a30_ai_platform_db` and a dedicated migration target database `a30_ai_platform_migrated`. Neither contains migrated production rows; Neon is a prepared destination, not the live database.
- The Render PostgreSQL external IP allowlist remains empty. Do not open it to `0.0.0.0/0` to run a one-off backup.
- Render Key Value is Free with `persistenceMode=off`; treat it as volatile. The Docker Compose Redis AOF configuration does not apply to this hosted Render instance.
- The worker is co-hosted with the Free API service and is not an independent always-on worker.
- GitHub Actions workflow `.github/workflows/a30-uptime-monitor.yml` performs scheduled six-hour probes of the Cloudflare Pages frontend, Render API readiness, and the Pages-to-API proxy, with retries for Free-tier cold starts. This is basic endpoint availability checking only; it is not continuous telemetry, queue/worker monitoring, database monitoring, or a guaranteed alert-delivery service. Failed runs are visible in GitHub Actions; notification delivery depends on the repository owner's GitHub notification settings.

## 2. PostgreSQL backup procedure

Scripts:

- `infra/backup/backup_postgres.sh`
- `infra/backup/restore_postgres.sh`

The backup script creates a PostgreSQL custom-format dump, SHA-256 checksum, and `pg_restore --list` readability check. The restore script verifies the checksum and restores into a separate verification database before checking tenant RLS enforcement.

The scripts and their restore path have been exercised in CI against an ephemeral PostgreSQL service. This is **not** evidence of a production backup, an off-site copy, a scheduled job, or a successful restore of the live Render database.

### Controlled Render-to-Neon migration

The migration utility `infra/backup/migrate_render_to_neon.py` is implemented and wired into `apps/api/render_entrypoint.py`. The API image includes PostgreSQL 16 client tools. When `A30_NEON_MIGRATION_URL` is configured, startup takes a consistent custom-format dump through Render's internal migration connection, restores it into the dedicated Neon database, recreates the restricted `ai_app_user` role, compares normalized schema definitions, table row counts, and Alembic revision, then writes a completion marker. The source Render database is never modified. A dedicated `A30_MAINTENANCE_MODE` switch blocks API traffic and pauses the co-hosted worker during cutover.

The migration utility passed its isolated PostgreSQL 16 integration test in GitHub Actions run [46507910680](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46507910680), including schema, row-count, role, RLS, and Alembic checks. **The production database has not yet been copied.** The Render service is back online against its original Render database; `A30_MAINTENANCE_MODE=false` and `A30_NEON_MIGRATION_URL` is empty. No production rows were moved or changed.

The remaining credential step is to set the Neon owner connection string for database `a30_ai_platform_migrated` as the Render API service environment variable `A30_NEON_MIGRATION_URL`. Keep that value in Render's secret environment only; do not commit it or paste it into chat. Once provisioned, enable maintenance mode, deploy, verify the migration marker and counts, then disable maintenance mode. Keep the original Render database intact until a separate encrypted backup and restore have been proven. The connected tools cannot safely transfer the privileged Neon connection string into Render's secret store automatically.

Before production acceptance:

1. Complete the controlled Neon migration only after `A30_NEON_MIGRATION_URL` is stored in Render and maintenance mode is enabled.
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
- [ ] Neon target populated from a verified source dump; schema, row counts, sequences, roles, and tenant RLS compared.
- [ ] Encrypted off-site copy stored outside GitHub and the hosting account.
- [ ] Restore completed in an isolated target.
- [ ] Tenant RLS and application-role restrictions verified after restore.
- [ ] Backup schedule, retention, failure alerts, and access controls validated.
- [ ] Durable event broker and consumer acknowledgement/replay tested.
- [ ] API and worker recovery tested after process restart and host interruption.
- [ ] Measured RPO/RTO meet approved objectives.
- [ ] Recovery evidence and rollback steps recorded in the operations record.

A green CI backup test or healthy readiness endpoint does not satisfy these production recovery gates.

## Review notes (2026-12-05)

Task 48 (branch `muse/disaster-recovery-review`): clarity pass on
`docs/DISASTER_RECOVERY.md`; checked whether the doc promises anything the
free tier cannot do. Body text above is unchanged; findings are listed here
only. Facts, numbers and dates stay as written unless a checked source says
otherwise (sources named per item).

- **Free-tier check: no over-promise found.** RPO/RTO are labelled design
  targets, explicitly "not achieved service levels" and "do not advertise
  either target as currently met". The doc states there is no verified
  production dump/restore drill, managed backup, or point-in-time recovery
  on the Render Free plan; Render Key Value is treated as volatile; the
  worker is co-hosted, not independent always-on; the uptime monitor is
  described as basic endpoint availability checking only, not continuous
  telemetry or a guaranteed alert service. Nothing in the body promises a
  free-tier capability that does not exist.
- **Uptime-monitor frequency is stale (checked source:
  `.github/workflows/a30-uptime-monitor.yml` at repo root, live 2026-12-05).**
  Section 1 says "scheduled six-hour probes"; the live workflow runs once a
  day (`cron: '23 5 * * *'`), and its own comment says "Once a day instead
  of every 6 hours". The lead should correct section 1 to daily, or confirm
  if the schedule changed back. Kept as written here per review rules.
- **Neon status contradicts itself (checked source:
  `01_Projects/A30_AI_Executive/AI_STATE.md`, live 2026-12-05).** The
  2026-12-03 status banner and `AI_STATE.md` say production data lives in
  Neon and a restore was proven 2026-12-03 (47 tables identical, 3 differing
  only by rows added after the dump). Section 1 still says Neon "contains
  the default empty database ... Neither contains migrated production rows;
  Neon is a prepared destination, not the live database", and section 2
  still says "The production database has not yet been copied" and
  `A30_NEON_MIGRATION_URL` is empty. The banner does warn the sections
  below are partly outdated (written 2026-11-30), but a reader cannot tell
  which Neon statements are current. Lead to reconcile sections 1-2 with
  the banner; nothing changed here.
- **"See `AI_STATE.md`" path is ambiguous.** The file does not exist under
  `Implementation/AI-Platform/` (`AI_STATE.md` and `docs/AI_STATE.md` both
  404 live); it lives at `01_Projects/A30_AI_Executive/AI_STATE.md`. A
  reader following the reference from `docs/` will not find it. Suggest
  giving the repo-relative path.
- **Weekly Neon dump: design confirmed, actual runs not repo-verifiable.**
  `scripts/neon_backup.py` exists live and matches the banner (encrypted
  `pg_dump -Fc` via the Neon API, AES-256-CBC); `docs/BACKUP_STATUS.md`
  documents the weekly external runner and an 8-day max-age default. Whether
  a new dump actually lands on the owner's cloud drive after each run is an
  operational check outside the repo and was not verified here.
- **Scripts and wiring verified live (all HTTP 200, 2026-12-05):**
  `infra/backup/backup_postgres.sh` (custom-format dump, SHA-256,
  `pg_restore --list` check), `infra/backup/restore_postgres.sh`
  (checksum verify, restore into a verification database, RLS check),
  `infra/backup/migrate_render_to_neon.py` (`ai_app_user` role, completion
  marker, Alembic check), `apps/api/render_entrypoint.py`
  (`A30_NEON_MIGRATION_URL` / `A30_MAINTENANCE_MODE` wiring). The
  migration-test run number cited in section 2 (46507910680) was not
  re-verified; the GitHub API returned rate-limited during this check.
- **Not verified, kept as written:** the Render Postgres expiry timestamp
  `2026-12-24T14:15:50Z` (suspension 2026-12-24 / deletion about
  2027-01-07 is corroborated by `AI_STATE.md`, the exact timestamp is not);
  the 2026-12-04 GitHub Actions health claim and run 47226802825 (GitHub
  API rate-limited, could not confirm); the "47 tables matched" wording in
  the banner vs "47 identical row counts" in `AI_STATE.md` (same fact,
  different phrasing — no change).
- **Arabic copy:** no Arabic wording in this file; `arCopy.test.ts` was read
  first per task rules (tanwin-then-alef ًا, `sfStep2` has no "(manifest)")
  and no Arabic decision arose.
- **Open items for the lead:** (1) correct the six-hour probe claim to
  daily; (2) reconcile sections 1-2 Neon/migration status with the
  2026-12-03 banner; (3) fix the `AI_STATE.md` reference path.
