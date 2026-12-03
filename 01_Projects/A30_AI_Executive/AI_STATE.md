# A30 current state, verified facts only

Last full refresh: 2026-12-03 22:00 (Asia/Damascus). Every line says how it was checked. "Live" means checked on the deployed build. "Local" means unit or build tests only. The two are never added together.

## Counts (honest)

- Hardening list, waves 1 to 4 (51 ops, done first): 40 live-probed, 3 partial, 8 built and gated but not live-counted. Detail: Implementation/AI-Platform/docs/MATRIX_wave34.md.
- Tests on main: web 294 (tsc clean + vitest), API 717 + 717 = 1434 (pytest in two halves), Android 41 JVM unit tests. All local, run 2026-12-03 before the last push.
- Android: v2.1.0 APK builds (WebView of the website, phone control in Settings). NOT run on any device or emulator yet, so nothing about it is live.

## Live and working (probed on the deployed build)

- API https://a30-ai-platform-api.onrender.com and web https://ai-platform-0f4e.onrender.com serve; readyz OK; Arabic RTL shell.
- Production database is Neon (project A30 AI Executive, db a30_ai_platform_migrated). The Render database is an old copy, suspended 2026-12-24, deleted about 2027-01-07.
- Tenant isolation (RLS) probed live with two disposable accounts: zero overlap, cross-tenant reads return 404.
- Encrypted Neon dump on Drive (private). Restore proven 2026-12-03 on a throwaway Neon branch: 50 of 50 tables, 47 identical row counts, 3 differ only by rows written after the dump. Branch deleted.
- Worker idle backoff and readyz DB-ping cache are deployed (env 300/300). Backoff is unit-tested only.

## Built but not live-counted

- S21 per-route rate limits (unit only; no burst in prod). S14, S15 guards exist but are not wired to routes. S16, S17, P25 retry, P26 owner paths, S13 owner paths, owner POST /admin/invites: owner-only, unit-only. 404 for a stale conversation: unit-covered.
- Android WebView app: built, tests green, not run on a device.
- Skills execution stays OFF in production. Voice TTS: Google quota limited (429), one single call still to prove.

## Blocked or decided

- GitHub Actions: failing since 2026-11-30, cause not confirmed (my token cannot read billing). Render deploys do not depend on it.
- External CI: GitLab (private project, idle) blocks pipelines until phone verification, and Syria is not in its country list. Decision: the local gate scripts/pre_push_gate.sh is the standing check before every merge. This is local, not CI.
- Gemini free tier only has lite models. Ali cannot pay.

## Remaining (see Implementation/AI-Platform/docs/FINISH_LINE.md)

Ten items, each with a yes/no check. Ali's review of docs/AR_REVIEW.md (594 Arabic strings), live probes of the uncounted ops, one single TTS call, the APK check, and the Neon free-cap check on 2026-12-31.

## Where things live

- Repo: github.com/aliwakkaf103-collab/My-workspace (private). Code root: 01_Projects/A30_AI_Executive/Implementation/AI-Platform.
- Render free: static site, Docker API service (API + in-container worker), old Postgres. Auto-deploy from main.
- Waves 5 to 8 (48 ops: W5 13, W6 13, W7 12, W8 10) are REINSTATED by Ali on 2026-12-03 ("nothing is cancelled"). Not started. Nothing in them counts as done until it is tested and live-probed. Plan: Implementation/AI-Platform/docs/ops_plan.md.
- Guardrails: free tier only, A30_LOCKDOWN stays false, no model tasks or TTS bursts in prod, no cleanup of existing data.
