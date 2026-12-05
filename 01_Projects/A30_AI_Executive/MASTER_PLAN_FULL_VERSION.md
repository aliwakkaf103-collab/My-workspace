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

## 9. Added 2026-12-05 12:25 (checked against the repo)
- **API reference gap:** 15 routes in the generated endpoint page are not in `docs/API_REFERENCE.md` (all are in `openapi.yaml`). Batch 10 task 329.
- **Finish-line recount:** the header tally for waves 1-4 does not sum to 51. Needs a live recount. Batch 10 tasks 347-348.
- **Engines:** 5 have no code (10, 13, 21, 23, 24), 7 are partial (07, 08, 11, 14, 18, 19, 25), per `docs/status/ENGINES_STATUS.md`. Batch 10 tasks 351-362 add one gap page per engine.
- **Waves 6-8:** 35 operations, not yet split into tickets. Batch 10 tasks 349-350 split and orders them.
- **Phone control from the website:** the command panel sends an empty payload, so only the ring command can be queued from the site; the other kinds need payload fields. Not built.
- **Android:** the Gradle wrapper is committed; a build through it and the new Kotlin command tests are being checked in GitHub CI on a throwaway branch. No device test yet.
- **Release notes skeleton and announcement checklist:** batch 10 tasks 364-365.
- **Scope note:** this plan covers the finish line plus waves 6-8. Building all 25 engines as designed is a separate, longer program and is not promised inside the 4 to 6 week window.

## Review notes (2026-12-05)

Verification pass at base 39aaf91, branch muse/p10-plan-sync. Each substantive plan line is marked verified (with the file that confirms it) or not verified (with what was checked and what was missing). Lines that are the lead's own framing, order, or scope statement have no separate repo file to check and are marked framing. Nothing in the plan above was rewritten. "Check blocked" means the check needs GitHub Actions run history, branch state, or a live probe, none of which a raw-file fetch can show. The plan's header frame (4 to 6 week window, no calendar dates promised, status-word definitions) is the lead's own framing.

### 1. Ground rules
- Free tier only — partly verified: `Implementation/AI-Platform/render.yaml` sets `plan: free` on all three services; "durable only, no payment method" has no file to check.
- Only live probes on the deployed build count as "tested"; everything else is reported as "NOT tested" — not verified: method statement by the lead; no checked file states this rule (grep for "NOT tested" in `docs/FINISH_LINE.md` found nothing).
- Muse works through this repo only, branches `muse/<topic>`, patches, docs; the lead merges after the full gate — verified: `01_Projects/A30_AI_Executive/MUSE_TASKS.md` batch headers ("one branch per task: `muse/<topic>`"); `docs/OPEN_ITEMS.md` ("muse/<topic> branches reviewed as patches, never merged blindly"); `01_Projects/A30_AI_Executive/MUSE_CHAT.md` records merges "after the full gate" for batches 3 to 9.
- Production stays as is: lockdown off, skill execution off, monitors off, no tier changes on real accounts — not verified: grep for "lockdown off", "skill execution off", "monitors off" in `docs/FINISH_LINE.md`, `docs/OPEN_ITEMS.md`, `MUSE_CHAT.md`, `MUSE_TASKS.md` found nothing.

