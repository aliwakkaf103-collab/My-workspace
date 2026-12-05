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

## Review notes (2026-12-05)

Task 49 (backup status review): dates and numbers in this file, checked against the live sources. Nothing in the body above was changed; facts stay as written unless a checked source says otherwise.

Dates: this file states no calendar dates. (The restore proof it points to is dated in `docs/DISASTER_RECOVERY.md`: a restore was proven on 2026-12-03.)

Numbers checked against code (source named here; the body itself does not name these sources):

- `A30_BACKUP_MAX_AGE_DAYS` default 8 — `apps/api/app/services/monitors.py:113` (`float(os.getenv("A30_BACKUP_MAX_AGE_DAYS", "8"))`).
- Report timeout 30 s — `scripts/neon_backup.py`, `report()` (`urlopen(req, timeout=30)`).
- Monitor cycle default every 15 minutes — `apps/worker/worker/main.py:950` (`A30_MONITORS_INTERVAL_SECONDS` default `900`).
- Statuses 201 / 401 / 404 — `apps/api/app/backup_status.py`: 201 on a recorded report (line 59), 401 on a bad token (line 48, `hmac.compare_digest`), 404 unless both env vars are set (line 44) or the tenant is unknown (line 53).
- One `monitor_backup` notification per owner per day — `apps/api/app/services/monitors.py`, `check_backup` + `_notify` dedupe on the `{"backup_day": day}` marker; covered by `tests/integration/test_postgres_new_sql.py::test_backup_monitor_alerts_owners_only_and_dedupes`.
- `monitor_backup` is mutable per user — `_notify` checks `notification_enabled(...)` before inserting.
- Report body fields (`ok`, `bytes`, `table_data_entries`, `sha256`) and the both-flags rule — `scripts/neon_backup.py` (`reporting = bool(a.report_url and a.report_token_file)`; a failed `pg_dump` posts `{"ok": false}` and still exits 1; an undelivered report prints `backup report not delivered` to stderr and never changes the exit code).

Unlabelled numbers/dates (no source named in the body):

- Token "32+ characters" — operator recommendation; the code enforces no minimum length (`report_config` in `apps/api/app/backup_status.py` accepts any non-empty token; the Postgres test uses 24- and 32-character tokens).
- "The first call can take up to a minute while the API wakes" — free-tier cold-start behaviour; no code source states it.
- "Weekly" backup cadence — the schedule lives in the external Instinct backup task, not in this repo; no repo source states the cadence.
- `chmod 600` on the token file — standard operator practice, not a repo value.
- `A30_BACKUP_MAX_AGE_DAYS=0.001` — an example value for one test cycle, not a fact; the body already presents it as an example.
- The tenant-id lookup via DevTools (`POST /api/v1/auth/session`) — an operator procedure; no repo source is cited for the field name.

Checked-source correction (body left as written; the lead decides the edit):

- The closing note says the Postgres fix (`backup_status.py` outcome `failed`, branch `test-postgres-new-sql`, `00f8bbd2`) must be merged first "or a failed report returns 500 on Neon". That fix is already on main: `apps/api/app/backup_status.py:56` already uses `outcome="success" if body.ok else "failed"`, and `tests/integration/test_postgres_new_sql.py` (added by commit `00f8bbd2`, whose test states "the outcome must satisfy the PG check constraint") exists on main. The "500" describes pre-fix behaviour and is now moot on main; the note can be dropped once the lead confirms the merge.

Task 168 (second pass, numbers and dates only; re-checked 2026-12-05 against main at 3211453d):

Re-verified, unchanged — every number task 49 checked still matches the live code at the same lines: `A30_BACKUP_MAX_AGE_DAYS` default 8 (`monitors.py:113`); report timeout 30 s (`neon_backup.py`, `report()`, line 45); monitor cycle 900 s / 15 minutes (`worker/main.py:950`); 201 / 401 / 404 (`backup_status.py` lines 59 / 48 / 44 and 53); one `monitor_backup` notification per owner per day (`monitors.py`, `check_backup` + `_notify` dedupe on the `{"backup_day": day}` marker; test `test_backup_monitor_alerts_owners_only_and_dedupes` present on main); report body fields and the both-flags rule (`neon_backup.py:59`); a failed `pg_dump` posts `{"ok": false}` and exits 1 (`neon_backup.py:74-79`); the Postgres fix (`backup_status.py:56`, `outcome="failed"`) is on main.

New checks in this pass:

- "Weekly" cadence now has a doc source: `docs/DISASTER_RECOVERY.md` status banner (2026-12-03) states "A weekly Neon dump is scheduled as an Instinct backup task running `scripts/neon_backup.py`". The schedule itself still lives in the external Instinct task and no run log is in the repo, so actual runs remain not repo-verifiable.
- Sum recomputed: the restore proof cited from `DISASTER_RECOVERY.md` (47 tables matched, 3 differed) totals 50 tables. That doc's own review note phrases the same fact as "47 identical row counts" in `AI_STATE.md`; `docs/AI_STATE.md` could not be fetched (raw returns 404 — the path issue already flagged in that doc's review notes), so the 47/3 count is unverified against a second source from this task.
- "The first call can take up to a minute": the report call itself times out at 30 s (`neon_backup.py:45`); the 60 s timeout in the same file (line 36) is on the Neon console API call, not the report. "Up to a minute" is a cold-start estimate, not a code value; the body already tells the operator to run the first test twice if it times out, so no body change.
- Number in the code the body does not state: `A30_BACKUP_MIN_TABLES` defaults to 30 (`neon_backup.py:83`) — a dump with fewer than 30 table data entries is rejected and reported `{"ok": false}`. The `table_data_entries` field in the report is checked against this floor.
- `A30_BACKUP_MAX_AGE_DAYS=0.001` recomputed: 0.001 days = 86.4 seconds; still an example value, not a fact.
- Body counts rechecked: "Three places" = 3 (API service, external runner, notifications); "two report flags" = 2; "one `audit_events` row" = 1; "one in-app notification per day" = 1. The 8-day default gives one day of slack over a 7-day weekly cadence — consistent.
- No calendar dates in the body — re-confirmed; the only dates are the ones cited in these notes.
- Conflict with another doc: none in this file's own numbers, but the doc it points to for restore proof (`DISASTER_RECOVERY.md`) contradicts itself — §1 still says "scheduled six-hour probes" while its 2026-12-03 banner and its own review notes say the uptime-monitor workflow runs daily. This file states no probe frequency, so nothing changes here; the lead should fix `DISASTER_RECOVERY.md` §1.
