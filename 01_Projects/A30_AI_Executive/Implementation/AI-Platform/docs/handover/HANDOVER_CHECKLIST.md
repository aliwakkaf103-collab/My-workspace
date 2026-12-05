# Handover checklist — A30 AI Executive

One checklist for handing the project to a new owner. Every item names a file
that exists in this repo; check each box only when the step is done. No
passwords, keys, or secret values are written here — those live in the hosting
dashboards and the owner's password manager, never in this repo
(`docs/OPERATIONS_RUNBOOK.md`, section 4).

## 1. Read first

- [ ] `01_Projects/A30_AI_Executive/AI_READ_FIRST.md` — the entry point for the
  project (repo root `AGENTS.md`, section 2).
- [ ] `01_Projects/A30_AI_Executive/AI_STATE.md` — the single source of current
  state, with verification dates (repo root `AGENTS.md`, section 2).
- [ ] `docs/PROJECT_STATUS.md` — project status under
  `01_Projects/A30_AI_Executive/Implementation/AI-Platform/docs/`.
- [ ] `docs/FINISH_LINE.md` — what is done and what is still open (11 items;
  item 7, restore proven, is yes since 2026-12-03).

## 2. Accounts and access (names only — no credentials here)

- [ ] Hosting: Render — web service `AI-Platform`, API service
  `a30-ai-platform-api`, Key Value `a30-ai-platform-redis`, database
  `a30-ai-platform-db` (`render.yaml`).
- [ ] Database: Neon project `A30 AI Executive`, region `aws-us-east-1`
  (`docs/DISASTER_RECOVERY.md`, section 1).
- [ ] Model: Google Gemini API key (`GEMINI_API_KEY`, `render.yaml`).
- [ ] Mail: SMTP settings (`SMTP_HOST`, `SMTP_PORT` 587, STARTTLS) and the
  owner's Gmail OAuth connection for transactional mail
  (`render.yaml`; `apps/api/app/email.py`; `apps/api/app/services/transactional_mail.py`).
- [ ] Analytics: PostHog, US Cloud, host `https://us.i.posthog.com`
  (`docs/POSTHOG_INTEGRATION.md`).
- [ ] Code and CI: GitHub repo `aliwakkaf103-collab/My-workspace`, branch
  `main` (`.github/workflows/`, repo root).
- [ ] Full service list: `docs/handover/ACCOUNTS_MAP.md`.
- [ ] Confirm the new owner can sign in to each dashboard above, and that the
  old owner's access is removed only after that works.

## 3. Secrets and keys to rotate or re-issue

Rotate a secret when it changes hands; the rotation table is in
`docs/OPERATIONS_RUNBOOK.md`, section 4. Names only:

- [ ] `GEMINI_API_KEY` (Render env).
- [ ] `APP_SECRET_KEY` — rotating it signs everyone out
  (`docs/OPERATIONS_RUNBOOK.md`, section 4).
- [ ] `OAUTH_TOKEN_ENCRYPTION_KEY` — rotating it makes stored OAuth tokens
  unreadable; affected Google accounts must be re-linked
  (`docs/OPERATIONS_RUNBOOK.md`, section 4).
- [ ] `SMTP_PASSWORD` and the Gmail OAuth connection (see
  `docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md` — the OAuth client is in Testing
  mode; refresh tokens expire after 7 days until the app is published).
- [ ] Database credentials / connection URLs (`A30_NEON_MIGRATION_URL`,
  `MIGRATION_DATABASE_URL`, `DB_*`) — rotate at the database provider first,
  then update Render (`docs/OPERATIONS_RUNBOOK.md`, section 4).
- [ ] Google OAuth client ID/secret.
- [ ] Workflow secrets in GitHub Secrets (`A30_PROD_DATABASE_URL`,
  `A30_BACKUP_PASSPHRASE`, `A30_DIGEST_TO`, SMTP secrets)
  (`docs/OPERATIONS_RUNBOOK.md`, section 4).
- [ ] Backup passphrase: a rotated passphrase does not affect old dumps — keep
  the old passphrase to decrypt them (`docs/OPERATIONS_RUNBOOK.md`,
  section 4).
- [ ] Support contact values (`SUPPORT_EMAIL`, `SUPPORT_WHATSAPP`) — set on
  the API service in the Render dashboard (`docs/SUPPORT_CONTACT_SETUP.md`).

## 4. Know the live system

- [ ] Web: `https://ai-platform-0f4e.onrender.com`; API:
  `https://a30-ai-platform-api.onrender.com` (`docs/OPERATOR_RUNBOOK.md`).
- [ ] Health checks: `GET /api/v1/livez`, `GET /api/v1/readyz`,
  `GET /api/v1/public/status`, owner only `GET /api/v1/admin/health`
  (`docs/OPERATOR_RUNBOOK.md`).
- [ ] Run the unauthenticated smoke check from the `AI-Platform` folder:
  `python scripts/postdeploy_smoke.py` (`docs/OPERATIONS_RUNBOOK.md`,
  section 1).
- [ ] Free plan sleeps when idle; the first request can take up to a minute —
  that is normal, not an outage (`docs/OPERATOR_RUNBOOK.md`).
