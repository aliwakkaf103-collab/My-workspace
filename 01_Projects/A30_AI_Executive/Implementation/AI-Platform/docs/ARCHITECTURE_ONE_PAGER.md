# A30 AI platform: architecture on one page

For someone new to the repo. Verified against the code on 2026-12-05 (commit `196805d4`).
Deeper detail: `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`, `docs/OPERATIONS_RUNBOOK.md`,
`docs/SECURITY_SOC_ARCHITECTURE.md`.

## The pieces

```
Browser / Android app (WebView)
        |
        v
Static web app -------------->  API service (one container runs two processes)
(apps/web, React + Vite)        - apps/api: FastAPI, serves /api/v1/*
on the host's free static       - apps/worker: queue consumer and periodic jobs
plan, SPA rewrite to            (same image, started by apps/api/render_entrypoint.py)
/index.html                          |
                                     v
                       Postgres (Neon free plan in production)
                       Redis (host's free keyvalue instance)
                                     |
                       External free services: Google Gemini (chat models
                       and TTS), Gmail push (optional), PostHog (analytics)
```

- **apps/web**: React + TypeScript (Vite). Built with `npm ci && npm run build`, served as
  static files. Arabic RTL is the default UI; `apps/web/src/i18n/translations.ts` holds
  every user-facing string.
- **apps/api**: FastAPI. Entrypoint in production is `apps/api/render_entrypoint.py`:
  it runs the Alembic migrations with the managed database owner, then starts the API and
  the worker as two processes in the same container, both using a restricted database
  role. Health: `/api/v1/readyz` (checks dependencies), `/api/v1/livez` (process is up).
- **apps/worker**: background jobs: agent task execution, Gmail maintenance, the
  conversation retention sweep (soft-deleted chats are hard-purged after 30 days, checked
  every 6 hours by default), credential sweep, budget warnings. Monitors and the agent
  supervisor ship in the code but stay off until `A30_MONITORS_ENABLED` is set.
- **apps/android**: Kotlin shell that loads the website in a WebView. Google sign-in is
  hidden inside it on purpose; email + password is the sign-in path there.
- **apps/skill_runner**: isolated runner for drafted skills. Skill execution is off in
  production.
