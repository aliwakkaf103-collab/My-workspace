# REPO_MAP — Implementation/AI-Platform

Map of the top-level folders of `01_Projects/A30_AI_Executive/Implementation/AI-Platform`
in `aliwakkaf103-collab/My-workspace`, at base `64bee44`, read 2026-12-05.
Only folders that exist at that base are listed. All paths are relative to the
platform root. Start here to find where something lives; the platform README
(`README.md` at the platform root) describes the same layout in prose, and
`docs/INDEX.md` is the index of the documentation.

## Top-level folders

| Folder | What lives in it |
| --- | --- |
| `apps/` | The runnable applications: `android`, `api`, `skill_runner`, `web`, `worker`. |
| `docs/` | Project documentation: subfolders `adr`, `app-guide`, `cards`, `dev`, `faq`, `handover`, `images`, `release`, `status`, plus the top-level guides and references (index: `docs/INDEX.md`). |
| `infra/` | Deployment and operations support: `backup`, `containers`, `monitoring`, `nginx`, `scripts`. |
| `migrations/` | Alembic migrations: `alembic.ini`, `env.py`, `sql/`, and `versions/` (39 numbered revisions, `0001_initial_schema.py`–`0039_perf_indexes.py`). |
| `packages/` | Shared layers, one nested package each: `contracts`, `domain`, `policies`, `providers`. |
| `scripts/` | Developer and operations scripts (Python and shell), plus `githooks/`; includes `pre_push_gate.sh`, the local pre-push gate. |
| `tests/` | Python test suites: `integration`, `load`, `security`, `unit`, plus `conftest.py` and `test_platform.py`. |

## `apps/`

- `apps/api/` — The FastAPI service (`/api/v1`): the `app/` package plus
  `render_entrypoint.py` (the Render entrypoint). Per the platform README:
  authentication, tenant isolation via PostgreSQL `FORCE RLS`, idempotency,
  Outbox, and the audit log.
- `apps/worker/` — The task executor: the `worker/` package. Per the platform
  README: runs jobs, publishes Outbox events, and runs the Heartbeat monitor.
- `apps/web/` — The React + TypeScript dashboard with a full Arabic RTL UI
  (per the platform README): `src/`, `public/`, `functions/`, `scripts/`,
  `tests/`, plus Vite and Playwright config (`vite.config.ts`,
  `playwright.config.ts`).
- `apps/android/` — The native Kotlin Android app (Jetpack Compose, Hilt,
  Retrofit, Room, WorkManager), targeting the Samsung Galaxy A30. This is the
  only place in the platform with a `settings.gradle.kts` — build it from
  `apps/android`, not from the platform root.
- `apps/skill_runner/` — A single-file runner, `main.py` (its container image
  is built from `infra/containers/Dockerfile.skill_runner`).

## `docs/`

- `docs/adr/` — Architecture decision records; the platform README points to
  `docs/adr/0001-baseline-decisions.md`.
- `docs/app-guide/` — In-app guide content.
- `docs/cards/` — Card content.
- `docs/dev/` — Developer guides; this file lives here. At this base it holds
  `ANDROID_BUILD_GUIDE.md`, `API_ERROR_CODES.md`, `CI_WORKFLOW_MAP.md`,
  `COPY_RULES.md`, `DB_TABLES_OVERVIEW.md`, `DEPLOY_CHECKLIST.md`,
  `HOWTO_ADD_A_COPY_KEY.md`, `HOWTO_MIGRATIONS.md`, `PROBE_SCRIPTS_GUIDE.md`,
  and `SETTINGS_REFERENCE.md`.
- `docs/faq/` — FAQ content.
- `docs/handover/` — Handover pages.
- `docs/images/` — Documentation images.
- `docs/release/` — Release pages.
- `docs/status/` — Status pages.
- Top-level files include `INDEX.md` (the docs index), `PROJECT_STATUS.md`,
  `QUICKSTART_AR.md`, `API_REFERENCE.md`, `FINISH_LINE.md`, and
  `OPEN_ITEMS.md`.

## `infra/`

- `infra/backup/` — Backup support. Exists at this base; contents not verified
  (see Review notes).
- `infra/containers/` — Container images and local/prod compose:
  `Dockerfile.api`, `Dockerfile.skill_runner`, `Dockerfile.web`,
  `Dockerfile.worker`, `docker-compose.yml`, `docker-compose.prod.yml`,
  `nginx.web.conf`, and `validate-production-env.sh`.
