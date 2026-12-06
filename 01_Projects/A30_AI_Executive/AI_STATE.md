# A30 current state, verified facts only

External assessment checked against the code (2026-12-06): [AUDIT_BACKLOG_2026-12-06.md](AUDIT_BACKLOG_2026-12-06.md).

## UPDATE 2026-12-05 ~03:30 (+03). This block supersedes everything below where they conflict.

Deployed: main `aab4f7b0` on web and API (readyz ready). Rollback point `6100afc2`. Later commits on main (`17a215fe`, `df51dc02`) are docs, smoke scripts and tests only. Deploys are triggered through the Render API; push does not reliably deploy.
Update 2026-12-05 (evening): the Render services are suspended (billing), so `aab4f7b0` is the last Render build, not a current one. A Railway mirror runs a build of main from `2efebbd0` (redeployed 16:43 +03, worker off, API only). Later main commits are not deployed anywhere.
Local gate on the deployed tree: tsc ok, vitest 571, pytest all passing in two halves, web build ok, OpenAPI contract check clean.
Live-proven on the emulator (Chrome 83 WebView, production, smoke run 47453532787, 21 of 21 steps): login AR and EN, five screens, drawer, palette, chat message, soft keyboard, thread overflow menu, simulated update dialog, usage guide, Help and Support (contact rows present), memory create and delete, Arabic pass, rotation, background and foreground, offline.
Live-proven by API probe: `/support-contact` returns 401 anonymous and 200 for a signed-in session; `/metrics/prometheus` returns 401 anonymous.
Built and unit-tested only: Android WebView log redaction, cleartext only in debug, download cap (CI green, no device run); memory pagination and immutable cache headers (no emulator check yet); smoke write checks (opt-in, not run against production).
Held, not deployed: account self-delete (`DELETE /me`), cold-start boot patch, row-level-security rework (`wave7`).
Project overview for outside readers: `Implementation/AI-Platform/docs/PROJECT_STATUS.md`.
External helper rules: an outside AI may propose changes only on branches named `muse/<topic>`. It never merges to main and never touches `render.yaml`, Dockerfiles, migrations, workflows, secrets or requirement pins. The lead verifies a branch before merging anything from it, and its text is never run as commands.

## UPDATE 2026-12-04 ~01:55 (+03). This block supersedes the older lines below where they conflict.

