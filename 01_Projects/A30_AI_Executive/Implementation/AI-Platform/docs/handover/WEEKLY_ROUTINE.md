# Weekly routine — A30 AI Executive (20 minutes)

A short weekly routine for the owner, built from the runbooks. Run it once a
week, same day each week. Times are targets, not promises: the free plan
sleeps when idle, so the first request can take up to a minute
(`docs/OPERATOR_RUNBOOK.md`). Stop the clock while waiting for a cold start.

## 1. Health — 5 minutes

From `docs/OPERATIONS_RUNBOOK.md`, section 1, and
`docs/OPERATOR_RUNBOOK.md`, "فحص الصحة":

1. Open `GET /api/v1/readyz` on the API
   (`https://a30-ai-platform-api.onrender.com/api/v1/readyz`). Expect HTTP
   200 with a ready status. If it is slow, wait a minute and retry once
   before treating it as down.
2. Open the web app (`https://ai-platform-0f4e.onrender.com`) and confirm it
   loads.
3. From the `AI-Platform` folder, run the unauthenticated smoke check:
   `python scripts/postdeploy_smoke.py`.
4. Sign in as owner and open `GET /api/v1/admin/health`: check the deployed
   commit matches the latest merge, the worker shows Healthy (heartbeat
   under about 2 minutes), and the "LLM key" field shows present
   (`docs/OWNER_SESSION_CHECKLIST.md`, steps 1–2).

If anything fails, go to `docs/OPERATIONS_RUNBOOK.md`, section 2 (read the
logs) — do not just retry and move on.

## 2. Uptime monitor — 2 minutes

From `docs/FREE_TIER_LIMITS_AND_MONITORING.md` and
`.github/workflows/a30-uptime-monitor.yml` (repo root):

1. Open the repo's Actions tab and check the latest run of the uptime
   monitor (daily, cron `23 5 * * *`). It probes the Cloudflare Pages
   frontend, the Render API readiness endpoint, and the Pages-to-API proxy.
2. If the latest run failed, check whether it was a cold start (the workflow
   retries for that) or a real failure, and follow
   `docs/OPERATIONS_RUNBOOK.md`, section 2.

Note: automatic alerts are off — `A30_MONITORS_ENABLED` is not set — so
nothing will page you. This manual check is the monitor
(`docs/FREE_TIER_LIMITS_AND_MONITORING.md`).

## 3. Backup — 3 minutes

From `docs/BACKUP_STATUS.md` and `docs/DISASTER_RECOVERY.md`:

1. Confirm a new encrypted dump landed on the owner's cloud drive after the
   last weekly run of `scripts/neon_backup.py`. The schedule lives in the
   external backup task, not in this repo.
2. If backup reporting is turned on, check the latest report: a report older
   than `A30_BACKUP_MAX_AGE_DAYS` (default 8 days) means the weekly job is
   overdue. A report proves the script finished, not that a dump is
   restorable — keep the periodic restore proof from
   `docs/DISASTER_RECOVERY.md`.
3. If no new dump appeared, do not assume the job ran: check with whoever
   runs the external backup task.

## 4. Mail and invites — 3 minutes

From `docs/OPERATOR_RUNBOOK.md`, "عند حدوث مشكلة", and
`docs/OWNER_SESSION_CHECKLIST.md`, steps 3–4:

1. Open the "Email delivery log" card (owner area) and filter by status
   Failed. If failed rows exist, click "Retry failed" and note the "Queued:
   n" result. If there are no failed rows, record "no failed rows".
2. Open the "Invite codes" card and confirm the list loads (non-owners get
   403). Do not create or revoke anything in this weekly pass — that is the
   owner-session checklist's job when it runs.
3. If verification mail is reported missing, check the `SMTP_*` settings on
   the Render API service — and remember the Gmail connection dies every 7
   days while the Google OAuth client is in Testing mode
   (`docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md`).

## 5. Worker and outbox — 3 minutes

From `docs/OPERATIONS_RUNBOOK.md`, section 2, and
`docs/OWNER_SESSION_CHECKLIST.md`, step 1:

1. On the admin health card, check "Outbox pending" and the tasks completed
   and failed in the last 24 hours. A growing pending count or repeated
   failures needs a look at the Render logs.
2. In the Render dashboard, open the API service Logs view. Normal: HTTP
   access lines and periodic worker activity. Worry when you see repeated
   5xx responses, repeated worker restart lines, or database connection
   errors in bursts. Logs are transient on the free plan — copy out any
   lines you need to keep while they are visible.
3. Expired refresh tokens are swept daily by the worker
   (`A30_CREDENTIAL_SWEEP_INTERVAL_SECONDS` default 86400,
   `apps/worker/worker/main.py`); nothing to do here unless the logs show
   sweep failures.

## 6. Write it down — 4 minutes

1. One line per section above: PASS / FAIL / not checked, with the date.
2. Keep the lines in one place the next owner will find (for example the
   repo's `docs/PROJECT_STATUS.md` or the owner's own notes — do not put
   secrets in them).
3. Any FAIL becomes a task for the week, not a note to forget. If the same
   check fails two weeks in a row, treat it as a real problem, not a flaky
   free tier.

## What this routine does not cover

- Deploys and rollbacks: `docs/OPERATIONS_RUNBOOK.md`, sections 2.1 and 3.
  Render does not auto-deploy on push to `main`.
- Restores: `docs/DISASTER_RECOVERY.md`. Never restore into the live
  database first.
- Key rotation: `docs/OPERATIONS_RUNBOOK.md`, section 4. Rotate only on
  suspicion of a leak (or when the provider asks), not weekly.
- Monthly checks (usage limits, backup restore proof, dependency review):
  `docs/handover/MONTHLY_ROUTINE.md`.
- Expiry dates: `docs/handover/FREE_TIER_EXPIRY_CALENDAR.md`.

## Review notes (2026-12-05)

- The 20-minute total is a target set by this page, not a measured time:
  the runbooks give per-step times only for the owner-session checklist
  (about 10 minutes, `docs/OWNER_SESSION_CHECKLIST.md`), and the free-plan
  cold start (up to a minute) is excluded from the count. If the routine
  regularly takes longer, the page should say so rather than the owner
  skipping steps.
- No step here invents a check: every step cites a runbook section, a
  script, or a workflow that exists. The "write it down" step proposes a
  home for the weekly lines (`docs/PROJECT_STATUS.md` or the owner's notes)
  — no such log exists in the repo today, so that part is a proposal, not a
  sourced procedure.
- The Gmail 7-day expiry is the reason step 4 checks mail every week; while
  the OAuth client stays in Testing mode this check cannot be skipped
  (`docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md`).
- No Arabic text in this file, so the tanwin rule in
  `apps/web/src/i18n/arCopy.test.ts` does not apply here; the file was read
  first per task rules.
