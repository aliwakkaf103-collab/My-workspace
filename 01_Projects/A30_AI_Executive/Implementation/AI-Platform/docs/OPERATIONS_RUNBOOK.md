# Operations runbook (owner)

Short, owner-facing procedures for the live deployment. This repository is public, so this
file names no hostnames, service names, project IDs, or schedule details. The private values
live in the owner's password manager and in the hosting dashboard, not in this repo.

- Live platform: one API service, one static web app, one Postgres database, one Redis
  instance, all on the hosting provider's free plan.
- Daily operation in Arabic: `docs/OPERATOR_RUNBOOK.md`. Backup/restore detail:
  `docs/DISASTER_RECOVERY.md`. Fresh-host deploy: `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`.

## Current hosting (2026-12-05 evening)

The Render services are suspended for billing. A Railway mirror runs a build of `main` from
`a30d2c9d` (redeployed 2026-12-06 12:23 +03, API only, worker off). Later `main` commits are not
deployed anywhere (source: `docs/PROJECT_STATUS.md`). Sections 2 to 4 below were written for
Render. Where they say "provider dashboard", use the Railway dashboard for the mirror. The
Render deploy script in 2.1 does not apply to Railway.

### Worker off: `A30_WORKER_DISABLED`

`apps/api/render_entrypoint.py` starts the queue worker as a subprocess unless
`A30_WORKER_DISABLED` or `A30_MAINTENANCE_MODE` is `1`, `true` or `yes`. The difference:
`A30_WORKER_DISABLED` runs the API alone and keeps it serving normally. `A30_MAINTENANCE_MODE`
also stops the worker, and the API answers with a maintenance error. With the worker off, the
log has no worker lines and queued background work waits until a worker runs again.

### Boot from Neon

When `A30_NEON_MIGRATION_URL` is set, the entrypoint checks
`a30_migration_control.migration_state` on Neon:

- Latest row is `completed` with source database `a30_ai_platform_db`: boot from Neon and skip
  the Render database. `MIGRATION_DATABASE_URL` is not needed.
- No such marker: `MIGRATION_DATABASE_URL` must be a PostgreSQL URL for the Render database.
  The entrypoint copies it to Neon first (`infra/backup/migrate_render_to_neon.py`). If the
  Render database is gone and there is no marker, boot stops with an error.

Then it runs `alembic upgrade head` as the database owner and starts the API (and worker, if
enabled) as `ai_app_user` using `POSTGRES_APP_PASSWORD` (at least 24 characters). Without
`A30_NEON_MIGRATION_URL`, `DB_HOST` and `DB_NAME` are also required.

Not verified from the repo: the Railway project settings and which variables are set there.

## 1. Check health

1. Open the API's readiness endpoint: `https://<api-host>/api/v1/readyz`. Expect HTTP 200
   with a ready status. `/api/v1/livez` answers "process is up"; readyz checks the database
   and dependencies. The free plan sleeps when idle, so the first request can take up to a
   minute; retry once before treating it as down.
2. Unauthenticated smoke check, from the `AI-Platform` folder:
   `python scripts/postdeploy_smoke.py`
3. Owner-session snapshot: sign in, then check `GET /api/v1/admin/health`.
4. External monitor: the uptime-monitor GitHub workflow runs daily against the live API;
   check its latest run under the repo's Actions tab.

### Symptom: the Help and Support screen shows no contact

The screen reads `GET /api/v1/support-contact`. When `SUPPORT_EMAIL` and
`SUPPORT_WHATSAPP` are unset in the API service's environment, the endpoint returns
`{"email": null, "whatsapp": null}` and the screen shows only its fallback line, by
design (no empty rows). Fix: set both variables in the hosting dashboard and redeploy;
setup detail in `docs/SUPPORT_CONTACT_SETUP.md`.

## 2. Read logs on the hosting provider

1. Open the provider dashboard and select the API service.
2. Open its Logs view. The API and the background worker run in the same service (the
   worker is a supervised subprocess that the entrypoint restarts on exit), so both log
   streams appear together. On the Railway mirror the worker is off, so expect API lines only.
3. Normal: HTTP access lines and periodic worker activity. Worry when you see repeated
   5xx responses, repeated worker restart lines, or database connection errors in bursts.
4. Logs are transient on the free plan. For anything you need to keep, copy the lines out
   while they are visible.

