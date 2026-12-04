# Backup status: how the weekly Neon backup reports to the app

Problem: `scripts/neon_backup.py` runs outside the app (a scheduled Instinct task), so the app cannot see whether it ran.

Design (no migration, off by default):

1. The backup script posts one small JSON result to `POST /api/v1/ops/backup-report` when run with
   `--report-url` and `--report-token-file`. Body: `ok`, `bytes`, `table_data_entries`, `sha256`. No paths, no keys.
   A failed report never changes the script's exit code.
2. The route is write-only and answers 404 unless both env vars are set on the API service:
   `A30_BACKUP_REPORT_TOKEN` (shared secret, Bearer, constant-time compare) and `A30_BACKUP_REPORT_TENANT_ID`
   (the owner's tenant). It stores one `audit_events` row (actor `system`, action `backup.reported`; outcome success or failed).
3. The worker monitor (`A30_MONITORS_ENABLED=true`) runs `check_backup` for that tenant only: owners get one in-app
   notification per day (type `monitor_backup`) when there is no report yet, the last report failed, or the last
   report is older than `A30_BACKUP_MAX_AGE_DAYS` (default 8, for a weekly job).

To turn on: generate a long random token, put it in a file for the backup task and in `A30_BACKUP_REPORT_TOKEN`
on the API service, set the tenant id, then add the two report flags to the scheduled command.
Risks: anyone holding the token can post a fake "ok" report (it cannot read or change anything else); rotate it by
changing both places. A report proves the script finished, not that a dump is restorable: keep the periodic restore proof from
`docs/DISASTER_RECOVERY.md`. `monitor_backup` is a notification preference, so each user can mute it. Not included: a web view of backup reports.

## Setup for finish-line item D2 (exact steps)

Nothing below holds a secret. Never paste the token, the Neon key or the passphrase into the repo, a chat or a ticket.
Three places are involved: the **API service** on Render, the **external runner** that runs the weekly backup, and
(optionally) the owner's notifications.

### 1. API service (Render, `a30-ai-platform-api`)

The background worker runs inside the same service (`render_entrypoint.py` starts `worker.main`), so one set of env vars
covers both the route and the monitor. In the Render dashboard, Environment, add:

| Variable | Value | Why |
|---|---|---|
| `A30_BACKUP_REPORT_TOKEN` | a new random string, 32+ characters | shared secret for the report route. Mark it secret |
| `A30_BACKUP_REPORT_TENANT_ID` | the owner's tenant id (a UUID, not secret, do not commit) | the reports and alerts live in this tenant only |

How to read your tenant id: sign in to the web app with browser DevTools open, Network tab, find the `session` request (POST /api/v1/auth/session) and copy the `tenant_id` field of its response. It is a UUID and not a secret, but keep it out of the repo.
| `A30_MONITORS_ENABLED` | `true` (only when you want the "no report / failed / stale" alert) | the monitor is off by default. Reports are stored without it |

Save, let Render redeploy. Check: `POST /api/v1/ops/backup-report` with no header now answers **401** (it answered **404**
while both variables were unset). 401 means the route is on and still closed to strangers.
Generate the token on a trusted machine, for example `python3 -c "import secrets; print(secrets.token_urlsafe(32))"`.

### 2. External runner (where `scripts/neon_backup.py` runs weekly)

1. Put the same token, on one line, in a file only the runner can read, for example
   `~/secrets/a30-backup-report-token` with `chmod 600`. The file name is yours to choose.
2. The script already needs `NEON_PROJECT` and `NEON_BRANCH` in its environment (`NEON_DATABASE` and `NEON_ROLE` are
   optional) plus the Neon key file and passphrase file. Those are unchanged.
3. Add two flags to the scheduled command:

```
python3 scripts/neon_backup.py --key-file KEYFILE --pass-file PASSFILE --out OUTDIR \
  --report-url https://a30-ai-platform-api.onrender.com/api/v1/ops/backup-report \
  --report-token-file ~/secrets/a30-backup-report-token
```

Both flags are needed together. With only one of them the script quietly does not report.
The report body is only `ok`, `bytes`, `table_data_entries`, `sha256`.
A failed pg_dump posts `{"ok": false}` and still exits 1. A report that cannot be delivered prints a one-line
warning to stderr and never changes the exit code, so a sleeping free-tier API cannot fail the backup.
The first call can take up to a minute while the API wakes: that is fine, the timeout is 30 s, so run the first
manual test twice if it times out.

### 3. Prove it once (D2 check)

1. Run the command by hand. Expect the usual JSON line, and no "backup report not delivered" on stderr.
2. A `201` means a row landed in `audit_events` (action `backup.reported`, outcome `success`). Run once with a wrong
   token file to see **401** and no row.
3. With `A30_MONITORS_ENABLED=true`, a quiet week produces no notification. To see the alert path, the lead can set
   `A30_BACKUP_MAX_AGE_DAYS=0.001` for one monitor cycle (default every 15 minutes), look for one `monitor_backup`
   notification for the owner, then remove the variable.
4. D2 is "yes" when a second report arrives after the next weekly run and the dump file decrypts.

### Rotation and turning it off

- Rotate: write a new token to the runner file, then change `A30_BACKUP_REPORT_TOKEN` on Render. The old token stops working at once.
- Off: delete either `A30_BACKUP_REPORT_*` variable. The route answers 404 again and the monitor does nothing.
- Needs Postgres fix `backup_status.py` outcome `failed` (branch `test-postgres-new-sql`, 00f8bbd2) merged first, or a failed
  report returns 500 on Neon and is not recorded.
