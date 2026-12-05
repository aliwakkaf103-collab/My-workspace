# A30 AI Executive: project status

Last updated: 2026-12-05 (live build `aab4f7b0`). This file is for outside readers (people or AI tools) who need the whole picture. It holds no secrets and no personal contact details.

Update 2026-12-05 (evening): the Render services are suspended (billing), so `aab4f7b0` is the last Render build, not a current one. A Railway mirror runs a build of main from `2efebbd0` (redeployed 16:43 +03, worker off, API only). Later main commits are not deployed anywhere.

## What it is

A personal AI assistant platform with an Arabic-first (RTL) web app, an Android shell that wraps the web app, and a FastAPI backend. One owner uses it as a "digital executive": chat with an assistant, long-term memory, documents and search, tasks and planning, notifications. Free-tier hosting only. Skill execution, monitors and any unattended model work are switched off in production.

## Architecture (short)

- `apps/api`: FastAPI under `/api/v1`. Multi-tenant. PostgreSQL with FORCE row-level security. Idempotency keys, CloudEvents outbox, audit log.
- `apps/worker`: task runner, policy gate (levels L1 to L5), outbox publisher, heartbeat.
- `apps/web`: React + TypeScript (Vite). Arabic and English, RTL. Installable PWA with a service worker.
- `apps/android`: Kotlin WebView shell with a restricted URL policy.
- `packages/*`: domain, contracts, policies, providers.
- `migrations/`: Alembic, one head.
- Longer reading: `docs/ARCHITECTURE_ONE_PAGER.md`, `docs/OPERATIONS_RUNBOOK.md`, `docs/SECURITY_SOC_ARCHITECTURE.md`, `docs/INDEX.md`.

## What is live

| Part | Where | Version |
| --- | --- | --- |
| Web app (static) | https://ai-platform-0f4e.onrender.com | `aab4f7b0` |
| API | https://a30-ai-platform-api.onrender.com (health: `/api/v1/readyz`) | `aab4f7b0` |
| Database | managed PostgreSQL (Neon, free tier) | migrations at head |

Rollback point for the current deploy: `6100afc2`. Render does not reliably auto-deploy on push, so deploys are triggered through the Render API and checked until the new deploy is "live".

## Verified live (emulator, Chrome 83 WebView, against production)

The smoke run (`tools/android-smoke`, workflow `a30-android-smoke`) passes 21 of 21 steps on build `6100afc2`: launch, Arabic and English login, five main screens, drawer height, command palette, one chat message, composer layout, soft keyboard, thread overflow menu, simulated update dialog, usage guide and Help & Support screens, memory create and delete, Arabic pass of all screens, rotation, background and foreground, offline banner and recovery, no page errors.

## What is done (recent)

- Chat header: title is the back control, overflow menu holds search, rename, share.
- Drawer: Chat history expands to New chat, Last open chat, Show more (inline list).
- Update flow: new builds are detected on every resume and a centered "New update" dialog reloads the app.
- "Soon" markers on features that are not ready, placed inline.
- Usage guide and Help & Support screens. Support contact comes from server environment variables, served only to signed-in users, never stored in the repository.
- Privacy and terms pages describe storage (Neon, Render) and analytics accurately.
- Security hardening: pinned Python dependencies, `/metrics/prometheus` closed to anonymous callers on Render, Android WebView log redaction, cleartext traffic only in debug builds, download size cap, no-new-privileges for self-host containers, append-only audit test, pen-test checklist.
- Performance: Documents screen split into its own chunk, `/me` cached for 30 seconds, memory list paginated, immutable cache headers for hashed assets.

## Backlog and counters

A standing backlog of 100+ concrete tasks (UI, performance, security, tests, docs) is worked in three stages: execution, inspection in batches of 25, and publish in batches of 50 with a rollback point. Counters are kept by the lead and reported hourly; the live numbers are not repeated here to avoid going stale. Process: `docs/BACKLOG_PROCESS.md`.

## Known gaps

- The free API host sleeps when idle. The first request after a long idle can take 10 to 45 seconds. The app shows a waking hint.
- Account self-delete (`DELETE /me`) and a cold-start boot patch are written but held, not deployed.
- The Android changes (log redaction, cleartext policy, download cap) compile and pass JVM unit tests in CI but have not been run on a physical device.
- The update dialog was verified with a simulated new build, not a real deploy swap. The native resume hook is not in the shipped APK.
- Memory "Load more" and the immutable-cache headers are gated but not yet checked on the emulator.
- Model-backed features are exercised in production with at most one smoke message per run.
- Voice playback ("Listen") is marked Soon.
- Row-level-security rework (`wave7`) is deliberately not merged before v1.

## How to run the tests

```bash
bash scripts/pre_push_gate.sh        # tsc + vitest + pytest (two halves)
cd apps/web && npx vitest run        # web unit tests
python3 scripts/openapi_contract_check.py   # API versus openapi.yaml
```

Last gate on `aab4f7b0`: tsc clean, vitest 571 of 571, pytest all passing (about 1,820 tests), web build OK, OpenAPI contract check clean.

## Where to read more

