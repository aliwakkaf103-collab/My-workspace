# Backup status: how the weekly Neon backup reports to the app

Problem: `scripts/neon_backup.py` runs outside the app (a scheduled Instinct task), so the app cannot see whether it ran.

Design (no migration, off by default):

1. The backup script posts one small JSON result to `POST /api/v1/ops/backup-report` when run with
   `--report-url` and `--report-token-file`. Body: `ok`, `bytes`, `table_data_entries`, `sha256`. No paths, no keys.
   A failed report never changes the script's exit code.
2. The route is write-only and answers 404 unless both env vars are set on the API service:
   `A30_BACKUP_REPORT_TOKEN` (shared secret, Bearer, constant-time compare) and `A30_BACKUP_REPORT_TENANT_ID`
   (the owner's tenant). It stores one `audit_events` row (actor `system`, action `backup.reported`; outcome success or failure).
3. The worker monitor (`A30_MONITORS_ENABLED=true`) runs `check_backup` for that tenant only: owners get one in-app
   notification per day (type `monitor_backup`) when there is no report yet, the last report failed, or the last
   report is older than `A30_BACKUP_MAX_AGE_DAYS` (default 8, for a weekly job).

To turn on: generate a long random token, put it in a file for the backup task and in `A30_BACKUP_REPORT_TOKEN`
on the API service, set the tenant id, then add the two report flags to the scheduled command.
Risks: anyone holding the token can post a fake "ok" report (it cannot read or change anything else); rotate it by
changing both places. A report proves the script finished, not that a dump is restorable: keep the periodic restore proof from
`docs/DISASTER_RECOVERY.md`. Not included: a preferences toggle for `monitor_backup` (add to `NOTIFICATION_TYPES` once the
monitor toggles are merged) and a web view.