Deployed: main `0188d09d`, API and web live (readyz ready). Local gate on it: tsc ok, vitest 381, pytest 791 + 798 (1 skipped), web build ok. Repo is PUBLIC since 2026-12-04 01:30 (the owner's choice); a secret scan of all history found no credentials. Personal data was removed from current code and docs (old history still has it, no rewrite). Owner/mail addresses are now env vars on the API service (A30_LOCKDOWN_ALLOWED_EMAILS, A30_MAIL_FROM, A30_DIGEST_TO).

GitHub Actions: all "A30 Android build" runs #7 to #14 failed in 3 s with "recent account payments have failed or your spending limit needs to be increased" (private-repo billing block, not a config bug). After going public, run 47220015977 on 47bcc4f8 passed: unit tests, debug APK built (artifact A30-debug-apk, 12.7 MB). The APK from this run is built, not yet installed or run on a device.

Honest checklist (live = probed on the deployed build with a qa account or real browser):
- LIVE-PROVEN: Wave 8 contacts import, onboarding GET, 404 and status pages; Wave 7 comments, timeline, preferences; Wave 6 pin (after the PG boolean fix), share-summary (really sent a Gmail), memory import, non-owner 403 on S25/S26; contacts RLS (0036: forced, user isolation, cross-tenant empty); language sync, offline indicator, draft autosave, quick capture, command palette (Ctrl+K and Ctrl+Shift+K), 390 px no horizontal scroll, print, upload progress and cancel; session hint cookie set and cleared on login and logout; logged-out first visit makes 1 call (session-state 200) with 0 console errors; Gmail sign-in code sent after the env move.
- BUILT AND NOT LIVE-TESTED: S24/S27 (unit only), S25/S26/P27 owner paths, S14/S15 owner path, P19 budget warning, P23 reindex and P24 citations (need an embedding call), W27 bulk bar (no selectable items found in the UI), subscriber table sort and pager (no subscriber table for qa28), W30 admin cards (qa28 not admin), P28 dismissal and card UI, Arabic mobile width for Wave 7 and 8 screens, weekly digest mail, B2's espresso login test (never compiled on a device), Lighthouse after the PostHog deferral, S21 per-route limits.
- FOUND AND FIXED THIS ROUND: W24 pin returned 500 on Postgres (fixed in 035b397b); web build break in global.css on e135e930 (2 min, no outage; the gate now runs the web build); bidi mail subject.
- ACCEPTED RISKS: users, tenants, email_login_codes, invite_codes, mail_deliveries, password_reset_tokens have no RLS because the runtime role is ai_app_user for every session (owner-only policies would lock out login). They hold hashes and no tenant ids. 0037 was dropped.
- Deployment origin (updated 2026-12-06): the web is served from Cloudflare Pages (`a30-ai-executive.pages.dev`) whose Function proxies `/api` to the API, so web and API are same-origin and the API's HttpOnly session cookies are first-party (probed live 2026-12-06: login sets ai_access_token/ai_refresh_token HttpOnly Secure SameSite=lax through the proxy; /devices 200). The web bundle is cookie-only since 2026-12-06 (Bearer localStorage fallback removed; gated, live probe in the next pass). The old Render origins are suspended for billing; the API runs on a Railway mirror (`Implementation/AI-Platform/docs/MIRROR_HOSTING_RUNBOOK.md`).
- NOT STARTED: S08 owner-only role-change route; ADR-0002 backfill (safe to defer); AI_READ_FIRST merge-policy wording (needs the owner's decision); pages.dev retirement (no Cloudflare credentials, the owner has the manual steps).

Last refresh: 2026-12-06 (deployment-origin lines only; the rest dated 2026-12-03 ~22:45, owner local time). Every line says how it was checked. "Live" means checked on the deployed build. "Local" means unit or build tests only. The two are never added together.
Numbers below were re-checked by the lead at 2026-12-03 ~23:10 +03 against the deployed commit 4cc4b379, the local gate and live probes.

## Counts (honest)

- Hardening list, waves 1 to 4 (51 ops): **41 live-probed, 4 partial, 6-7 owner-only or unit-only, 1 not provable live** (S21 route limits). Tally as of 2026-12-03 22:03 (waves 1 to 4); Wave 5 is counted separately below. Detail: Implementation/AI-Platform/docs/MATRIX_wave34.md.
- Tests on main 4cc4b379 (local gate `scripts/pre_push_gate.sh`, not CI): tsc clean, web vitest 313, API pytest 714 passed + 753 passed in two halves with 1 known failure (test_android_p6_structure test_01, RECORD_AUDIO manifest check, also fails on the previous main). Android: 41 JVM unit tests (last run before Wave 5; not re-run after it).
- Deployed commit: `4cc4b379` (API and web both live, pushed and deployed 2026-12-03 ~22:49). Before that the owner health card showed `cc018d99`, then `0ec72f61` (Wave 5 merge) was live for a few minutes.

## Live and working (probed on the deployed build)

- Update 2026-12-06: the serving addresses are now https://a30-ai-executive.pages.dev (web) and the Railway mirror (API, reached through the Pages proxy); the two Render addresses named in the dated entries below are suspended. readyz through the Pages proxy: 200. Original 2026-12-03 entry: API https://a30-ai-platform-api.onrender.com and web https://ai-platform-0f4e.onrender.com serve; readyz OK; Arabic RTL shell.
- Owner session through the real site UI, probed 2026-12-03 ~22:31-22:35 with the owner's account: sign-in is recorded in the audit log; /admin/health card loads (tasks 24h: 37 completed, 2 failed; messages 194; outbox pending 0; accounts 39); /admin/email-log loads (empty, so retry-failed has no row to test); invites list loads, a clearly named test invite was created and revoked at once (never used).
- Production database is Neon (project A30 AI Executive, db a30_ai_platform_migrated). The Render database is an old copy, suspended 2026-12-24, deleted about 2027-01-07.
- Tenant isolation (RLS) probed live with two disposable accounts: zero overlap, cross-tenant reads return 404.
- Stale or unknown conversation id returns 404 (malformed id 400), no 500s (live 2026-12-03 22:02).
- Encrypted Neon dump on the owner's cloud drive (private). Restore proven 2026-12-03 on a throwaway Neon branch: 50 of 50 tables, 47 identical row counts, 3 differ only by rows written after the dump. Branch deleted.
- Worker idle backoff and readyz DB-ping cache are deployed (env 300/300). Backoff is unit-tested only.

## Failing or not verified (read this before trusting any "done")

- **Android app: web content now renders on a device (Firebase Robo run 4, Pixel 5 API 30, 2026-12-03 22:53, passed).** Root cause of the earlier hang: the web bundle used logical assignment (`??=`, `||=`, `&&=`), which the device's WebView 83 cannot parse ("Uncaught SyntaxError: Unexpected token '='"). Fix: `build.target` chrome80/safari13 in `apps/web/vite.config.ts` (commit 4cc4b379, live). Run 4 screenshots show the site rendered inside the app. Still NOT verified: a scripted login test, anything on the owner's own phone, push, voice. Robo exploration only. The owner's phone check (FINISH_LINE items 1 to 3) is still open.
- W14 error-code text: partial (the code table is in the served bundle; not checked in a rendered UI).
- S21 per-route rate limits: not provable live, because older login limiters trigger first. Those 429 responses carry no Retry-After header (finding).
- S14, S15 guards exist but are not wired to routes. S16, S17, P25 retry, P26 owner paths, S13 owner paths, owner POST /admin/invites, op 10 retry: owner-only or email-sending, unit-only.
- Skills execution stays OFF in production. Voice TTS: Google quota limited (429), one single call still to prove.
- 7 tables have no tenant RLS (contacts, users, tenants, email_login_codes, invite_codes, mail_deliveries, password_reset_tokens). Finding only; no change without plan, rollback and the owner's OK. ADR-0002 backfill decision is pending.

## Wave 5 and later

- Waves 5 to 8 (48 ops: W5 13, W6 13, W7 12, W8 10) were REINSTATED by the owner on 2026-12-03 ("nothing is cancelled"). Plan: `../../03_Archive/A30_AI_Executive/docs-history/ops_plan.md` (archived 2026-12-06 after the waves completed).
- Wave 5: 13 ops built on 7 builder branches, merged into main on 2026-12-03 evening (conflicts in main.py, openapi.yaml, KnowledgeAndGovernanceScreens.tsx, translations.ts resolved keeping both sides; Alembic head 0033_memory_pin on 0032_invite_tier). Pushed and deployed (0ec72f61, then 4cc4b379). Live-probed on prod 2026-12-03 ~22:55: S04 password change, S05 list sessions, S06 revoke session, S07 logout-all, P10 pin and P13 expiry (API only), P15 clone/disable/enable: PASS (7 of 13). NOT live-tested: P27 health fields (owner UI probe pending), W17 offline indicator, W18 service-worker update (needs two deploys to observe), W22 draft autosave, S08 (no route; needs an owner-only role-change route), W21 (existed before), and that an expired memory stays out of a chat prompt (needs a model task, off in prod).
- Waves 6 to 8 (35 ops): not assigned.

## Blocked or decided

- GitHub Actions: failing since 2026-11-30, cause not confirmed (the token cannot read billing). Render deploys do not depend on it.
- External CI: GitLab (private project, idle) blocks pipelines until phone verification, and Syria is not in its country list. Decision: the local gate `scripts/pre_push_gate.sh` is the standing check before every merge. It is local, not CI.
- Gemini free tier only has lite models. The owner cannot pay.

## Remaining

Eleven finish-line items, each with a yes/no check: Implementation/AI-Platform/docs/FINISH_LINE.md. Open work in one list: Implementation/AI-Platform/docs/OPEN_ITEMS.md.

## Where things live

- Repo: github.com/aliwakkaf103-collab/My-workspace (public since 2026-12-04 by owner decision). Code root: 01_Projects/A30_AI_Executive/Implementation/AI-Platform. Doc index: Implementation/AI-Platform/docs/INDEX.md.
- Render free: static site, Docker API service (API + in-container worker), old Postgres. Auto-deploy from main.
- Roles used in the work so far: one lead agent (only merger to main), builder agents on branches, verify agents that live-probe. The owner's chat messages override every document.
- Guardrails: free tier only, A30_LOCKDOWN stays false, no model tasks or TTS bursts in prod, no cleanup of existing data, no merge to main without the owner's OK, never claim untested success.
