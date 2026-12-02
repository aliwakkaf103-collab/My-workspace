# Disaster Recovery & Backup Runbook (A30 AI Executive)

- **Status:** CI restore tests and public-endpoint probes pass; Neon migration is populated, but production backup/restore and durable event recovery are not fully accepted.
- **Last reviewed:** 2026-12-02

## Current production and recovery state — 2026-12-02

This section supersedes the older standby-only Neon and empty-database statements below. Earlier dated entries are retained as history.

- Neon project `proud-frog-96448138`, branch `br-proud-flower-bb58us5p`, database `a30_ai_platform_migrated` has a completed migration marker for source `a30_ai_platform_db`, 34 public tables, and Alembic `0011_user_token_version`.
- Read-only aggregate counts: 6 users, 6 tenants, 6 memberships, 6 projects across 6 tenants, 4 tasks, 0 notifications, and 8 outbox events. All 8 outbox rows have `published_at` set. Counts are global and do not prove which tenant has a project.
- The production schema lacks `inbox_events`, `event_dead_letters`, and outbox columns `consumer_acknowledged_at`, `stream_message_id`, and `dead_lettered_at`. PR #49 migrations `0012`–`0014` are not applied. The PR adds JetStream delivery/acknowledgement and notifications, but it is unmerged and no production NATS provider, endpoint, credentials, or stream has been provisioned.
- The production `notifications` table currently has 0 rows. The 8 published outbox rows do not establish durable consumer delivery; main still uses the existing Redis dispatch path without the PR #49 inbox/acknowledgement schema.
- Main's current `render_entrypoint.py` still requires the Render source `MIGRATION_DATABASE_URL` even when the Neon target is configured. PR #49 contains a post-migration-marker fix to remove that source URL dependency, but it is not merged or deployed. The recorded Render PostgreSQL Free source expiry is `2026-12-24T14:15:50Z`; Render admin state was not rechecked because no workspace was selected.
- The owner-deferred off-site encrypted backup/restore work remains deferred. The current PR branch no longer contains the R2 workflow or age-based off-site script changes; no R2 bucket, upload, or backup credentials were created.
- PR #49's Render manifest currently selects `EMAIL_PROVIDER=smtp`; Render Free blocks SMTP ports 25/465/587. The Resend HTTPS adapter is implemented but no provider account, verified sender, provider approval, or delivery test is configured.
- Cloudflare Pages production deployment [09fae583](https://09fae583.a30-ai-executive.pages.dev) succeeded from main `ce7f594...`. Uptime run [46819652105](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46819652105) verified the Pages homepage, direct Render API readiness, and Pages API proxy with HTTP 200. This is a point-in-time availability probe, not a backup/restore or continuous-monitoring proof.
- No production database rows/schema, Render settings, backup objects, credentials, or paid resources were changed during this verification.

## 1. Recovery objectives and current evidence

The following are **design targets, not achieved service levels**:

- **Target RPO:** <= 15 minutes.
- **Target RTO:** <= 30 minutes.

No production RPO or RTO has been measured. Do not advertise either target as currently met.

Current hosted prototype constraints:

- The original Render PostgreSQL 16 source is on the Free plan and has a recorded expiry of `2026-12-24T14:15:50Z`; its current service state was not rechecked in this run.
- Render PostgreSQL has no verified production dump/restore drill, managed backup, or point-in-time recovery on this plan.
- Neon PostgreSQL 16 project `A30 AI Executive` (`aws-us-east-1`) contains the migrated application database `a30_ai_platform_migrated`; the migration marker and Alembic revision are recorded in the current-state section above. The original Render database remains a separate source/rollback dependency in the deployment configuration.
- The Render PostgreSQL external IP allowlist remains empty. Do not open it to `0.0.0.0/0` to run a one-off backup.
- Render Key Value is Free with `persistenceMode=off`; treat it as volatile. The Docker Compose Redis AOF configuration does not apply to this hosted Render instance.
- The worker is co-hosted with the Free API service and is not an independent always-on worker. Main's current entrypoint still requires the Render source migration URL; the PR #49 fix that removes this dependency after the verified Neon marker is not deployed.
- GitHub Actions workflow `.github/workflows/a30-uptime-monitor.yml` performs scheduled six-hour probes of the Cloudflare Pages frontend, Render API readiness, and the Pages-to-API proxy, with retries for Free-tier cold starts. This is basic endpoint availability checking only; it is not continuous telemetry, queue/worker monitoring, database monitoring, or a guaranteed alert-delivery service. Failed runs are visible in GitHub Actions; notification delivery depends on the repository owner's GitHub notification settings.

## 2. PostgreSQL backup procedure

**Historical migration note:** The pre-cutover statements in this section that describe Neon as empty or not yet migrated are superseded by the 2026-12-02 current-state section above. The Neon migration marker is now completed and the target contains application rows. Do not rerun the migration or delete the Render source. Main still requires the source `MIGRATION_DATABASE_URL`; PR #49's startup decoupling fix is not deployed.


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

PR #49 adds NATS JetStream as the durable event transport with tenant-scoped inbox receipts, transactional acknowledgement, replay, and dead-letter handling. It is not merged or provisioned in production. Until that release is separately approved and accepted, the live main path remains the existing Redis-based publisher without the new durable consumer acknowledgement/replay path.

Do not use the current Redis stream as the only record for business-critical events. The architecture's durable event-transport requirement (NATS JetStream or an equivalent managed durable broker) remains an implementation gate. Redis may remain an ephemeral cache/coordination layer only where data loss is acceptable.

## 4. Recovery acceptance checklist

- [ ] Production PostgreSQL dump completed and checksum verified.
- [ ] Neon target populated from a verified source dump; schema, row counts, sequences, roles, and tenant RLS compared.
- [ ] [Owner-deferred; do not start without explicit request] Encrypted off-site copy stored outside GitHub and the hosting account.
- [ ] Restore completed in an isolated target.
- [ ] Tenant RLS and application-role restrictions verified after restore.
- [ ] Backup schedule, retention, failure alerts, and access controls validated.
- [ ] Durable event broker and consumer acknowledgement/replay tested.
- [ ] API and worker recovery tested after process restart and host interruption.
- [ ] Measured RPO/RTO meet approved objectives.
- [ ] Recovery evidence and rollback steps recorded in the operations record.

A green CI backup test or healthy readiness endpoint does not satisfy these production recovery gates.
