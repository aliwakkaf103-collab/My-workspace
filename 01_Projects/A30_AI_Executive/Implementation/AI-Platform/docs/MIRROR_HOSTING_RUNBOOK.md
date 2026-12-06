# API mirror hosting runbook (Render suspended)

Status date: 2026-12-05. No secret values appear in this file, only variable names.

## Why a mirror exists
The Render web and API services were suspended for billing. The Render database is also suspended. The API can boot straight from Neon (boot-from-Neon patch, commit d8776ac1), so it can run on any host that builds `infra/containers/Dockerfile.api`.

## What is running now (live-probed)
- Host: Railway, one service, API only, trial credit (30 days or $5), no card.
- Build: main as of commit a8ab5e7e (redeployed 2026-12-06 about 13:55 +03 after a fresh backup; migrations through 0044 applied, Neon head 0044_web_search_usage verified read-only). Search env set on Railway: A30_SEARCH_PROVIDER=tavily and A30_SEARCH_API_KEY (free tier, key in the vault only). Auto-deploy is OFF, so pushes to main do not reach it. To redeploy: in Railway, connect branch main to the production environment with auto-deploy left disabled, then click Deploy.
- Worker is ON (`A30_WORKER_DISABLED=false`) and `A30_MAINTENANCE_MODE=false`. Do not use `A30_MAINTENANCE_MODE=true` to turn the worker off: it also makes the API answer 503 to login and writes.
- Web: Cloudflare Pages `a30-ai-executive` proxies `/api` to the mirror through its `API_ORIGIN` setting.
- PASS on the mirror: boot from Neon with no Render variables (readyz 200, db ok, worker degraded only), qa account login, contacts create/patch/delete, quiet-hours API round trip, chat guard, skill-template and skill-run GETs through the Pages proxy, notifications, agent definitions, tasks, projects.
- NOT tested: quiet-hours silencing of a real notification, the approval_timeout JSON write (worker job), the rendered web UI, the phone app, memory use on Railway.

## Service settings
- Root directory: the `AI-Platform` folder. Builder: Dockerfile `infra/containers/Dockerfile.api`.
- Start command: `python /app/apps/api/render_entrypoint.py`. Health check: `/api/v1/readyz`.
- Port: do not set `PORT`. The host injects it and `render_entrypoint.py` reads it.

## Variables (names only)
Same values as Render, copied by a private route and never typed in chat: `A30_NEON_MIGRATION_URL`, `POSTGRES_APP_PASSWORD` (must equal the Render value, otherwise the Neon app role password changes), `OAUTH_TOKEN_ENCRYPTION_KEY`, `APP_SECRET_KEY` (changing it logs everyone out), `GEMINI_API_KEY`, the Google sign-in variables, `SMTP_*` if mail is used.

Set fresh: `APP_ENV=production`, `MODEL_PROVIDER=gemini`, `A30_WORKER_DISABLED=false` (worker on since 2026-12-06 14:01 +03; set true to turn it off), `A30_MAINTENANCE_MODE=false`, `COOKIE_SECURE=true`, `POSTGRES_ENFORCE_APP_ROLE=true`, `CORS_ALLOWED_ORIGINS` and `PUBLIC_APP_URL` set to the Pages origin, and the pool variables `DB_POOL_MIN_SIZE=0`, `DB_POOL_MAX_SIZE=3`, `DB_POOL_MAX_IDLE_SECONDS=10`.

Leave unset: `MIGRATION_DATABASE_URL`, `DB_HOST`, `DB_PORT`, `DB_NAME`, `REDIS_URL`, `PORT`. Without `REDIS_URL` the readiness check reports the worker heartbeat as unknown instead of failing.

## Putting secrets on a new host without chat
1. A script reads the values from the Render API into a private file. Nothing is printed or sent.
2. The values are entered in the host's dashboard from that file (a raw env editor works), then the file is deleted.
3. No secret goes through messages, task text, docs or commits.

## Hosts checked and rejected (free, no card)
- Hugging Face Docker spaces: free tier not available for this use.
- Koyeb and Northflank: ask for a card.
- Back4app free containers: stop after 60 minutes. A parked plan is kept in the owner's notes only; it was never run.
No free always-on host without a card was found. Railway is a trial, not a permanent home.

## Switching back when Render resumes
1. Redeploy the Render API and web at current main (Render does not reliably auto-deploy; use the deploy API and compare status and commit).
2. Probe readyz and a qa login on Render.
3. Set Pages `API_ORIGIN` back to the Render API origin and redeploy Pages.
4. Remove the Railway service.
5. Keep the Render database until its expiry date (2026-12-24); the boot-from-Neon patch means the API no longer needs it.

## Limits and cautions
- Watch the Railway trial credit. If it runs low, remove the service rather than add a card.
- The Pages origin must be in the Google OAuth redirect URIs for sign-in to work through Pages.
- Cloudflare returns 403 to the default Python user agent on the Pages URL. Probe scripts need a browser-like User-Agent.
