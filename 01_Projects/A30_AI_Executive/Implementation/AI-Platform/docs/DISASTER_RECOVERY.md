# Disaster Recovery & Backup Runbook (A30 AI Executive)

## 1. Recovery Objectives
- **RPO (Recovery Point Objective):** `<= 15 minutes` (via scheduled `pg_dump` / WAL archiving and Redis AOF `appendonly yes`).
- **RTO (Recovery Time Objective):** `<= 30 minutes` for full database + API + Worker restoration.

## 2. Automated PostgreSQL Backups
- Script: `infra/backup/backup_postgres.sh`
- Format: PostgreSQL custom dump (`pg_dump --format=custom --no-owner --no-privileges`) + SHA-256 checksum + `pg_restore --list` readability verification.
- Retention: 14 days default (`RETENTION_DAYS=14`).

## 3. PostgreSQL Restore & RLS Verification
- Script: `infra/backup/restore_postgres.sh <backup_file.dump>`
- Verifies SHA-256 checksum, restores into a verification database (`ai_platform_restore_verify`), and asserts `relforcerowsecurity = true` is active on all tenant-isolated tables before cutover.

## 4. Redis Recovery Strategy
- Redis runs with `--appendonly yes` and `--requirepass` on an isolated internal network (`backend_net`).
- Because Redis holds transient queues, rate-limit counters, and pub/sub events while durable outbox state is persisted in PostgreSQL (`outbox_events`), any Redis loss is recovered by restarting Redis with AOF replay and re-running the outbox publisher (`apps/worker/worker/main.py`).