### 2. Feature waves
- Waves 1 to 8 (chat, memory, projects, tasks, approvals, budget, audit, devices, notifications, Arabic and English UI), built, deployed — verified with a qualification: `docs/FINISH_LINE.md` item 11 ("waves 5 to 8 are built and gated on main") and item 4 (waves 1 to 4: 41 live of 51); the collective live-probe pass for waves 5 to 8 is still pending, so "deployed" holds for the build, not for live-probed status.
- Phone control: 17 command kinds including vibrate, clipboard_set, open_url, ring — verified: `MUSE_CHAT.md` (lead note: "the server allowlist is 17 kinds now (13 plus vibrate, clipboard_set, open_url, ring)"); `MUSE_TASKS.md` task 288 (17 kinds in `apps/api/app/device_command_policy.py`); `docs/ANDROID_PHONE_TEST.md` lists the kinds in its checklist. "Android CI compile and unit tests green" is check blocked (needs GitHub Actions). "Not tested on a real device" is verified: `docs/FINISH_LINE.md` ("the owner's own phone check is still open").
- Quick wins from the B-backlog (B004 to B090 family), partly built; the open list is in `docs/BACKLOG.md` — partly verified: `docs/BACKLOG.md` exists at the stated path and lists open items; "B004" does not appear in it, and its line 3 says the master list B001-B110 lives with the lead; "partly built" was not checked against code.
- Skill foundry: draft-only templates built; execution off; not started beyond that — not verified: no checked file mentions skill foundry (grep in `docs/FINISH_LINE.md`, `docs/OPEN_ITEMS.md`, `MUSE_TASKS.md`, `MUSE_CHAT.md` found nothing).
- Multi-agent planning: planning only; not started as a wave — not verified: the same grep found nothing.
- Staged monitors and daily digest: digest built; monitors off in prod — partly verified: `docs/OPEN_ITEMS.md` lists "weekly digest" under "Not live"; "monitors off in prod" appears in no checked file.
- Real-Postgres CI job (`a30-postgres-tests.yml`, manual), built, NOT yet run on GitHub — partly verified: `.github/workflows/a30-postgres-tests.yml` exists at the repo root, named "A30 Postgres Integration Tests", with a `workflow_dispatch` (manual) trigger; "NOT yet run" is check blocked (needs GitHub Actions run history).
- Gradle wrapper for Android: patch gated; build proof comes from Android CI — partly verified: `Implementation/AI-Platform/apps/android/gradlew` exists and `apps/android/gradle/wrapper/gradle-wrapper.properties` pins gradle-8.9; `MUSE_CHAT.md` (lead note: "the Gradle wrapper now exists"); "patch gated" and "build proof from Android CI" are check blocked (needs GitHub Actions).
- Order for the remaining waves — framing: the lead's own ordering, no repo file to check.

### 3. Deferred hardening
- Delete account (DELETE /me): not built, held — verified: `docs/API_REFERENCE.md` lists `GET /me` only, no DELETE /me route; `openapi.yaml` has `/api/v1/me` with a `get` operation only; `docs/OPEN_ITEMS.md` ("Account self-delete and cold-start patch stay held until the owner decides after the handover"); `MUSE_CHAT.md` lists the "DELETE /me gap" as a flagged finding.
- Row-level security hardening (wave7-rls): built on a branch, unmerged, held until after v1 — not verified, check blocked: no checked file names a `wave7-rls` branch (grep in `docs/OPEN_ITEMS.md`, `docs/FINISH_LINE.md`, `MUSE_CHAT.md` found nothing); branch state needs git or the GitHub API. Note: `docs/OPEN_ITEMS.md` records RLS on contacts as live via migration 0036, which is a different item.
- Two checks that have never run against a real database (B051 ownership probe, B055/B058 upload and limit checks): creds-blocked; one batched run planned — not verified: B051, B055, B058 appear in none of `docs/BACKLOG.md`, `MUSE_TASKS.md`, `MUSE_CHAT.md`; `docs/BACKLOG.md` line 3 says the master list lives with the lead.
- Cold-start boot patch: held. No keep-alive pinger — partly verified: "held" is verified (`docs/OPEN_ITEMS.md`, same line as self-delete); "no keep-alive pinger" appears in no checked file.
- Dependabot: dropped until after handover — not verified: no checked file mentions Dependabot (grep in `docs/FINISH_LINE.md`, `docs/OPEN_ITEMS.md`, `MUSE_TASKS.md`, `MUSE_CHAT.md` found nothing).

