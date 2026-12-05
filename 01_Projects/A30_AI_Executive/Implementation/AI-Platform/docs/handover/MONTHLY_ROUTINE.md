# Monthly routine — A30 AI Executive

A monthly routine for the owner: usage limits, backups, and dependency
review. Built from the runbooks and the free-tier docs. Do it once a month,
same week each month, on top of the weekly routine
(`docs/handover/WEEKLY_ROUTINE.md`). No step here changes production on its
own — each step says what to check and where the fix lives.

## 1. Usage limits — free tier (about 15 minutes)

From `docs/FREE_TIER_LIMITS_AND_MONITORING.md`: Neon monthly usage, Gemini
quota, Render sleep frequency and backup freshness are not monitored — these
are manual checks today. Automatic alerts are off
(`A30_MONITORS_ENABLED` is not set).

1. **Neon** — open the Neon console and check the month's usage against the
   free plan: 100 CU-hours per project per month (the free-tier table still
   says "account cap 360000 s per month"; the CU-hours wording is the
   corrected one from that file's review notes). If usage is close to the
   cap, check what is using compute before the month ends — there is no paid
   fallback on this project.
2. **Render** — open the Render dashboard and check instance hours against
   the 750 free instance hours per workspace per month. One always-on
   service uses about 720–744 hours a month, so a second free web service
   would exhaust the pool (`docs/FREE_TIER_LIMITS_AND_MONITORING.md`,
   review notes).
3. **Gemini** — open AI Studio and check the project's free-tier usage. The
   active limits are shown per project; Google states they are not
   guaranteed. Over quota, users see a fallback message instead of a reply
   (`docs/FREE_TIER_LIMITS_AND_MONITORING.md`).
4. **GitHub Actions** — open the repo's Actions tab and check the month's
   runs. Public repos run on standard runners free, but artifacts expire:
   smoke 1 day, weekly backup 7 days, Android APK 14/7 days,
   source-validation 90 days (`docs/handover/FREE_TIER_EXPIRY_CALENDAR.md`).
5. Check the expiry calendar for anything due this month:
   `docs/handover/FREE_TIER_EXPIRY_CALENDAR.md` (for example the Neon usage
   check planned for 2026-12-31, and the old Render Postgres deletion about
   2027-01-07).

## 2. Backups (about 15 minutes)

From `docs/DISASTER_RECOVERY.md` and `docs/BACKUP_STATUS.md`:

1. Count the encrypted dumps on the owner's cloud drive: a weekly run means
   about 4–5 new dumps this month. If any week is missing, find out why
   before the next run — the schedule lives in the external backup task, not
   in this repo.
2. Pick the newest dump and prove it decrypts: the decrypt command is in
   `docs/DISASTER_RECOVERY.md`, and the passphrase is in the owner's
   password manager (never in the repo). A report that the script finished
   proves nothing about restorability — only a decrypt (and, monthly or
   better, a restore into a throwaway branch with table and row counts
   compared against live) proves it (`docs/BACKUP_STATUS.md`).
3. A restore was last proven end-to-end on 2026-12-03 (50 of 50 tables)
   (`docs/DISASTER_RECOVERY.md`, status banner). If no restore has been
   proven since, this month's check is overdue, not optional.
4. Check the backup report freshness: with reporting on, a report older
   than `A30_BACKUP_MAX_AGE_DAYS` (default 8 days) means the weekly job is
   overdue (`docs/BACKUP_STATUS.md`).
5. Confirm the old Render Postgres is gone or going as scheduled
   (suspended 2026-12-24, deleted about 2027-01-07) and that nothing still
   points at it (`docs/FREE_TIER_LIMITS_AND_MONITORING.md`).

## 3. Dependency review (about 20 minutes)

From `scripts/dependency_audit.py` and
`.github/workflows/a30-source-validation.yml` (repo root):

1. Run the offline audit from the `AI-Platform` folder:
   `python scripts/dependency_audit.py`. It reads `requirements.txt` and
   `apps/web/package.json` and reports, per dependency, the declared
   specifier, whether it is pinned, and (Python) the installed version. It
   does not call any vulnerability service — it tells you what to look up.
2. Check for known vulnerabilities: the source-validation workflow installs
   `pip-audit` and `bandit` and runs `pip-audit -r
   requirements-constraints.txt` plus `bandit -r apps/api apps/worker
   apps/skill_runner packages -ll`, and runs `npm audit` for the web app.
   That workflow is PR-only (it never runs on direct pushes to `main`), so
   for a monthly check run those three commands by hand, or open a
   throwaway PR and let the workflow run
   (`docs/RUNBOOK_QUICKSTART.md`).
3. Read the results before changing anything. A bump is a deliberate diff
   to `requirements-constraints.txt` — the file's own header says a
   dependency bump is a deliberate diff, not whatever PyPI serves at build
   time — and the Dockerfiles install with `-r requirements.txt -c
   requirements-constraints.txt`.
4. Known hold: `opentelemetry-api` is held at 1.45.3 on purpose — 1.46.0
   changed `get_logger()` and FastAPI then fails at app shutdown (seen in
   CI). Do not bump it without checking that first
   (`requirements-constraints.txt`, header comment).
5. After any bump, run the standing gate before merging anything:
   `bash scripts/pre_push_gate.sh` (tsc, vitest, pytest halves, prints
   `GATE_OK`) (`docs/RUNBOOK_QUICKSTART.md`). Only the lead agent merges.
   Never run migrations on the production Neon branch by hand; the API
   applies them on start.
6. Run the secret scan as part of the same pass:
   `python scripts/secret_scan.py` (`docs/OPERATOR_RUNBOOK.md`). If a
   secret ever appears in the repo or a log, treat it as compromised:
   rotate it first, then clean up (`docs/OPERATIONS_RUNBOOK.md`,
   section 4).

## 4. Accounts and access (about 10 minutes)

From `docs/handover/ACCOUNTS_MAP.md` and `docs/OPERATIONS_RUNBOOK.md`,
section 4:

1. Confirm the owner still has working sign-in to each dashboard: Render,
   Neon, Google Cloud (Gemini + OAuth), GitHub, PostHog. If any login is
   held by one person only, add a second way in this month.
2. Check the Google OAuth publish state: while the client is in Testing
   mode, refresh tokens expire after 7 days and transactional mail silently
   stops (`docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md`). Publishing to
   Production is still the open item.
3. Rotate nothing on a schedule. Rotate a secret only when a leak is
   suspected, a provider asks, or ownership changes hands — the rotation
   table is in `docs/OPERATIONS_RUNBOOK.md`, section 4. Remember: rotating
   `APP_SECRET_KEY` signs everyone out, and rotating
   `OAUTH_TOKEN_ENCRYPTION_KEY` makes stored OAuth tokens unreadable.
4. Check the support contact values (`SUPPORT_EMAIL`,
   `SUPPORT_WHATSAPP`) are still set and still correct
   (`docs/SUPPORT_CONTACT_SETUP.md`).

## 5. Write it down (about 5 minutes)

1. One line per section: PASS / FAIL / not checked, with the date and the
   numbers found (Neon CU-hours used, Render instance hours, Gemini usage,
   dump count, audit findings).
2. Keep the lines with the weekly routine's lines (see
   `docs/handover/WEEKLY_ROUTINE.md`, step 6).