## 2.1 Trigger a deploy manually

A push to `main` does not deploy by itself (observed 2026-12-04): the agent that merges
starts the deploy after the checks pass. `render.yaml` declares
`autoDeployTrigger: checksPass` for the static web app and the API; that governs what the
provider does once a deploy is requested, it does not watch pushes on its own here.

From the `AI-Platform` folder:

    RENDER_API_KEY=... python scripts/render_deploy.py --service srv-xxxx [--clear-cache] [--go]

- Dry run by default: it prints the exact request and sends nothing. Add `--go` to send it.
- `RENDER_API_KEY` is read from the environment only and is never printed. Keep it in the
  provider dashboard or the repo's GitHub Secrets, never in a file.
- The service id (`srv-...`) is on the service's page in the hosting dashboard.
- `--clear-cache` forces a clean build; use it when a deploy keeps picking up stale
  dependencies.
- After the deploy, run section 1 (health checks) and compare the deployed version on the
  health page with the merge commit.

## 3. Roll back to a previous deploy

1. Provider dashboard -> the API service -> its deploy/events list.
2. Find the last known-good deploy (each entry names the commit it built).
3. Use the provider's "redeploy this deploy" action on it. The static web app has its own
   deploy list; roll it back the same way if the bad change was web-side.
4. Verify with section 1.
5. Database caution: a rollback does not undo migrations the bad deploy already applied.
   If the bad deploy ran a migration, do not roll back blindly - fix forward, or restore
   from backup (section 5) and then redeploy the good build.
6. Alternative: `git revert` the offending commit on a branch and merge it; the deploy
   must then be triggered (observed 2026-12-04: a push to main alone did not start a Render deploy). Prefer this when the previous deploy is too old.

## 4. Rotate a key

Secrets are set as environment variables on the API service in the provider dashboard
(values with `sync: false` in `render.yaml` are dashboard-only). Workflow secrets live in
the repo's GitHub Secrets. After changing any value, trigger a redeploy/restart of the
service so it picks the value up.

| Secret | Where it is set | Rotate when | Effect of rotating |
|---|---|---|---|
| `GEMINI_API_KEY` | provider env | suspected leak, or provider asks | model calls fail until the new key is valid; nothing else |
| `APP_SECRET_KEY` | provider env | suspected leak | all existing sessions are invalidated; everyone signs in again |
| `OAUTH_TOKEN_ENCRYPTION_KEY` | provider env | suspected leak | stored OAuth tokens become unreadable; affected Google accounts must be re-linked |
| `SMTP_PASSWORD` (and SMTP user/host if changing provider) | provider env | suspected leak or provider rotation | outbound email (invites, reset links, digest) fails until updated |
| Database credentials / connection URLs (`A30_NEON_MIGRATION_URL`, `MIGRATION_DATABASE_URL`, `DB_*`) | provider env | suspected leak or provider rotation | API and migrations cannot reach the database until updated; rotate at the database provider first, then update here |
| Google OAuth client ID/secret | provider env | suspected leak or Google console rotation | Google sign-in fails until updated |
| Workflow secrets (`A30_PROD_DATABASE_URL`, `A30_BACKUP_PASSPHRASE`, `A30_DIGEST_TO`, SMTP secrets) | GitHub Secrets | suspected leak | the digest/backup workflows fail until updated; a rotated backup passphrase does not affect old dumps - keep the old passphrase to decrypt them |

Never paste a secret into a file, issue, or log line. If one is ever committed or logged,
treat it as compromised: rotate it first, then clean up (see the root `SECURITY.md`).

## 5. Restore from backup

Full detail and the decrypt command are in `docs/DISASTER_RECOVERY.md`. Summary:

1. Take the newest encrypted dump from the owner's cloud drive (a new one is produced
   weekly by the scheduled backup task running `scripts/neon_backup.py`; that task now
   reads its Neon identifiers from the `NEON_PROJECT` / `NEON_BRANCH` environment
   variables).
2. Decrypt it locally with the documented openssl command and the backup passphrase.
3. Restore into a throwaway branch at the database provider and compare table and row
   counts against live.
4. Only if the counts look right, repoint the API's database environment variables at the
   restored branch and redeploy. Delete the throwaway branch when done.
5. A restore was proven end-to-end on 2026-12-03; the exact counts are in
   `DISASTER_RECOVERY.md`.