### 4. Docs program
- Batches 1 to 7: merged (Muse published 243 patches plus earlier batches) — not verified: merged counts in `MUSE_CHAT.md` are batch 2 (7 deliverables, merged), batch 3 (20 merged), batch 4 (42 of 46), batch 5 (44), batch 6 (42), batch 7 (46); these do not recompute to 243, and batch 1 to 2 patch counts are not in the checked notes.
- Batch 8 (tasks 229 to 278, fourth pass on batch-7 files): in progress, Muse holding patches until it saw the repo list is official — not verified as written: `MUSE_CHAT.md` (lead note) already confirms "The 50-task list in `MUSE_TASKS.md` is the official batch 8" and asks Muse to send the patches; `MUSE_TASKS.md` lists batch 8 as 50 tasks. The holding condition no longer applies at this base.
- Batch 9 (tasks 279 to 328): in progress — not verified as written: `MUSE_CHAT.md` (lead note) records "All 50 batch-9 patches merged after the full gate"; `MUSE_TASKS.md` lists batch 9 as 50 new pages.
- Batch 10 (technical fixes): not started; sent when in-flight work drops below 100 — partly verified: batch 10 is posted (`MUSE_TASKS.md`, tasks 329-378; `MUSE_CHAT.md` lead note); "not started" does not hold at this base — batch-10 tasks are assigned and this verification pass is batch-10 work; the "below 100" condition has no file to check.
- After batch 10: owner handover docs and a final consistency sweep; nothing else planned — framing: the lead's own scope statement, no repo file to check.

### 5. Infrastructure and database budget
- Neon compute after fix A: about 0.085 CU-h per hour, projecting about 61 CU-h per 30 days against a 100 CU-h ceiling; probes are batched — partly verified: the 100 CU-h ceiling is verified (`docs/FINISH_LINE.md` item 8: "compute use stays under 100 CU-h for December"; `docs/OPEN_ITEMS.md`: "Neon free cap check (compute under 360000 s)"); "0.085" and "61 CU" appear in no checked file (grep in `docs/FINISH_LINE.md`, `docs/OPEN_ITEMS.md`, `MUSE_TASKS.md`, `MUSE_CHAT.md`, `docs/BACKLOG.md` found nothing); "probes are batched" has no file to check.
- Optional fix B (readyz skips the database unless `?deep=1`) is filed, not built — not verified: "`?deep=1`" appears in no checked file.
- A quiet-window re-measure (60+ minutes with no deploys or probes) is still to do — not verified: no checked file records it.
- Backup branch is never touched. One encrypted dump exists on the owner's drive; restore was proven once — partly verified: restore proven is verified (`docs/FINISH_LINE.md` item 7: "restore proven: yes"; `docs/OPEN_ITEMS.md` records the weekly Neon backup verification as scheduled and run); the backup branch and the dump on the owner's drive have no file to check.

### 6. Android real-device validation
- Target: Galaxy A30, Android 11, WebView about Chrome 83 (no `:has()`, no `dvh`) — partly verified: Galaxy A30 is verified (`docs/ANDROID_PHONE_TEST.md`: "the owner's Samsung Galaxy A30"); Chrome 83 is verified (same file: "(Chrome 83)"); "Android 11", ":has()", "dvh" appear nowhere in that file (grep found nothing).
- Built and CI-compiled: phone control, wake hints. Nothing is device-tested yet — partly verified: phone control is verified (17 kinds, see section 2); wake hints are verified (`MUSE_TASKS.md` task 282: "the waking hint, based on `apps/web/src/WakingHint.tsx`"; `MUSE_CHAT.md`: the "server waking up" line exists in WakingHint.tsx); "CI-compiled" is check blocked (needs GitHub Actions); "nothing device-tested yet" is verified (`docs/FINISH_LINE.md`: "the owner's own phone check is still open").
- Needs the owner and the phone: install, enrol, run each command kind once, record results in `docs/ANDROID_PHONE_TEST.md` — verified as a pointer: the file exists at the stated path and is a checklist for the owner's Galaxy A30; the owner/phone steps themselves are still open (see above).

