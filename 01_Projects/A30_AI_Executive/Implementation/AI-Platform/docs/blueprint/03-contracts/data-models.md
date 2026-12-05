# Contract: data models, schema changes and migrations

Shared contract for M1 to M12. Read at base `origin/main` `b59ecd23`. The table-by-table description is `docs/dev/DB_TABLES_OVERVIEW.md` (54 tables from migrations `0001` to `0039`); do not copy it here. This page fixes the rules for changing the schema in parallel.

## 1. Two schemas, one truth

The database is defined in two places. A change is not done until both agree.

1. **Postgres (production, Neon):** Alembic files in `migrations/versions/NNNN_name.py`, chain `0001` to `0039` with one head (`docs/dev/HOWTO_MIGRATIONS.md`). `migrations/sql/AI_PostgreSQL_Schema_v2_0.sql` is loaded only by `0001` and is never edited.
2. **SQLite (unit tests and local development):** `SQLITE_DDL` and the `init_db` compatibility block in `apps/api/app/db.py` (`SQLITE_DDL` at line 30, additive `ALTER TABLE` and `CREATE TABLE IF NOT EXISTS` after line 905). A table added by a migration must also be created there, for example `agent_evaluations` and `supervisor_findings` (`db.py` lines 958 and 986) mirror migration `0037`. Unit tests run on SQLite, so a missing mirror shows up as a test failure.

Rule: every new table or column ships with (a) an Alembic file with `upgrade()` and `downgrade()`, (b) the SQLite mirror in `db.py`, (c) a migration test in the style of `tests/unit/test_migration_0037_agent_registry.py`.

## 2. Migration numbering across parallel builders

The chain must have exactly one head. `scripts/migration_dryrun_check.py` checks unique ids, one head, existing `down_revision`s, one root, ordered numeric prefixes, and `upgrade()` plus `downgrade()` in every file. Two builders who both create `0040` produce two heads.

Contract:

- The lead assigns migration numbers (confirmed by the lead; current head is `0039_perf_indexes`, next free number `0040`). A section that needs a migration says so in its HANDOFF and asks for a number before writing the file. Until assigned, use a working name and expect a rename on merge.
- The lead restructures patches when merging, so a builder must keep each migration in its own commit with no other change.
- Rebase onto the named base before delivering and rerun `python scripts/migration_dryrun_check.py`.
- Never edit an existing migration. Never reorder.

## 3. Rules for a new table

1. Primary key `id` text/uuid, `created_at` and `updated_at` where the table is mutable (pattern in `DB_TABLES_OVERVIEW.md`).
2. `tenant_id` on every tenant-owned table, with RLS enabled and forced and the `tenant_isolation` policy, plus grants to `ai_app_user` ([tenancy-and-roles.md](tenancy-and-roles.md)). `scripts/rls_probe.py db` and `tests/unit/test_rls_probe_s18.py` check this.
3. Store only hashes of secrets (`token_hash`, `code_hash`) or encrypted values (`access_token_enc`), never plain secrets. Follow `refresh_tokens`, `oauth_tokens`.
4. Do not store credentials in `tool_connections`: it keeps `credential_ref` only.
5. A table holding a free-form error must not hold secrets; migration `0020` scrubbed secret text from error fields.
6. Append-only tables (`audit_events`) are not updated or deleted by the app role.
7. Add the table to `docs/dev/DB_TABLES_OVERVIEW.md` in the same patch.

## 4. Shared enums and state machines (code, not prose)

These live in `packages/domain/domain/__init__.py`. A change here is a contract change.

- `Role`, `AccessTier`: see [tenancy-and-roles.md](tenancy-and-roles.md).
- `AutonomyLevel`: `L1_SUGGEST` 1 to `L5_BOUNDED_AUTO` 5. `RiskLevel`: `low`, `medium`, `high`, `critical`.
- `AgentState`: `created`, `queued`, `starting`, `running`, `waiting`, `degraded`, `stopping`, `stopped`, `failed`, `quarantined`. Legal moves are `ALLOWED_AGENT_TRANSITIONS` (line 55), checked by `validate_agent_transition`.
- `TaskStatus`: `pending`, `queued`, `planning`, `awaiting_approval`, `running`, `retrying`, `verifying`, `completed`, `failed`, `cancelled`, `expired`, `blocked`, `pending_approval`. Legal moves are `ALLOWED_TASK_TRANSITIONS`, checked by `validate_task_transition`. `completed`, `cancelled` and `expired` are terminal; `failed` may go back to `queued`.
- `MemoryType`: `working`, `episodic`, `semantic`, `procedural`, `profile`. `MemoryStatus`: `candidate`, `active`, `superseded`, `rejected`, `deleted`. `Sensitivity`: `public`, `internal`, `confidential`, `restricted`.

Adding a value or a transition needs a test and a note in the milestone HANDOFF. Never write a status string that is not in these enums.

## 5. Request and response models

Pydantic models live in `packages/contracts/contracts/__init__.py` (`ApiEnvelope`, `ErrorEnvelope`, `CloudEvent`, and one `*Request` or `*Response` per route family, for example `TaskCreateRequest`, `MemoryItemCreateRequest`, `DeviceEnrollRequest`). New request bodies belong there so `openapi.yaml` gets a typed schema.

## 6. Ownership of tables

Tables that exist at this base belong to the code area that writes them (see `DB_TABLES_OVERVIEW.md`, "Source" lines). A milestone owns only the tables it creates. A milestone that must change a table owned by another area lists the change in "interface contracts" in its HANDOFF and gets lead sign-off before the patch. M7 already created `agent_evaluations`, `agent_messages`, `supervisor_findings` in migration `0037`.

## 7. Retention and sweeps

The worker runs `run_retention_sweep_safely` and `run_credential_sweep_safely` (`apps/worker/worker/main.py`, both called from `run_forever`). Which tables each sweep covers was not read. A new table with expiring rows says in its HANDOFF whether it needs to join a sweep, and the author reads those two functions first.

## Not verified

The exact `updated_at` convention per table, and whether every SQLite mirror is complete, were not checked (only `agent_evaluations`, `supervisor_findings` and `task_templates` were located in `db.py`). The numbering rule in section 2 was confirmed by the lead on 2026-12-05; no repo document states it.
