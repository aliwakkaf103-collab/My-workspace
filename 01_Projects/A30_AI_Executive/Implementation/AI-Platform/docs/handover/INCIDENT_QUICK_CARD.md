# Incident quick card — the app is down

One page for the owner. Full detail: `docs/OPERATIONS_RUNBOOK.md`,
`docs/OPERATOR_RUNBOOK.md` (Arabic, daily operation),
`docs/DISASTER_RECOVERY.md` (backup and restore).

## 1. Is it actually down?

- The free plan sleeps when idle. The first request can take up to a minute.
  Wait a minute, then retry once before treating it as down.
  Source: `docs/OPERATIONS_RUNBOOK.md` §1 step 1.
- Web: `https://ai-platform-0f4e.onrender.com`
  API readiness: `GET https://a30-ai-platform-api.onrender.com/api/v1/readyz`
  Expect HTTP 200 with a ready status.
  Source: `docs/RUNBOOK_QUICKSTART.md`; `docs/OPERATIONS_RUNBOOK.md` §1.
- `livez` means the process is up; `readyz` means the database and
  dependencies are ready. If `livez` answers but `readyz` fails, the app is
  up and a dependency (usually the database) is the problem.
  Source: `docs/OPERATIONS_RUNBOOK.md` §1 step 1.

## 2. Check in this order

1. `GET /api/v1/livez`, `GET /api/v1/readyz`, `GET /api/v1/public/status`
   (`public/status` reflects the lockdown state).
   Source: `docs/OPERATOR_RUNBOOK.md`, health table.
2. Unauthenticated smoke check, from the `AI-Platform` folder:
   `python scripts/postdeploy_smoke.py`
   Source: `docs/OPERATIONS_RUNBOOK.md` §1 step 2.
3. Owner-session snapshot: sign in, then `GET /api/v1/admin/health`.
   Source: `docs/OPERATIONS_RUNBOOK.md` §1 step 3.
4. External monitor: the uptime-monitor GitHub workflow
   (`.github/workflows/a30-uptime-monitor.yml`) runs daily against the live
   API; check its latest run under the repo's Actions tab.
   Source: `docs/OPERATIONS_RUNBOOK.md` §1 step 4;
   `docs/DISASTER_RECOVERY.md` status banner (daily probes).
5. Render dashboard → the API service → Logs. The API and the background
   worker run in the same service, so both log streams appear together.
   Worry when you see repeated 5xx responses, repeated worker restart lines,
   or database connection errors in bursts. Logs are transient on the free
   plan — copy out any lines you need to keep while they are visible.
   Source: `docs/OPERATIONS_RUNBOOK.md` §2.

## 3. Common causes

- **Slow or not opening:** free-plan cold start. Wait a minute, then try
  `livez`. This is normal, not an outage.
  Source: `docs/OPERATOR_RUNBOOK.md`, "When something goes wrong".
- **`readyz` fails:** open the Render logs and look for a database error.
  Production data lives in Neon; the old Render Postgres is suspended
  2026-12-24. Do not open the database IP allowlist to `0.0.0.0/0` for a
  one-off check.
  Source: `docs/OPERATOR_RUNBOOK.md`; `docs/DISASTER_RECOVERY.md` §1 and
  status banner.
- **Users cannot sign in:** check that lockdown is off (`A30_LOCKDOWN`) and
  that the invite code is right. Expired refresh tokens are swept daily, so
  a stale session is not left lying around.
  Source: `docs/OPERATOR_RUNBOOK.md`, "When something goes wrong"; lead
  note 2026-12-05 11:46 (daily refresh-token sweep).
- **Verification email does not arrive:** check the send log and the `SMTP_*`
  settings on Render.
  Source: `docs/OPERATOR_RUNBOOK.md`, "When something goes wrong".
- **Suspected leaked key:** rotate it at its provider first, then update the
  variable on Render. Never paste a secret into a file, issue, or log line.
  Source: `docs/OPERATIONS_RUNBOOK.md` §4; `docs/OPERATOR_RUNBOOK.md`.

## 4. What not to do

- Do not roll back blindly if the bad deploy already applied a migration:
  a rollback does not undo migrations. Fix forward, or restore from backup
  (`docs/DISASTER_RECOVERY.md`) and then redeploy the good build.
  Source: `docs/OPERATIONS_RUNBOOK.md` §3 step 5.
- Do not treat a green readiness endpoint as proof that a backup or restore
  works. A restore was proven end-to-end on 2026-12-03; re-prove it after
  any change to the backup path.
  Source: `docs/DISASTER_RECOVERY.md` §4.
- There is no continuous monitoring or instant alerting; the daily workflow
  check is what exists. Do not assume someone was paged.
  Source: `docs/OPERATOR_RUNBOOK.md`, "What this guide does not cover".

## 5. After the incident

- Write down what happened, the times, and the fix in
  `01_Projects/A30_AI_Executive/AI_STATE.md` (repo-relative path; there is
  no `AI_STATE.md` under `AI-Platform/`).
  Source: `docs/ROLLBACK_REHEARSAL.md` step 8; `docs/DISASTER_RECOVERY.md`
  review notes.
- If a deploy caused it, see `docs/handover/ROLLBACK_QUICK_CARD.md`. If data
  was lost, see `docs/handover/RESTORE_QUICK_CARD.md`.

## Review notes (2026-12-05)

- The daily refresh-token sweep is from the lead's note (2026-12-05 11:46);
  its code location was not pinned in this task, so the claim is attributed
  to the lead, not to a file.
- "Render Postgres suspended 2026-12-24" is stated in
  `docs/DISASTER_RECOVERY.md` (status banner and §1); the exact expiry
  timestamp there (`2026-12-24T14:15:50Z`) was not re-verified here.
- `docs/OPERATOR_RUNBOOK.md` still carries a 2026-12-03 note saying GitHub
  Actions was failing account-wide since 2026-11-30; `docs/DISASTER_RECOVERY.md`
  says Actions is healthy again as of 2026-12-04. This card follows the
  newer statement and does not repeat the stale one.
- No Arabic wording in this file; `apps/web/src/i18n/arCopy.test.ts` was
  read first per protocol (tanwin-then-alef, `sfStep2` has no "(manifest)").
- Link check (task 424, 2026-12-05): fixed one bare DISASTER_RECOVERY.md reference to `docs/DISASTER_RECOVERY.md` (target exists at base 64bee44; the file's own convention is the `docs/`-prefixed form, used 7 times elsewhere in this file). All other relative links in this file checked OK at base 64bee44.