- [ ] The API and the background worker run in the same Render service
  (`apps/api/render_entrypoint.py`, via `docs/OPERATIONS_RUNBOOK.md`,
  section 2).
- [ ] Phone control: the server allowlist is 17 command kinds (13 plus
  `device.vibrate`, `device.clipboard_set`, `device.open_url`, `device.ring`)
  (`apps/api/app/device_command_policy.py`, `COMMAND_ALLOWLIST`). Messages,
  calls and payments always need explicit approval in the web UI.
- [ ] What is NOT built: see `docs/release/V0_1_KNOWN_LIMITS.md` — automatic
  monitors are off (`A30_MONITORS_ENABLED` is not set), the supervisor is
  off, skills execution is off in production, and several features carry a
  "coming soon" badge and do not work yet.

## 5. Backups and recovery

- [ ] Weekly encrypted Neon dump: produced by the scheduled backup task
  running `scripts/neon_backup.py`; verify a new encrypted dump lands on the
  owner's cloud drive after each run (`docs/DISASTER_RECOVERY.md`, status
  banner 2026-12-03).
- [ ] Backup reporting: `docs/BACKUP_STATUS.md` — the script posts a result to
  `POST /api/v1/ops/backup-report`; a report is stale after
  `A30_BACKUP_MAX_AGE_DAYS` (default 8 days).
- [ ] A restore was proven end-to-end on 2026-12-03 (50 of 50 tables; 47
  identical row counts, 3 differing only by rows written after the dump)
  (`docs/DISASTER_RECOVERY.md`, status banner).
- [ ] Restore procedure: `docs/DISASTER_RECOVERY.md`, section 2, and the
  summary in `docs/OPERATIONS_RUNBOOK.md`, section 5. Never restore into the
  live database first — restore into a throwaway branch and compare counts.
- [ ] Old Render Postgres: suspended 2026-12-24, deleted about 2027-01-07;
  production does not use it (`docs/FREE_TIER_LIMITS_AND_MONITORING.md`).
- [ ] Expiry dates that matter: `docs/handover/FREE_TIER_EXPIRY_CALENDAR.md`.

## 6. Routines to take over

- [ ] Weekly, 20 minutes: `docs/handover/WEEKLY_ROUTINE.md`.
- [ ] Monthly: `docs/handover/MONTHLY_ROUTINE.md`.
- [ ] Daily checks and common tasks: `docs/OPERATOR_RUNBOOK.md` (Arabic) and
  `docs/OPERATIONS_RUNBOOK.md` (English).
- [ ] Owner session checks (about 10 minutes): `docs/OWNER_SESSION_CHECKLIST.md`.
- [ ] Deploy: Render does NOT auto-deploy on push to `main`; deploy with
  `scripts/render_deploy.py --go` or from the dashboard
  (`docs/RUNBOOK_QUICKSTART.md`).
- [ ] Roll back: `docs/OPERATIONS_RUNBOOK.md`, section 3. A rollback does not
  undo migrations — fix forward or restore from backup instead.

## 7. Open items the new owner inherits

- [ ] Google OAuth is in Testing mode — publish it to Production so refresh
  tokens stop expiring after 7 days (`docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md`).
- [ ] Automatic monitors are off — turning them on means setting
  `A30_MONITORS_ENABLED` (`docs/FREE_TIER_LIMITS_AND_MONITORING.md`).
- [ ] Neon usage check planned for 2026-12-31 (`docs/release/V0_1_KNOWN_LIMITS.md`).
- [ ] The free-tier table in `docs/FREE_TIER_LIMITS_AND_MONITORING.md` still
  frames the Neon cap as "account cap 360000 s per month"; Neon's current
  Free plan is 100 CU-hours per project per month (see that file's review
  notes).
- [ ] `docs/DISASTER_RECOVERY.md` sections 1–2 (written 2026-11-30) still
  describe Neon as a prepared destination, while the 2026-12-03 banner says
  production data lives in Neon — the lead still has to reconcile them (see
  that file's review notes).

## Review notes (2026-12-05)

- Every file named above was checked to exist in this worktree at base
  `a0ebc176` before writing this page.
- The 17-kind allowlist count was counted from `COMMAND_ALLOWLIST` in
  `apps/api/app/device_command_policy.py` (13 original kinds plus
  `device.vibrate`, `device.clipboard_set`, `device.open_url`, `device.ring`).
- The restore proof (2026-12-03, 50 tables) is taken from the
  `docs/DISASTER_RECOVERY.md` banner and its review notes; the exact row counts
  were not re-verified in this task.
- No Arabic text in this file, so the tanwin rule in
  `apps/web/src/i18n/arCopy.test.ts` does not apply here; the file was read
  first per task rules.
- `docs/INDEX.md` was not updated to list this new `docs/handover/` folder:
  this task creates one file only, so the index still has to be updated by
  the lead if the folder should be listed there.
- Link check (task 424, 2026-12-05): fixed one bare DISASTER_RECOVERY.md reference to `docs/DISASTER_RECOVERY.md` (target exists at base 64bee44; the file's own convention is the `docs/`-prefixed form, used 5 times elsewhere in this file). All other relative links in this file checked OK at base 64bee44.
