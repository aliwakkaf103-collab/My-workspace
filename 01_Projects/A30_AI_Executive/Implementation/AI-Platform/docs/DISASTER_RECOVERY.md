# Disaster Recovery & Backup Runbook (A30 AI Executive)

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
- A free Neon PostgreSQL 16 destination project (`A30 AI Executive`, `aws-us-east-1`) and database `a30_ai_platform_db` have been provisioned. The destination currently contains no application tables or migrated production rows; it is a prepared target, not a live replacement.
- Its external IP allowlist is empty; do not open it to `0.0.0.0/0` merely to run a one-off backup.
- Render Key Value is Free with `persistenceMode=off`; treat it as volatile. The Docker Compose Redis AOF configuration does not apply to this hosted Render instance.
- The worker is co-hosted with the Free API service and is not an independent always-on worker.
- GitHub Actions workflow `.github/workflows/a30-uptime-monitor.yml` performs scheduled six-hour probes of the Cloudflare Pages frontend, Render API readiness, and the Pages-to-API proxy, with retries for Free-tier cold starts. This is basic endpoint availability checking only; it is not continuous telemetry, queue/worker monitoring, database monitoring, or a guaranteed alert-delivery service. Failed runs are visible in GitHub Actions; notification delivery depends on the repository owner's GitHub notification settings.

## 2. PostgreSQL backup procedure

Scripts:

- `infra/backup/backup_postgres.sh`
- `infra/backup/restore_postgres.sh`

The backup script creates a PostgreSQL custom-format dump, SHA-256 checksum, and `pg_restore --list` readability check. The restore script verifies the checksum and restores into a separate verification database before checking tenant RLS enforcement.

The scripts and their restore path have been exercised in CI against an ephemeral PostgreSQL service. This is **not** evidence of a production backup, an off-site copy, a scheduled job, or a successful restore of the live Render database.

Migration blocker: the Render database's external IP allowlist is empty, and the connected Render query service is explicitly unable to reach it. The application service remains inside Render's Virginia region and can use the internal database path, but no safe one-off command execution or durable encrypted off-site backup path is currently available through the connected management tools. Do not widen the database allowlist to `0.0.0.0/0` to work around this.

Before production acceptance:

1. Select an approved durable backup destination and retention policy.
2. Run a least-privilege backup from an authorized network path without broadening the database IP allowlist.
3. Copy the encrypted dump and checksum outside the hosting account.
4. Restore into an isolated database using the documented procedure.
5. Verify schema/migrations, tenant RLS, row counts, ownership, and application connectivity.
6. Record timestamps, dump size, checksum, restore duration, and measured RPO/RTO.
7. Schedule backups and alerts only after the destination, access, retention, and cost are approved.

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
