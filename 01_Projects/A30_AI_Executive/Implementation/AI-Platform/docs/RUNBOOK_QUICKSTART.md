# A30 quickstart: run, test, deploy, probe

Short version. Details: `OPERATOR_RUNBOOK.md` (Arabic), `PRODUCTION_DEPLOYMENT_GUIDE.md`, `DISASTER_RECOVERY.md`. Run commands from `Implementation/AI-Platform/` unless stated.

## Addresses (production, Render free plan)
- Web https://ai-platform-0f4e.onrender.com , API https://a30-ai-platform-api.onrender.com . The free plan sleeps after idle time; the first request can take up to a minute. That is normal.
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
- Render does NOT auto-deploy on push to `main`. Deploy by API (`scripts/render_deploy.py --go`) or the dashboard, web and API separately. Only the lead agent merges, after a green local gate. Never run migrations on the production Neon branch by hand; the API applies them on start.
- Manual deploy: Render dashboard, or `RENDER_API_KEY=... python scripts/render_deploy.py --service srv-XXXX` (prints only; `--go` executes).
- After deploy: `python scripts/postdeploy_smoke.py`, then read the "Deployed commit" on `/admin/health` and compare with the merge commit.

## Live probe (a feature counts only after this)
1. Use a disposable account or the owner session through the real site UI. Never real user data. No model tasks and no TTS bursts in prod.
2. Probe the exact behavior on the deployed build, read the result from the live page or response.
3. Add one row with evidence to `docs/MATRIX_wave34.md` (or the Wave 5+ matrix). Update `../../AI_STATE.md` (at `01_Projects/A30_AI_Executive/AI_STATE.md`, not under `AI-Platform/`).
4. Clean up what you created (for example revoke a test invite). Never delete existing data.

## Android
- Build: `A30_API_BASE_URL=https://a30-ai-platform-api.onrender.com/api/v1/ gradle --no-daemon assembleRelease` (release needs an HTTPS URL; debug APK is `A30-debug-2.1.0.apk`). The lead built and unit-tested the DEBUG variant with `cd apps/android && gradle --offline -q testDebugUnitTest assembleDebug --console=plain` (JAVA_HOME JDK 17, ANDROID_HOME set, about 100 s). The release command above was not re-run by the lead.
- Device check so far: Firebase Test Lab Robo on Pixel 5 API 30. Status in `../../AI_STATE.md` (at `01_Projects/A30_AI_Executive/AI_STATE.md`, not under `AI-Platform/`).

## Secrets
Never in the repo, chats or logs. Env vars live in the Render dashboard. Credentials for logins come from the vault, not from files.

## Rules that never change
Free tier only. Never claim untested success. Keep "built and gated" separate from "live-probed". Do not touch the separate Image_to_PDF project.

## Review notes (2026-12-05)

Clarity pass and link check of this file only (task 46, branch `muse/runbook-quickstart-review`). No facts, numbers or dates changed. Arabic copy rules checked against `apps/web/src/i18n/arCopy.test.ts` (tanwin-then-alef ًا, never اً; `sfStep2` has no "(manifest)"): this file contains no Arabic wording, so no Arabic change was needed.

Changes made in this review:
- `AI_STATE.md` path corrected in two places (Live probe step 3, Android): the file lives at `01_Projects/A30_AI_Executive/AI_STATE.md`, i.e. `../../AI_STATE.md` from `AI-Platform/` — a bare `AI_STATE.md` under `AI-Platform/` returns 404 live. Source: live raw.githubusercontent.com check, 2026-12-05.

Link check (all fetched live from raw.githubusercontent.com, 2026-12-05, HTTP 200 unless noted):
- `docs/OPERATOR_RUNBOOK.md`, `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`, `docs/DISASTER_RECOVERY.md`, `docs/MATRIX_wave34.md` — exist.
- `scripts/pre_push_gate.sh`, `scripts/render_deploy.py`, `scripts/postdeploy_smoke.py`, `scripts/run_tests_isolated.sh`, `scripts/run_unit_sharded.sh`, `scripts/migration_dryrun_check.py`, `scripts/openapi_contract_check.py`, `scripts/rls_probe.py`, `infra/containers/docker-compose.yml`, `.env.example`, `migrations/alembic.ini` — exist.
- `.github/workflows/a30-source-validation.yml` — exists at the repo root, not under `AI-Platform/`; the file only names it, so no change.
- `AI_STATE.md` — 404 under `AI-Platform/` and under `AI-Platform/docs/`; exists at `01_Projects/A30_AI_Executive/AI_STATE.md` (fixed above).

Claims checked against code or a live source:
- Gate steps: `scripts/pre_push_gate.sh` runs `npx tsc --noEmit` and `npx vitest run` in `apps/web`, then `pytest -q` on even/odd halves of `tests/unit/test_*.py` with `-p no:cacheprovider`, and prints `GATE_OK` — matches this file.
- PR-only workflow: `.github/workflows/a30-source-validation.yml` triggers on `workflow_dispatch` and `pull_request` to `main` only (no push trigger) — matches "never runs on direct pushes to `main`".
- Deploy script: `scripts/render_deploy.py` is dry-run by default, `--go` sends, `--service` is required and must start with `srv-` — matches this file.
- Live endpoints, checked 2026-12-05 (Render free plan, first request slow as the file says): web `https://ai-platform-0f4e.onrender.com/` 200, `GET /api/v1/livez` 200, `GET /api/v1/readyz` 200, `GET /api/v1/public/status` 200.
- Android: `AI_STATE.md` confirms Firebase Robo run 4, Pixel 5 API 30, 2026-12-03 — matches this file.

Open items (not changed; left for the lead):
- "Render's old Postgres is suspended 2026-12-24" — no mention of Neon or that date was found in `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`; left as written, needs a checked source to confirm or correct.
- "It ran green on a throwaway PR on 2026-12-04" (workflow) and "debug APK is `A30-debug-2.1.0.apk`" — not verifiable from the fetched files; left as written.
- Base commit: task base was 68c3855, but the file was fetched from live `main`, which memory now records as advanced past 68c3855 (7adcab44, batch-3 first-8 merge) — the lead should rebase this patch against current `main` before applying.
