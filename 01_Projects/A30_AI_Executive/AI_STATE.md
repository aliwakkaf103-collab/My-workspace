# A30 current state — verified facts only

Every line below was verified by running it. Each entry carries its verification date and method. If you did not re-verify it yourself, repeat the check before relying on it for anything important. Last full sweep: 2026-12-02 (all times Asia/Damascus).

## Works (verified)

- **Live task loop end-to-end.** 2026-12-02 08:18: register (201) → login (200) → create task (202) → worker picked it up in ~4 s → task `completed` at ~12 s with a real Arabic Gemini reply ("مرحباً! (Marhaban!)", model `gemini-3.5-flash-lite`, all 3 steps ok) on the production service `https://a30-ai-platform-api.onrender.com`.
- **Web command center serves.** `https://ai-platform-0f4e.onrender.com` returns 200 with the Arabic RTL shell.
- **API health.** `/api/v1/health/ready` and `/api/v1/health/live` return 200. Note: bare `/health` and `/docs` return 404 — only `/api/v1/*` paths exist.
- **Gemini key works.** 2026-12-02: live calls succeed with `gemini-3.5-flash-lite` and `gemini-flash-lite-latest`.
- **Test suites (on `main`, commit ad16386).** 97 unit tests pass in a clean env (89 pre-existing + 8 regression). Integration on PostgreSQL 16 + pgvector: 5 pass, 2 skipped (need a real LLM key in CI). Web: `npm ci && npm run build` OK, vitest 2/2, Playwright 2/2 (auth screen, CI mode).
- **Migrations 0001-0011** apply cleanly on PostgreSQL 16 with pgvector.

## Broken / known gaps (verified)

- **PR #49 must not be merged as-is.** Its head (6d7c5c3) contains all three bugs fixed by PR #50: lost PG role context after commit, audit UUID crash, retired gemini-2.5 models. Rebase it onto the new `main` first.
- **Free Gemini = lite models only.** 2026-12-02: `gemini-2.5-flash`/`gemini-2.5-pro` return 404 (retired for new keys), `gemini-pro-latest` and `gemini-flash-latest` return 429 (no free quota / exhausted). Answer quality is lite-tier until a paid plan exists (Ali cannot pay — treat as long-term).
- **Cold start.** Free Render API sleeps; first request after idle takes ~30-60 s. Expected, not a bug.
- **Empty personal DB.** No knowledge, memory, documents, or history. Answers are generic until Ali's knowledge flows in (see `Implementation/AI-Platform/docs/PERSONAL_KNOWLEDGE_FLOW.md`).
- **No Android app built.** No SDK in the build environment; docs describe a debug APK flow, unverified.
- **NATS/JetStream untested** (4 integration tests skip without a server).
- **Test-env coupling.** With `DATABASE_URL` exported, 3 unit tests fail from environment leakage (same on all branches). CI sets no DB vars and stays green. Test-hardening item, not a product bug.
- **Probe accounts.** Live DB contains test accounts `live-e2e-*@example.test` and `e2e-*@example.test` from verification. Deletable.

## Where things live

- Repo: `github.com/aliwakkaf103-collab/My-workspace` (private). Code root: `01_Projects/A30_AI_Executive/Implementation/AI-Platform`.
- Render (free, Virginia): static site `AI-Platform`, Docker web service `a30-ai-platform-api` (runs API + in-container worker via `apps/api/render_entrypoint.py`), Postgres `a30-ai-platform-db`, Redis `a30-ai-platform-redis`. Auto-deploy on checks-pass from `main`.
- Production env: `APP_ENV=production`, `MODEL_PROVIDER=gemini`, `POSTGRES_ENFORCE_APP_ROLE=true` (RLS enforced as `ai_app_user`).

_Last verified: see "Last full sweep" above. This file is the single source of current A30 state (README.md and AI_HANDOFF.md point here)._