- **packages/**: shared domain, contracts, policies and provider code used by api/worker.
- **infra/**: containers/Dockerfile.api, backup and Neon migration scripts.

## Data and tenancy

- One Postgres database; every table is scoped by tenant and users see only their own
  data (checked live with two test accounts).
- Production uses Neon (free plan). `render.yaml` still declares a Render Postgres for
  fresh-host setups; the old Render database is scheduled for suspension and production
  no longer depends on it. Details: `docs/DISASTER_RECOVERY.md`.
- Encrypted backups go to the owner's own cloud storage; one restore was proven on a
  throwaway branch (2026-12-03).

## Deploys

- The repo is public. The `main` branch is the only deployed branch; agents work on
  `b7/` branches and one lead agent merges and deploys.
- A push alone does not deploy (observed 2026-12-04). The merge agent triggers the deploy
  after checks pass; `scripts/render_deploy.py` triggers one by hand (dry run unless
  `--go`). See `docs/OPERATIONS_RUNBOOK.md` section 2.1.
- Gate before any deploy: `tsc --noEmit`, `vitest run` (apps/web), and `pytest`.

## Cost

Everything runs on free plans: hosting (static + one container + Redis), Neon, Gemini
quota, GitHub Actions. No paid feature exists; anything that needs payment is out of
scope by owner rule. Free-tier numbers and monitoring: `docs/FREE_TIER_LIMITS_AND_MONITORING.md`.

## Review notes (2026-12-05)

Task 65 — Architecture one pager review (branch `muse/architecture-one-pager-review`,
base `68c3855`). Every component named in this file was checked live against the repo
at base commit `68c3855` (raw.githubusercontent.com file fetches plus the GitHub tree
API); this file is identical at `68c3855` and at main tip `7adcab44` (checked 2026-12-05).
No body text was changed by this review.

Components confirmed to exist at their named paths: `apps/web`, `apps/api`,
`apps/worker`, `apps/android`, `apps/skill_runner`, `packages/` (`contracts`, `domain`,
`policies`, `providers`), `infra/`, `apps/api/render_entrypoint.py`,
`apps/web/src/i18n/translations.ts`, `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`,
`docs/OPERATIONS_RUNBOOK.md`, `docs/SECURITY_SOC_ARCHITECTURE.md`,
`docs/DISASTER_RECOVERY.md`, `docs/FREE_TIER_LIMITS_AND_MONITORING.md`,
`scripts/render_deploy.py`, `render.yaml`.

Renamed:

- `infra/Dockerfile.api` no longer exists at that path. The Dockerfile now lives at
  `infra/containers/Dockerfile.api` (the tree at `68c3855` lists
  `infra/containers/Dockerfile.api`, `Dockerfile.skill_runner`, `Dockerfile.web` and
  `Dockerfile.worker`). The "infra/" line above still names the old path.

Spot-checks against code (every claim checked first, batch-3 lesson):

- `/api/v1/readyz` and `/api/v1/livez` exist in `apps/api/app/main.py`.
- `apps/api/render_entrypoint.py` runs Alembic (`upgrade head`), then starts
  `worker.main` and uvicorn as two processes in the same container.
- Retention sweep: `A30_RETENTION_SWEEP_INTERVAL_SECONDS` defaults to 21600
  (6 hours) in `apps/worker/worker/main.py`; `A30_CONVERSATION_RETENTION_DAYS`
  defaults to 30 in `apps/api/app/services/conversation_retention.py`.
- Monitors stay off unless set: `A30_MONITORS_ENABLED` defaults to `false` in
  `apps/worker/worker/main.py`.
- The skill runner fails closed in staging/production (`apps/skill_runner/main.py`).
- `render.yaml` still declares a Render Postgres (`a30-ai-platform-db`, free plan)
  and a free Redis keyvalue instance.
- `scripts/render_deploy.py` is a dry run unless `--go` is passed.
- `apps/web/package.json` has `build` (`tsc --noEmit && vite build ...`) and `test`
  (`vitest run`).
- Android is a Kotlin shell (`apps/android/app/src/main/java/com/a30/executive/`).

Wording observations (not changed — lead decides):

- The Android line says Google sign-in is "hidden inside it on purpose". The code
  routes Google sign-in out of the WebView instead: `WebPolicy.kt` opens
  `accounts.google.com` in the system browser ("Google blocks sign-in inside
  embedded WebViews"), and the in-app sign-in screen is email + password. Consider
  "Google sign-in opens in the system browser, not inside the WebView" if the
  wording should be tightened.
- The Deploys line says agents work on `b7/` branches. Current practice for Muse
  is `muse/<topic>` branches per the lead's protocol; the lead may want to update
  the branch prefix named here.

Task 180 — Architecture one pager, links second pass (branch `muse/p3-architecture-one-pager`,
base `3211453d`, "MUSE_TASKS: batch 7 (179-228)", committed 2026-12-05T11:16:22+03:00).
Every path, folder and URL named in this file was re-checked live against the repo at
base `3211453d` (raw.githubusercontent.com file fetches plus GitHub tree pages; the
GitHub REST API was rate-limited, so no API calls were used). Body lines 1-67 are
unchanged since `7adcab44` except for the one fix below; the only change between
`7adcab44` and `3211453d` in this file was the Task 65 review notes.

Fixed (plainly wrong path):

- `infra/Dockerfile.api` does not exist (HTTP 404 at base `3211453d`). The Dockerfile
  now lives at `infra/containers/Dockerfile.api` (HTTP 200), alongside
  `Dockerfile.web`, `Dockerfile.worker` and `Dockerfile.skill_runner`. The "infra/"
  line now names `containers/Dockerfile.api`. This is the same rename Task 65
  flagged; the body text had not been updated.

Confirmed to exist at base `3211453d` (all HTTP 200): `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`,
`docs/OPERATIONS_RUNBOOK.md`, `docs/SECURITY_SOC_ARCHITECTURE.md`,
`docs/DISASTER_RECOVERY.md`, `docs/FREE_TIER_LIMITS_AND_MONITORING.md`,
`apps/api/render_entrypoint.py`, `apps/web/src/i18n/translations.ts`,
`scripts/render_deploy.py`, `render.yaml`; folders `apps/web`, `apps/api`,
`apps/worker`, `apps/android`, `apps/skill_runner`, `packages/`, `infra/` (GitHub tree
pages, HTTP 200); `packages/contracts`, `packages/domain`, `packages/policies`,
`packages/providers`; `infra/backup/` (contains `migrate_render_to_neon.py`,
`backup_postgres.sh`, `restore_postgres.sh`, `restore_rehearsal.py`,
`regrant_app_role.sql`) and `infra/scripts/` (contains `verify_gvisor.sh`) — so the
"backup and Neon migration scripts" wording in the "infra/" line is supported.

No URLs are named in this file, so there were no links to check beyond the repo paths
above. No other path was changed; the Task 65 wording observations (Android Google
sign-in wording, `b7/` branch prefix) are out of scope for a links-only pass and
remain for the lead to decide.