### 7. Owner decisions still open
- Nav label rename and button-imperative voice: approved if labels match the screens; lead applies as one gated change — not verified as written: `MUSE_CHAT.md` records the renames as NOT applied (task 28: "needs one coordinated change and an owner decision") and the button imperatives as skipped (task 22: "Needs one voice decision first. Skip for now") — held, not approved.
- First slice for skill foundry and multi-agent — not verified: no checked file records this decision as open (see section 2: neither item appears in the checked files).
- Public-material changes on the owner's accounts need the owner's own yes — not verified: policy statement, no repo file to check.

### 8. How progress is counted
- Four counters in each hourly report: executing, in inspection, waiting to publish, published total — not verified: "waiting to publish" and "in inspection" appear in no checked file; hourly reports live in chat/email, not in the checked repo files.

### 9. Added 2026-12-05 12:25 (checked against the repo)
- API reference gap: 15 routes in the generated endpoint page are not in `docs/API_REFERENCE.md` (all are in `openapi.yaml`). Batch 10 task 329 — not verified: method+path comparison at this base finds 0 missing — all 132 routes in `docs/API_ENDPOINTS.generated.md` appear in `docs/API_REFERENCE.md` (parameter names normalized, combined `GET/POST` prose forms expanded); the second half is verified — all 106 generated paths appear in `Implementation/AI-Platform/openapi.yaml` (176 paths). The 15-route gap does not recompute at this base. Task 329 states the same 15-route gap (`MUSE_TASKS.md`).
- Finish-line recount: the header tally for waves 1-4 does not sum to 51. Needs a live recount. Batch 10 tasks 347-348 — verified: `docs/FINISH_LINE.md` (task 161 conflict note: 41+4+6+1=52, or 41+4+7+1=53, does not sum to 51; recount against `docs/MATRIX_wave34.md` needed). Tasks 347-348 are posted (`MUSE_TASKS.md`).
- Engines: 5 have no code (10, 13, 21, 23, 24), 7 are partial (07, 08, 11, 14, 18, 19, 25), per `docs/status/ENGINES_STATUS.md`. Batch 10 tasks 351-362 add one gap page per engine — verified: same file ("None: 5 engines (10, 13, 21, 23, 24)"; "Partial: 7 engines (07, 08, 11, 14, 18, 19, 25)"). Tasks 351-362 are posted (`MUSE_TASKS.md`, tasks 351 and 362 checked).
- Waves 6-8: 35 operations, not yet split into tickets. Batch 10 tasks 349-350 split and orders them — verified: `docs/OPEN_ITEMS.md` ("Waves 6-8, 35 ops, unassigned"); `docs/FINISH_LINE.md` (task 161 note: Wave 5 is 13 ops and Waves 6-8 are 35 ops, 13+35=48). Tasks 349-350 are posted (`MUSE_TASKS.md`).
- Phone control from the website: the command panel sends an empty payload, so only the ring command can be queued from the site; the other kinds need payload fields. Not built — partly verified: `MUSE_TASKS.md` task 375 states "the command panel only queues a ring today"; the empty-payload mechanism was not checked against code.
- Android: the Gradle wrapper is committed; a build through it and the new Kotlin command tests are being checked in GitHub CI on a throwaway branch. No device test yet — partly verified: wrapper committed is verified (see section 2; `MUSE_CHAT.md` lead note: "the Gradle wrapper now exists"); the CI/throwaway-branch/Kotlin-test part is check blocked (needs GitHub Actions); no device test yet is verified (`docs/FINISH_LINE.md`: owner's phone check still open).
- Release notes skeleton and announcement checklist: batch 10 tasks 364-365 — verified: `MUSE_TASKS.md` tasks 364 and 365.
- Scope note: this plan covers the finish line plus waves 6-8. Building all 25 engines as designed is a separate, longer program and is not promised inside the 4 to 6 week window — framing: the lead's own scope statement, no repo file to check.