`README.md`, `docs/INDEX.md`, `docs/OWNER_GUIDE_AR.md` (owner guide, Arabic), `docs/OPEN_ITEMS.md`, `docs/RUNBOOK_QUICKSTART.md`, `docs/ROLLBACK_REHEARSAL.md`.

## Review notes (2026-12-05)

Currency check against `01_Projects/A30_AI_Executive/AI_STATE.md` (update block 2026-12-05 ~03:30 +03, live at base `68c3855`) and live probes 2026-12-05 ~10:41 +03 (web `https://ai-platform-0f4e.onrender.com` HTTP 200; API `/api/v1/readyz` ready, db ok, no degraded components).

- No stale lines found. Verified current: live build `aab4f7b0` on web and API; rollback point `6100afc2`; smoke run 21 of 21 steps (AI_STATE.md run 47453532787); last gate on `aab4f7b0` (tsc clean, vitest 571 of 571, pytest passing in two halves, web build OK, OpenAPI contract check clean); held items (`DELETE /me`, cold-start boot patch, `wave7` RLS rework); Android changes CI-green with no device run; memory pagination and immutable-cache headers not yet emulator-checked.
- No typos found. No Arabic wording in this file, so the `arCopy.test.ts` guards (tanwin-then-alef `ًا`, `sfStep2` without "(manifest)") do not apply.
- Unverified figure, left as written: "about 1,820 tests" for pytest. AI_STATE.md's 2026-12-05 ~03:30 block confirms pytest passes in two halves but gives no count; its 2026-12-04 block counted 791 + 798. Lead to confirm the count at the next gate.
- Smoke-run build attribution: AI_STATE.md confirms 21 of 21 steps (run 47453532787) but does not name the build; "on build `6100afc2`" is not contradicted, left as written.
- Watch item: the "live build `aab4f7b0`" line is current at base `68c3855` (commits after `aab4f7b0` up to the base are docs-only per AI_STATE.md), but main has since advanced to `7adcab44` (batch-3 merge). If that merge triggers a redeploy, the live-build line needs re-checking. This file is byte-identical at `68c3855` and at `7adcab44`.
- Second pass, numbers and dates only (2026-12-05 ~11:27 +03, base main `3211453d`, "MUSE_TASKS: batch 7 (179-228)", 2026-12-05 11:16:22 +03). Sources: `AI_STATE.md` (live main), `BACKLOG_PROCESS.md` (live main), `MUSE_TASKS.md` (live main), live probes below. No percentages in this file.
- Recomputed sums: backlog lanes (`BACKLOG_PROCESS.md`) B001–B030 = 30, B031–B050 = 20, B051–B070 = 20, B071–B090 = 20, B091–B110 = 20, total 110 — "100+ concrete tasks" holds. "At 25 the lead freezes, reviews, fixes and publishes" confirms inspection batches of 25.
- Conflict, left as written: "about 1,820 tests" (pytest) vs `AI_STATE.md` 2026-12-04 block 791 + 798 = 1,589 (1 skipped); gap 231. The current 2026-12-05 ~03:30 gate block gives no pytest count. Lead to confirm at the next gate. (Prior note flagged it unverified; this pass recomputes the sum.)
- Confirmed: vitest "571 of 571" (`AI_STATE.md` current gate block, 2026-12-05 ~03:30: "vitest 571"; the 2026-12-04 block's 381 is superseded). Rollback point `6100afc2` confirmed by the same block. Smoke "21 of 21 steps", run 47453532787, confirmed as stated by `AI_STATE.md`, but the prose enumeration does not recompute to 21 (26 named items if "five main screens" counts as five steps, 22 if it counts as one step) — carried from `AI_STATE.md`'s stated total, not independently recomputed.
- Unverified from checked sources, left as written: "publish in batches of 50" and "reported hourly" do not appear in `BACKLOG_PROCESS.md` (checked live 2026-12-05). `MUSE_TASKS.md` does show review batches of 50 tasks (batches 4, 6, 7), but that is review batching, not backlog publishing.
- Watch item, updated: "live build `aab4f7b0`" is still named as deployed in `AI_STATE.md` (2026-12-05 ~03:30 block), and live probes this pass (~11:27 +03) show API `/api/v1/readyz` ready, db ok, no degraded components, web HTTP 200 — but neither endpoint returns a build/commit hash (readyz has no version field; the web homepage HTML contains no `aab4f7b0`), so the hash itself cannot be re-verified from the live endpoints. Also `AI_STATE.md`'s supporting clause ("Later commits on main (`17a215fe`, `df51dc02`) are docs, smoke scripts and tests only") is now stale: main `3211453d` includes code commits after `aab4f7b0` (e.g. `0ba8e40e` perf/ux, `15390858`, `860c424c`, `5d0e6d71`, `c77c871a`, `d9abaf10`). Whether a redeploy happened is unknown (deploys are manual via the Render API). Prior note's "main has since advanced to `7adcab44`" is now `3211453d`.
- Not checked against code in this pass, left as written: "`/me` cached for 30 seconds", "10 to 45 seconds" cold start. "L1 to L5" is five levels by the range itself. "At most one smoke message per run" is consistent with `AI_STATE.md`'s smoke run listing one chat message.
- "Last updated: 2026-12-05" is today. No other dates in this file carry a count or percentage needing a source.