3. Any FAIL becomes a task with an owner and a date. A dependency with a
   known vulnerability and no fix planned is a risk to record, not a line
   to skip.

## Review notes (2026-12-05)

- No monthly routine existed in the repo before this page: the runbooks
  cover daily/weekly operation (`docs/OPERATOR_RUNBOOK.md`,
  `docs/OPERATIONS_RUNBOOK.md`) and the free-tier doc lists the unmonitored
  items, but no document sets a monthly cadence. The cadence and the
  time estimates on this page are set by this page, not quoted from a
  source — the checks themselves are all sourced.
- The `pip-audit` / `bandit` / `npm audit` commands are quoted from
  `.github/workflows/a30-source-validation.yml` (repo root); that workflow
  is PR-only, so running them by hand monthly is this page's proposal, not
  a documented procedure.
- The Neon "100 CU-hours per project per month" wording comes from the
  review notes of `docs/FREE_TIER_LIMITS_AND_MONITORING.md`, not its table
  (which still says "account cap 360000 s per month").
- The exact monthly reset day for Neon and Render is not in the repo; see
  `docs/handover/FREE_TIER_EXPIRY_CALENDAR.md` review notes.
- The server allowlist is 17 kinds now (13 plus `device.vibrate`,
  `device.clipboard_set`, `device.open_url`, `device.ring`) and expired
  refresh tokens are swept daily — both are automatic and need no monthly
  step; they are recorded here so the monthly reviewer does not go looking
  for them. Sources: `apps/api/app/device_command_policy.py`
  (`COMMAND_ALLOWLIST`); `apps/worker/worker/main.py`
  (`A30_CREDENTIAL_SWEEP_INTERVAL_SECONDS` default 86400).
- No Arabic text in this file, so the tanwin rule in
  `apps/web/src/i18n/arCopy.test.ts` does not apply here; the file was read
  first per task rules.
