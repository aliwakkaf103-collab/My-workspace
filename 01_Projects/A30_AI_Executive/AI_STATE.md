# A30 current state, verified facts only

Last refresh: 2026-12-03 ~22:45 (owner local time (UTC+3)). Every line says how it was checked. "Live" means checked on the deployed build. "Local" means unit or build tests only. The two are never added together.
Numbers below were re-checked by the lead at 2026-12-03 ~23:10 +03 against the deployed commit 4cc4b379, the local gate and live probes.

## Counts (honest)

- Hardening list, waves 1 to 4 (51 ops): **41 live-probed, 4 partial, 6-7 owner-only or unit-only, 1 not provable live** (S21 route limits). Tally as of 2026-12-03 22:03 (waves 1 to 4); Wave 5 is counted separately below. Detail: Implementation/AI-Platform/docs/MATRIX_wave34.md.
- Tests on main 4cc4b379 (local gate `scripts/pre_push_gate.sh`, not CI): tsc clean, web vitest 313, API pytest 714 passed + 753 passed in two halves with 1 known failure (test_android_p6_structure test_01, RECORD_AUDIO manifest check, also fails on the previous main). Android: 41 JVM unit tests (last run before Wave 5; not re-run after it).
- Deployed commit: `4cc4b379` (API and web both live, pushed and deployed 2026-12-03 ~22:49). Before that the owner health card showed `cc018d99`, then `0ec72f61` (Wave 5 merge) was live for a few minutes.

## Live and working (probed on the deployed build)

- API https://a30-ai-platform-api.onrender.com and web https://ai-platform-0f4e.onrender.com serve; readyz OK; Arabic RTL shell.
- Owner session through the real site UI, probed 2026-12-03 ~22:31-22:35 with Ali's owner account: sign-in is recorded in the audit log; /admin/health card loads (tasks 24h: 37 completed, 2 failed; messages 194; outbox pending 0; accounts 39); /admin/email-log loads (empty, so retry-failed has no row to test); invites list loads, a clearly named test invite was created and revoked at once (never used).
- Production database is Neon (project A30 AI Executive, db a30_ai_platform_migrated). The Render database is an old copy, suspended 2026-12-24, deleted about 2027-01-07.
- Tenant isolation (RLS) probed live with two disposable accounts: zero overlap, cross-tenant reads return 404.
- Stale or unknown conversation id returns 404 (malformed id 400), no 500s (live 2026-12-03 22:02).
- Encrypted Neon dump on Drive (private). Restore proven 2026-12-03 on a throwaway Neon branch: 50 of 50 tables, 47 identical row counts, 3 differ only by rows written after the dump. Branch deleted.
- Worker idle backoff and readyz DB-ping cache are deployed (env 300/300). Backoff is unit-tested only.

## Failing or not verified (read this before trusting any "done")

- **Android app: web content now renders on a device (Firebase Robo run 4, Pixel 5 API 30, 2026-12-03 22:53, passed).** Root cause of the earlier hang: the web bundle used logical assignment (`??=`, `||=`, `&&=`), which the device's WebView 83 cannot parse ("Uncaught SyntaxError: Unexpected token '='"). Fix: `build.target` chrome80/safari13 in `apps/web/vite.config.ts` (commit 4cc4b379, live). Run 4 screenshots show the site rendered inside the app. Still NOT verified: a scripted login test, anything on Ali's own phone, push, voice. Robo exploration only. Ali's phone check (FINISH_LINE items 1 to 3) is still open.
- W14 error-code text: partial (the code table is in the served bundle; not checked in a rendered UI).
- S21 per-route rate limits: not provable live, because older login limiters trigger first. Those 429 responses carry no Retry-After header (finding).
- S14, S15 guards exist but are not wired to routes. S16, S17, P25 retry, P26 owner paths, S13 owner paths, owner POST /admin/invites, op 10 retry: owner-only or email-sending, unit-only.
- Skills execution stays OFF in production. Voice TTS: Google quota limited (429), one single call still to prove.
- 7 tables have no tenant RLS (contacts, users, tenants, email_login_codes, invite_codes, mail_deliveries, password_reset_tokens). Finding only; no change without plan, rollback and Ali's OK. ADR-0002 backfill decision is pending.

## Wave 5 and later

- Waves 5 to 8 (48 ops: W5 13, W6 13, W7 12, W8 10) were REINSTATED by Ali on 2026-12-03 ("nothing is cancelled"). Plan: Implementation/AI-Platform/docs/ops_plan.md.
- Wave 5: 13 ops built on 7 builder branches, merged into main on 2026-12-03 evening (conflicts in main.py, openapi.yaml, KnowledgeAndGovernanceScreens.tsx, translations.ts resolved keeping both sides; Alembic head 0033_memory_pin on 0032_invite_tier). Pushed and deployed (0ec72f61, then 4cc4b379). Live-probed on prod 2026-12-03 ~22:55: S04 password change, S05 list sessions, S06 revoke session, S07 logout-all, P10 pin and P13 expiry (API only), P15 clone/disable/enable: PASS (7 of 13). NOT live-tested: P27 health fields (owner UI probe pending), W17 offline indicator, W18 service-worker update (needs two deploys to observe), W22 draft autosave, S08 (no route; needs an owner-only role-change route), W21 (existed before), and that an expired memory stays out of a chat prompt (needs a model task, off in prod).
- Waves 6 to 8 (35 ops): not assigned.

## Blocked or decided

- GitHub Actions: failing since 2026-11-30, cause not confirmed (the token cannot read billing). Render deploys do not depend on it.
- External CI: GitLab (private project, idle) blocks pipelines until phone verification, and Syria is not in its country list. Decision: the local gate `scripts/pre_push_gate.sh` is the standing check before every merge. It is local, not CI.
- Gemini free tier only has lite models. Ali cannot pay.

## Remaining

Eleven finish-line items, each with a yes/no check: Implementation/AI-Platform/docs/FINISH_LINE.md. Open work in one list: Implementation/AI-Platform/docs/OPEN_ITEMS.md.

## Where things live

- Repo: github.com/aliwakkaf103-collab/My-workspace (private). Code root: 01_Projects/A30_AI_Executive/Implementation/AI-Platform. Doc index: Implementation/AI-Platform/docs/INDEX.md.
- Render free: static site, Docker API service (API + in-container worker), old Postgres. Auto-deploy from main.
- Roles used in the work so far: one lead agent (only merger to main), builder agents on branches, verify agents that live-probe. Ali's chat messages override every document.
- Guardrails: free tier only, A30_LOCKDOWN stays false, no model tasks or TTS bursts in prod, no cleanup of existing data, no merge to main without Ali's OK, never claim untested success.
