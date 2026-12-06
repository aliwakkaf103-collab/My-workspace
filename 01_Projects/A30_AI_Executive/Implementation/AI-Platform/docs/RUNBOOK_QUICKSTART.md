# A30 quickstart: run, test, deploy, probe

Short version. Details: `OPERATOR_RUNBOOK.md` (Arabic), `PRODUCTION_DEPLOYMENT_GUIDE.md`, `DISASTER_RECOVERY.md`. Run commands from `Implementation/AI-Platform/` unless stated.

## Addresses (production)
- Web https://a30-ai-executive.pages.dev (Cloudflare Pages; it proxies `/api` to the API). The API itself runs on a Railway mirror while Render is suspended for billing; the mirror URL lives in the owner's Railway dashboard, not in this repo. The old Render addresses (ai-platform-0f4e.onrender.com, a30-ai-platform-api.onrender.com) are suspended; see `MIRROR_HOSTING_RUNBOOK.md`.
- Health: `GET /api/v1/livez`, `/api/v1/readyz`, `/api/v1/public/status`. Owner only: `/admin/health` (health card), `/admin/email-log`, invites list, audit log.
- Database: Neon (project A30 AI Executive). Render's old Postgres is suspended 2026-12-24.

## Run locally
- Docker: `cp .env.example .env`, edit secrets, then `docker compose -f infra/containers/docker-compose.yml up --build`.
- API only (SQLite, dev only, never prod): `APP_ENV=development PYTHONPATH=apps/api:packages/domain:packages/contracts:packages/policies:packages/providers uvicorn app.main:app --reload --port 8000`.
- Migrations: `alembic -c migrations/alembic.ini upgrade head` with `DATABASE_URL` set.

## Test (the standing gate before every merge)
- `bash scripts/pre_push_gate.sh` runs tsc, vitest and the pytest halves, locally. The PR-only workflow `a30-source-validation.yml` (e2e, RLS integration, python, Bandit security gate) never runs on direct pushes to `main`; it ran green on a throwaway PR on 2026-12-04. The local gate stays the check before every push. It runs `npx tsc --noEmit` and `npx vitest run` in `apps/web`, then `pytest -q` on two halves of `tests/unit/test_*.py` (even and odd files, `-p no:cacheprovider`), and prints GATE_OK.
- Isolated unit runs: `bash scripts/run_tests_isolated.sh` or `bash scripts/run_unit_sharded.sh 4 0` (then 1, 2, 3).
- Other checks: `python scripts/migration_dryrun_check.py`, `python scripts/openapi_contract_check.py`, `python scripts/rls_probe.py`.

## Deploy
- Web: Cloudflare Pages builds `main` from GitHub automatically. API (Railway mirror): auto-deploy is OFF, a person clicks Deploy in the Railway dashboard (see `MIRROR_HOSTING_RUNBOOK.md`). Only the lead agent merges, after a green local gate. Never run migrations on the production Neon branch by hand; the API applies them on start.
- When Render resumes: Render does NOT auto-deploy on push to `main`. Deploy by API (`scripts/render_deploy.py --go`) or the dashboard, web and API separately. Manual deploy: Render dashboard, or `RENDER_API_KEY=... python scripts/render_deploy.py --service srv-XXXX` (prints only; `--go` executes).
- After deploy: `python scripts/postdeploy_smoke.py`, then read the "Deployed commit" on `/admin/health` and compare with the merge commit.

## Live probe (a feature counts only after this)
1. Use a disposable account or the owner session through the real site UI. Never real user data. No model tasks and no TTS bursts in prod.
2. Probe the exact behavior on the deployed build, read the result from the live page or response.
3. Add one row with evidence to `docs/MATRIX_wave34.md` (or the Wave 5+ matrix). Update `../../AI_STATE.md` (at `01_Projects/A30_AI_Executive/AI_STATE.md`, not under `AI-Platform/`).
4. Clean up what you created (for example revoke a test invite). Never delete existing data.

## Android
- Build: `A30_API_BASE_URL=https://a30-ai-executive.pages.dev/api/v1/ gradle --no-daemon assembleRelease` (the Pages proxy forwards to the live API) (release needs an HTTPS URL; debug APK is `A30-debug-2.1.0.apk`). The lead built and unit-tested the DEBUG variant with `cd apps/android && gradle --offline -q testDebugUnitTest assembleDebug --console=plain` (JAVA_HOME JDK 17, ANDROID_HOME set, about 100 s). The release command above was not re-run by the lead.
- Device check so far: Firebase Test Lab Robo on Pixel 5 API 30. Status in `../../AI_STATE.md` (at `01_Projects/A30_AI_Executive/AI_STATE.md`, not under `AI-Platform/`).

## Secrets
Never in the repo, chats or logs. Env vars live in the host dashboard (Railway for the mirror today, Render when it resumes). Credentials for logins come from the vault, not from files.

## Rules that never change
Free tier only. Never claim untested success. Keep "built and gated" separate from "live-probed". Do not touch the separate Image_to_PDF project.
