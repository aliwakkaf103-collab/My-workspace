# Deploy checklist

How to deploy the live web app and API, and how to check they are live.
The live deployment is defined in `render.yaml` (read-only): static web
service `AI-Platform`, API service `a30-ai-platform-api` (Docker, free plan),
key-value store `a30-ai-platform-redis`, database `a30-ai-platform-db`.
Source: `render.yaml`, lines 2-5 and 36-47; `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`,
section 4.

Live URLs:

- Web: `https://ai-platform-0f4e.onrender.com`
- API: `https://a30-ai-platform-api.onrender.com`

Source: `docs/RUNBOOK_QUICKSTART.md`, "Addresses (production, Render free
plan)"; `render.yaml`, lines 63-67.

## Before deploying

1. Run the standing gate before every merge: `bash scripts/pre_push_gate.sh`
   from `AI-Platform/`. It runs `npx tsc --noEmit` and `npx vitest run` in
   `apps/web`, then `pytest -q` on two halves of `tests/unit/test_*.py`, and
   prints `GATE_OK`. Source: `docs/RUNBOOK_QUICKSTART.md`, "Test".
2. Only the lead agent merges to `main`. Source: `docs/RUNBOOK_QUICKSTART.md`,
   "Deploy".

## Deploy

A push to `main` does not deploy by itself (observed 2026-12-04). The agent
that merges starts the deploy after the checks pass. Source:
`docs/OPERATIONS_RUNBOOK.md`, section 2.1.

Deploy web and API separately, from the `AI-Platform/` folder:

```bash
RENDER_API_KEY=... python scripts/render_deploy.py --service srv-xxxx [--clear-cache] [--go]
```

- The script is a dry run by default: it prints the exact request and sends
  nothing. Add `--go` to send it. Source: `docs/OPERATIONS_RUNBOOK.md`,
  section 2.1; `docs/RUNBOOK_QUICKSTART.md`, "Deploy".
- The service id (`srv-...`) is on the service's page in the hosting
  dashboard. Source: `docs/OPERATIONS_RUNBOOK.md`, section 2.1.
- `--clear-cache` forces a clean build; use it when a deploy keeps picking up
  stale dependencies. Source: `docs/OPERATIONS_RUNBOOK.md`, section 2.1.
- `RENDER_API_KEY` is read from the environment only and is never printed.
  Keep it in the provider dashboard or the repo's GitHub Secrets, never in a
  file. Source: `docs/OPERATIONS_RUNBOOK.md`, section 2.1.
- What each deploy builds: web runs `npm ci && npm run build` in
  `apps/web` and publishes `dist` (source: `render.yaml`, lines 6-8); the API
  builds `infra/containers/Dockerfile.api` and starts with
  `python /app/apps/api/render_entrypoint.py` (source: `render.yaml`, lines
  40-43).
- Never run migrations on the production database by hand; the API applies
  them on start. Source: `docs/RUNBOOK_QUICKSTART.md`, "Deploy".

## Check they are live

The free plan sleeps after idle time; the first request can take up to a
minute. That is normal. Retry once before treating the service as down.
Source: `docs/RUNBOOK_QUICKSTART.md`, "Addresses"; `docs/OPERATIONS_RUNBOOK.md`,
section 1.

1. Web: open `https://ai-platform-0f4e.onrender.com` and expect HTTP 200.
   Source: `docs/RUNBOOK_QUICKSTART.md`, "Review notes" (live check
   2026-12-05: web returns 200).
2. API liveness: `GET https://a30-ai-platform-api.onrender.com/api/v1/livez`
   — expect 200 `{"data": {"status": "alive"}}`. It answers "process is up"
   only. Source: `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`, section 2 step 4;
   `docs/OPERATIONS_RUNBOOK.md`, section 1.
3. API readiness: `GET https://a30-ai-platform-api.onrender.com/api/v1/readyz`
   — expect 200 with `{"data": {"status": "ready", "db": "ok", ...}}`. It
   checks the database and dependencies, and returns 503 when the database
   is not ready. This is also the path Render probes (`healthCheckPath:
   /api/v1/readyz` in `render.yaml`, line 47). Source:
   `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`, section 2 step 4;
   `docs/OPERATIONS_RUNBOOK.md`, section 1.
4. Public status: `GET /api/v1/public/status` — expect 200. Source:
   `docs/RUNBOOK_QUICKSTART.md`, "Addresses".
5. Run the smoke pack from the `AI-Platform/` folder:
   `python scripts/postdeploy_smoke.py`. It hits the live deployment and
   exits 0 when all checks pass. It is read-only by default; write checks
   are opt-in flags (`A30_SMOKE_WRITE_DOCS`, `A30_SMOKE_WRITE_TASKS`).
   Source: `scripts/postdeploy_smoke.py`, header comment;
   `docs/OPERATIONS_RUNBOOK.md`, section 1.
6. Confirm the deployed version: sign in and read the "Deployed commit" on
   `/admin/health` (owner only), then compare it with the merge commit.
   Source: `docs/RUNBOOK_QUICKSTART.md`, "Deploy";
   `docs/OPERATIONS_RUNBOOK.md`, section 1 (owner-session snapshot:
   `GET /api/v1/admin/health`).
7. External monitor: the uptime-monitor GitHub workflow runs daily against
   the live API; check its latest run under the repo's Actions tab. Source:
   `docs/OPERATIONS_RUNBOOK.md`, section 1.

## If it is down

- Read the API logs in the provider dashboard (API and background worker run
  in the same service, so both log streams appear together). Worry about
  repeated 5xx responses, repeated worker restart lines, or database
  connection errors in bursts. Logs are transient on the free plan — copy out
  anything you need to keep. Source: `docs/OPERATIONS_RUNBOOK.md`, section 2.
- Roll back from the provider dashboard: redeploy the last known-good deploy
  (each entry names the commit it built). The web app has its own deploy list;
  roll it back the same way if the bad change was web-side. A rollback does
  not undo migrations the bad deploy already applied — do not roll back
  blindly if a migration ran; fix forward or restore from backup. Source:
  `docs/OPERATIONS_RUNBOOK.md`, section 3.

## Review notes (2026-12-05)

- The live URLs and endpoints above were last live-checked 2026-12-05 in the
  runbooks' own review notes (web 200, `/api/v1/livez` 200, `/api/v1/readyz`
  200, `/api/v1/public/status` 200). They were not re-checked from this
  worktree; a fresh check is one `curl` each if the deploy looks wrong.
- `docs/OPERATIONS_RUNBOOK.md` deliberately names no hostnames or service
  ids (the repository is public); the URLs and service names here come from
  `docs/RUNBOOK_QUICKSTART.md`, `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`, and
  `render.yaml` instead.
- The service ids (`srv-...`) for the deploy command live only in the hosting
  dashboard; they are not in the repo, so this page cannot list them.
- A fresh-host (non-Render) deploy is a different path — Docker Compose on a
  self-hosted host with gVisor — and is covered in
  `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`, sections 1-2, not here.