- `infra/monitoring/` — Prometheus and Grafana config: `prometheus.yml`,
  `alert_rules.yml`, and `grafana/dashboards`.
- `infra/nginx/` — Production reverse-proxy config: `nginx.prod.conf`.
- `infra/scripts/` — Infrastructure scripts: `verify_gvisor.sh`.

## `migrations/`

- `migrations/versions/` — The Alembic revisions: 39 files, `0001_initial_schema.py`
  through `0039_perf_indexes.py`, covering schema, RLS, memory/knowledge,
  budgets, skills, auth, invites, contacts, chat, devices, notifications,
  tasks, and indexes.
- `migrations/sql/` — SQL artefacts. Exists at this base; contents not read
  (see Review notes).
- `migrations/alembic.ini` and `migrations/env.py` — The Alembic configuration
  and environment (run with `alembic -c migrations/alembic.ini upgrade head`,
  per the platform README).

## `packages/`

Each package holds one nested package directory of the same name; together they
are the shared layers described in the platform README (domain, contracts,
policies, providers).

- `packages/domain/` — The domain layer (`domain/`).
- `packages/contracts/` — The contracts layer (`contracts/`).
- `packages/policies/` — The policy layer (`policies/`).
- `packages/providers/` — The provider layer (`providers/`).

## `scripts/`

35 script files plus `githooks/`. By purpose, from the file names: live probes
(`coldstart_probe.py`, `live_probe_unauth.py`, `rls_probe.py`,
`postdeploy_smoke.py`, `smoke_with_auth.py`, `phone_control_smoke.py`),
backups (`neon_backup.py`, `backup_export.py`, `neon_cu_daily_log.py`),
checks (`check_api_reference.py`, `check_env_drift.py`,
`openapi_contract_check.py`, `traceability_check.py`, `secret_scan.py`,
`dependency_audit.py`, `pinning_review.py`), docs generation
(`gen_api_reference.py`, `gen_changelog.py`), seeding
(`seed_persona_memories.py`, `seed_qa_notifications.py`), and the local gate
(`pre_push_gate.sh`, `run_tests_isolated.sh`, `run_unit_sharded.sh`).

## `tests/`

- `tests/integration/` — Integration tests, including
  `test_postgres_rls.py` (the live PostgreSQL RLS test, per the platform
  README).
- `tests/load/` — Load tests.
- `tests/security/` — Security tests.
- `tests/unit/` — Unit tests.
- `tests/conftest.py` and `tests/test_platform.py` — Shared fixtures and the
  platform test entrypoint.

## Review notes (2026-12-05)

- Sources checked (all at base `64bee44`, read live 2026-12-05): the platform
  root tree page (rendered only the README, not the folder table — see below),
  and one tree page per folder: `apps/`, `apps/api/`, `apps/web/`,
  `apps/worker/`, `apps/android/`, `apps/skill_runner/`, `packages/`,
  `packages/domain/`, `packages/contracts/`, `packages/policies/`,
  `packages/providers/`, `docs/`, `docs/dev/`, `migrations/`,
  `migrations/versions/`, `infra/`, `infra/containers/`,
  `infra/monitoring/`, `infra/nginx/`, `infra/scripts/`, `scripts/`,
  `tests/`. Counts verified from those listings: `migrations/versions/` 39
  files, `scripts/` 35 files plus `githooks/`, `docs/dev/` 10 files.
- Top-level completeness: because the platform-root tree page rendered only
  the README and not its folder table, the top-level list was built by
  confirming each candidate folder with its own tree page, starting from the
  folders named in the platform README's structure section (`apps`,
  `packages`, `migrations`, `infra`) plus the folders it references
  elsewhere (`docs`, `scripts`, `tests`). Two further candidates were
  checked and do not exist at this base: `certs/` and `.github/` both
  returned 404. No other top-level folder was found; if a folder exists that
  neither the README nor these checks name, it is not listed here.
- Not verified: `infra/backup/` exists (shown in the `infra/` listing) but its
  own tree page returned no readable text, so its contents are not described.
  `migrations/sql/` was not opened, so only its name is listed.
- Not repeated as verified fact: the platform README's own Review notes
  (2026-12-05) flag the labels "policy gate L1–L5" and "CloudEvents Outbox"
  as not found in the code checked there, so this map describes the worker
  and the Outbox only in the terms the README's review notes confirmed.
- `docs/dev/REPO_MAP.md` did not exist at this base (the `docs/dev/` listing
  shows 10 other files); this page is new.
