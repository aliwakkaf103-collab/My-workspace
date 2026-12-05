# A30 master plan, full-version phase

Written 2026-12-05 by the lead. Frame: a 4 to 6 week window from the start of the full-version phase. No calendar dates are promised below; items are sorted by state and order, not by day. Status words mean: **built** (merged, gated, deployed), **built, not live-tested**, **in progress**, **not built**, **held** (owner decision or risk).

## 1. Ground rules
- Free tier only, durable only, no payment method.
- Only live probes on the deployed build count as "tested". Everything else is reported as "NOT tested".
- Muse works through this repo only: branches `muse/<topic>`, patches, docs. The lead merges after the full gate.
- Production stays as is: lockdown off, skill execution off, monitors off, no tier changes on real accounts.

## 2. Feature waves
| Item | State |
|---|---|
| Waves 1 to 8 (chat, memory, projects, tasks, approvals, budget, audit, devices, notifications, Arabic and English UI) | built, deployed |
| Phone control: 17 command kinds including vibrate, clipboard_set, open_url, ring | built, Android CI compile and unit tests green, not tested on a real device |
| Quick wins from the B-backlog (B004 to B090 family) | partly built; the open list is in `Implementation/AI-Platform/docs/BACKLOG.md` |
| Skill foundry | draft-only templates built; execution off; not started beyond that |
| Multi-agent planning | planning only; not started as a wave |
| Staged monitors and daily digest | digest built; monitors off in prod |
| Real-Postgres CI job (`a30-postgres-tests.yml`, manual) | built; NOT yet run on GitHub |
| Gradle wrapper for Android | patch gated; build proof comes from Android CI |

Order for the remaining waves: (1) finish quick wins and test pins, (2) run the Postgres CI job, (3) skill foundry and multi-agent only after the owner picks the first slice, (4) monitors only after a cost review.

## 3. Deferred hardening
- **Delete account (DELETE /me): not built, held.** Needs a real purge test on a throwaway account first. The docs say "not built" and must keep saying it until it ships.
- **Row-level security hardening (wave7-rls): built on a branch, unmerged, held until after v1.** Never migrate the production database branch without a rehearsal.
- **Two checks that have never run against a real database** (B051 ownership probe on new endpoints, B055/B058 upload and limit checks): creds-blocked; one batched run on the single test account is planned. Brute-force probing stays off.
- **Cold-start boot patch: held.** No keep-alive pinger.
- **Dependabot: dropped until after handover.**

## 4. Docs program
- Batches 1 to 7: merged (Muse published 243 patches plus earlier batches).
- Batch 8 (tasks 229 to 278, fourth pass on batch-7 files): in progress, Muse holding patches until it saw the repo list is official.
- Batch 9 (tasks 279 to 328, new content: FAQ, handover, screen cards, status pages for "not built" items): in progress.
- Batch 10 (technical fixes: stale README facts, traceability real paths, P9 vs P9.1 pointer, DELETE /me honesty, Gradle wrapper note): not started; sent when in-flight work drops below 100.
- After batch 10: remaining work is owner handover docs and a final consistency sweep. Nothing else is planned yet; no padding passes.

## 5. Infrastructure and database budget
- Neon compute after fix A: about 0.085 CU-h per hour, projecting about 61 CU-h per 30 days against a 100 CU-h ceiling. Every deploy and live probe wakes the API and database, so probes are batched.
- Optional fix B (readyz skips the database unless `?deep=1`) is filed, not built.
- A quiet-window re-measure (60+ minutes with no deploys or probes) is still to do.
- Backup branch is never touched. One encrypted dump exists on the owner's drive; restore was proven once.

## 6. Android real-device validation
- Target: Galaxy A30, Android 11, WebView about Chrome 83 (no `:has()`, no `dvh`).
- Built and CI-compiled: phone control, wake hints. Nothing is device-tested yet.
- Needs the owner and the phone: install, enrol, run each command kind once, record results in `docs/ANDROID_PHONE_TEST.md`.

## 7. Owner decisions still open
- Nav label rename and button-imperative voice: approved if labels match the screens; lead applies as one gated change.
- First slice for skill foundry and multi-agent.
- Public-material changes on the owner's accounts need the owner's own yes.

## 8. How progress is counted
Four counters in each hourly report: executing, in inspection, waiting to publish, published total. Built and live-probed are reported separately.
