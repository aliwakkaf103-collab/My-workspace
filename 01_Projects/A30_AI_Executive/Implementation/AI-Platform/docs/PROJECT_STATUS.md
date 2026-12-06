# A30 AI Executive: project status

Last updated: 2026-12-05 (live build `aab4f7b0`). This file is for outside readers (people or AI tools) who need the whole picture. It holds no secrets and no personal contact details.

Update 2026-12-05 (evening): the Render services are suspended (billing), so `aab4f7b0` is the last Render build, not a current one. A Railway mirror runs a build of main from `a30d2c9d` (redeployed 2026-12-06 about 12:23 +03, worker off, API only; readyz ready, db ok). Later main commits are not deployed anywhere.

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
| Web app | https://a30-ai-executive.pages.dev (Cloudflare Pages; proxies `/api` to the API) | built from `main` |
| API | Railway mirror while Render is suspended (health: `GET https://a30-ai-executive.pages.dev/api/v1/readyz`) | manual deploy, see `MIRROR_HOSTING_RUNBOOK.md` |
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
