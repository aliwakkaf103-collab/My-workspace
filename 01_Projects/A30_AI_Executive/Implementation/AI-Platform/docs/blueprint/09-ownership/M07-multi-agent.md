# Ownership: M07 Multi-agent

Base `origin/main` `94e6466`. Built only from the "Files it owns", "Files it must not touch" and "Data it owns" headings of the section file [../04-sections/M07-multi-agent/HANDOFF.md](../04-sections/M07-multi-agent/HANDOFF.md) (the HANDOFF stays the source; if this page and the HANDOFF disagree, the HANDOFF wins), plus the milestone text in [docs/POST_V1_PLAN.md](../../POST_V1_PLAN.md) and the combined coverage in [../09-ownership-m07-m12.md](../09-ownership-m07-m12.md). Nothing was run. Line numbers are not used because they drift.

## Milestone in one paragraph

M07 — Multi-agent: persistent registry, supervised handoffs, evaluations (`docs/POST_V1_PLAN.md`, section "M7 — Multi-agent: persistent registry, supervised handoffs, evaluations", effort 8–13 days). Agents become registry rows with versions, permissions, evaluations and approval-gated activation, instead of only the static worker catalog; structured agent messages with task and correlation IDs; a supervisor that catches timeouts, low confidence and repeated failures. No new library; PostgreSQL plus the existing worker. Temporal was considered and rejected for the free tier (`docs/POST_V1_PLAN.md`, M7 Libraries).

Already built in "M7 slice 1" (verified in the HANDOFF, do not rebuild): registry rows with versions and approval, the agent routes in `apps/api/app/main.py`, clone/disable/enable in `apps/api/app/agent_definition_ops.py`, role presets in `apps/api/app/services/agent_presets.py` (`PRESET_VERSION = 1`), evaluations, structured messages and the supervisor scan in `apps/api/app/agent_registry.py` and migration `0037_agent_registry_m7.py`, the worker scan loop in `apps/worker/worker/main.py` (`run_supervisor_scan_safely`), and the static catalog the worker actually uses in `apps/worker/worker/agents.py` (`AGENT_CATALOG`, `resolve_agent_for_task`, `execute_agent_handoff`).

Still to build (this milestone's job, per the HANDOFF): a worker resolver that reads an approved `agent_definitions` row (`apps/worker/worker/agent_resolver.py`, proposed); supervised handoff in the worker writing `agent_messages` rows (`apps/worker/worker/handoff.py`, proposed); supervisor escalation that only notifies and flags, never changes a task; conflict handling with a read-only Security Auditor role enforced in code; evaluation suites that actually run (`apps/worker/worker/eval_suites.py`, proposed).

## 1. Data it owns

| Table | Status |
|---|---|
| `agent_definitions` | Owned (existing). Columns include `key, name, version, status draft\|approved\|deprecated\|archived, profile, capabilities, policies, max_autonomy_level 1..5, approved_by, approved_at, review_note`; unique on tenant, project, key, version (`migrations/sql/AI_PostgreSQL_Schema_v2_0.sql`, lines 60–96, cited by the HANDOFF). |
| `agent_instances` | Owned (existing). `state` among created, queued, starting, running, waiting, degraded, stopping, stopped, failed, quarantined (same schema file, cited by the HANDOFF). |
| `agent_evaluations` | Owned (existing). Grants `SELECT, INSERT` (`0037_agent_registry_m7.py`, cited by the HANDOFF). |
| `agent_messages` | Owned (existing). Grants `SELECT, INSERT` (`0037_agent_registry_m7.py`, cited by the HANDOFF). Proposed additive columns `from_agent_key TEXT NULL` and `to_agent_key TEXT NULL` (catalog agents have no instance row). |
| `supervisor_findings` | Owned (existing). Grants `SELECT, INSERT, UPDATE` (`0037_agent_registry_m7.py`, cited by the HANDOFF). Proposed additive column `escalated_at TIMESTAMPTZ NULL`. At most one open finding per (task, kind) (unique index `uq_supervisor_open`, cited by the HANDOFF). |

All five tables are tenant RLS with `FORCE` (HANDOFF, "Data it owns"). Proposed additive migration: one migration only, numbered by the lead; no other table changes.

Reads but does not own: `tasks`, `notifications`, `users` (HANDOFF, "Data it owns").

## 2. Files it owns

Existing (edit within this milestone; every path verified present at base `94e6466` via the repo tree):

- `apps/api/app/agent_registry.py` — evaluations, structured messages, supervisor scan (`check_evaluation_gate`, supervisor scan routes).
- `apps/api/app/agent_definition_ops.py` — clone, disable, enable.
- `apps/api/app/services/agent_presets.py` — role presets planner, researcher, writer, reviewer (`PRESET_VERSION = 1`).
- `apps/worker/worker/agents.py` — static catalog the worker uses (`AGENT_CATALOG`, `resolve_agent_for_task`, `execute_agent_handoff` with loop detection and the `can_handoff_to` check).
- `apps/worker/worker/catalog_validation.py`

New (proposed by the HANDOFF; verified absent at base `94e6466`, so creating them is this milestone's work, not an overwrite):

- `apps/worker/worker/agent_resolver.py` — resolver: a task may name a `definition_id`; if the row is `approved` it supplies `allowed_tools` (from `capabilities`), `max_steps`, `max_cost_usd`, `timeout_seconds`, `can_handoff_to` (from `policies`), clamped by the platform ceilings. Fallback is the catalog.
- `apps/worker/worker/handoff.py` — supervised handoff in the worker.
- `apps/worker/worker/eval_suites.py` — evaluation suites that actually run, one small fixed suite per preset role.
- One migration (number from the lead; see section 4).
- `docs/MULTI_AGENT_M7.md`
- Tests `tests/unit/test_agent_resolver_m7.py`, `tests/unit/test_handoff_registry_m7.py`, `tests/unit/test_supervisor_escalation_m7.py`, `tests/unit/test_eval_suites_m7.py` — written failing before code (HANDOFF, "Tests first"). Existing tests that must pass untouched: `tests/unit/test_agent_registry_m7.py`, `tests/unit/test_supervisor_worker_m7.py`, `tests/unit/test_migration_0037_agent_registry.py` (all three verified present at base `94e6466`).

## 3. Narrow edits only (shared files, lead reviews)

- `apps/worker/worker/main.py` — the step loop and the synthesis call only: replace `resolve_agent_for_task(task["task_type"])` with the resolver behind `A30_REGISTRY_AGENTS_ENABLED` (default off; when off the worker uses only `AGENT_CATALOG`). The worker loop already runs the supervisor scan when `A30_SUPERVISOR_SCAN_ENABLED` is on, every `A30_SUPERVISOR_SCAN_INTERVAL_SECONDS` (default 300) (`run_supervisor_scan_safely`).
- `apps/api/app/main.py` — route registration only, one line per new module. The existing agent routes already live here (`GET/POST /api/v1/agents/definitions`, `POST .../definitions/{id}/approve`, `POST /api/v1/agents/instances`, `POST .../instances/{id}/stop`, `GET /api/v1/agents/instances`, `GET /api/v1/agents/catalog`, `GET /api/v1/agents/presets`, `POST /api/v1/agents/presets/{role}/clone`, plus the evaluations, messages and supervisor routes in `apps/api/app/agent_registry.py`).

## 4. Files it must not touch

Every path below was verified present at base `94e6466` via the repo tree, except the directories and the migration range, which were verified as present in the tree listing:

- `packages/policies/policies/__init__.py` and `packages/providers/providers/tool_gateway.py` — permissions and tool gate. The Auditor role's permission set is requested from the lead, not edited here. (Raising `max_autonomy_level` ceilings or changing `authorize_action` in `packages/policies/policies/__init__.py` is out of scope.)
- `packages/providers/providers/router.py`
- `apps/api/app/deps.py`, `apps/api/app/envelope.py` — permission check `require_perm("<resource>:<action>")` and the response envelope live here; M07 does not redefine them.
- Migrations `0001` to `0042` — the current head at this base is `0042_device_command_signature.py` (`migrations/versions/`). The HANDOFF was written when the head was `0039`; the range here follows the base, not the HANDOFF. M07's one proposed migration gets a fresh number from the lead; never two migrations with the same number.
- `apps/worker/worker/soc_agent.py` — the Cyber Defense and SOC agents, except the read-only Auditor permission named above (requested, not edited).
- `apps/worker/worker/queue.py`, `apps/worker/worker/stale_recovery.py`
- `apps/skill_runner/` (whole directory), `apps/web/` (whole directory), `apps/android/` (whole directory)
- `openapi.yaml` — see section 5; M07 adds routes but does not edit this file.
- CI workflows (`.github/workflows/`) and `docs/blueprint/` outside this folder.

Out of scope in full (HANDOFF, "Out of scope"): self-created agents that activate themselves (activation stays approval-gated and human); any agent tool with an outside side effect beyond the existing `external_notify`, which already requires explicit approval (`packages/providers/providers/tool_gateway.py`); new model providers or paid models; durable workflow engines such as Temporal; UI screens (separate section) and Android.

## 5. Shared files: nobody owns them, the lead reviews

These four files are shared across milestones. M07's rule for each is: if a change is ever needed, it goes as a separate small patch of its own, never bundled inside an M07 code patch, and the lead reviews it. (Paths verified present at base `94e6466` via the repo tree and raw HEAD checks.)

- `apps/api/app/main.py` — shared. M07's only allowed change is the one-line route registration per new module (section 3). Deliver it as its own small patch, after the module it registers exists, so the lead can apply or drop it independently. Do not move routes, rename handlers, or touch the mail delivery recorder `_record_mail_delivery` (its table belongs to M03).
- `apps/web/src/i18n/translations.ts` — shared. M07 must not touch it: UI screens are out of scope for this milestone and `apps/web/` is forbidden (section 4). M07 adds no user-facing strings. If a future M07-adjacent screen ever needs a string, that string goes in a separate small patch owned by the web work, with the key named in the M07 cover note — never inside an M07 code patch.
- `openapi.yaml` — shared, lead-owned. M07 must not touch it, even though it adds routes (the proposed `GET /api/v1/agents/definitions/{id}/resolved` and `GET /api/v1/tasks/{task_id}/handoffs`, plus the existing evaluations, messages and supervisor routes). If a new route needs an entry, the builder requests it from the lead and the lead (or the owner the lead names) lands it as a separate small patch; the M07 cover note lists the routes that need entries. This is the known gap recorded in [09-ownership-m07-m12.md](../09-ownership-m07-m12.md), gap 1: M07 and M08 both add routes and neither may update `openapi.yaml`. Needs a lead decision on who owns the updates.
- `apps/web/src/styles/global.css` — shared. M07 must not touch it: no UI work, no styles, `apps/web/` forbidden (section 4). Any style a future M07-adjacent screen needs goes in a separate small patch owned by the web work, never inside an M07 code patch.

## 6. Env names (names only, no values)

Existing: `A30_SUPERVISOR_SCAN_ENABLED`, `A30_SUPERVISOR_SCAN_INTERVAL_SECONDS`, `MODEL_PROVIDER`, `APP_ENV`, `REDIS_URL`, `WORKER_IDLE_MIN_SECONDS`, `WORKER_IDLE_MAX_SECONDS` (`apps/worker/worker/main.py`, cited by the HANDOFF). Proposed: `A30_REGISTRY_AGENTS_ENABLED` (default off; when off the worker uses only `AGENT_CATALOG`), `A30_SUPERVISOR_LOW_CONFIDENCE` (default 0.5, currently a constant `LOW_CONFIDENCE` in `agent_registry.py`). Register proposed names in [03-contracts/env-names.md](../03-contracts/env-names.md). No secret values in any patch.

## 7. Overlaps that need a decision before two builders start

1. `apps/worker/worker/agents.py`: M07 owns it; M05's HANDOFF allows a one-line `allowed_tools` edit there (the `research` entry). Rule from [09-ownership/README.md](../09-ownership/README.md): M05 sends that one-line change as its own commit so the lead can apply it before M07 starts. M07 rebases on it; M07 does not resolve a conflict in M05's line by editing it away — report it instead.
2. `apps/worker/worker/main.py`: M07 and M08 each have a narrow edit (M07: step loop and synthesis call; M08: `run_monitors_safely` and the loop block). Merge one before the other builder rebases. Recorded in [09-ownership-m07-m12.md](../09-ownership-m07-m12.md), gap 3.
3. `openapi.yaml`: M07 and M08 both add routes and neither may update it (section 5). Needs a lead decision on who owns the updates. Recorded in [09-ownership-m07-m12.md](../09-ownership-m07-m12.md), gap 1.
4. `packages/policies/policies/__init__.py`: the Auditor role needs a read-only permission set, and M07, M08 and M10 are all barred from editing it. The permission is requested from the lead, not edited here. Role design is a lead decision (a user must not hold both `soc:respond` and `soc:audit`). Recorded in [09-ownership-m07-m12.md](../09-ownership-m07-m12.md), M10 entry.
5. `apps/api/app/main.py`: M04 (voice routes) and M06 (three handlers) also touch it, each as narrow edits. Same rule as section 5: one small patch per registration, lead reviews, rebase in landing order.

## 8. Rule when a file is not on this page

If the builder needs a file that no section lists, they stop and ask the lead through the parent. They do not edit it and note it afterwards.

## Review notes (2026-12-07)

- The same ownership is already covered in substance in [docs/blueprint/09-ownership-m07-m12.md](../09-ownership-m07-m12.md) (combined ownership coverage for M07–M12, already on main at `docs/blueprint/` root). This per-milestone page restates the M07 entry from that combined page against the HANDOFF, so a builder working M07 has one page to read; the HANDOFF stays the source and the combined page stays the cross-milestone view. Where the three disagree, the HANDOFF wins and the disagreement goes in the cover note.
- Differences found while building this page from the HANDOFF (all checked against the repo tree at base `94e6466`):
  - The HANDOFF's "must not touch" migration range is `0001` to `0039` because it was written when `0039` was the head. At this base the head is `0042_device_command_signature.py`; this page lists `0001` to `0042`.
  - The shared web files live one folder deeper than the short names suggest: `translations.ts` is `apps/web/src/i18n/translations.ts` and `global.css` is `apps/web/src/styles/global.css`. Both verified present at base. This page lists the full paths.
  - The combined page's M07 entry says "migrations 0001 to 0042 (the current head; the HANDOFFs were written at 0039)" — consistent with this page.
- The HANDOFF was written against commit `b59ecd2394263b92c10b8473dd44b444c7ed998d`; this page was built against base `94e6466`. If `origin/main` moves, rebase and resend against the new SHA.
- The Auditor path cites `AGENTS_AND_SKILLS.md` lines 69, 82–85, 148; the HANDOFF itself marks those lines [UNVERIFIED] beyond the cited lines and says to read the file in full before coding the Auditor path. This page repeats that caution and does not verify it.

## Not verified

- No tests were run for this page. The test files listed in section 2 were read/listed (existing ones confirmed present at base `94e6466`; proposed ones confirmed absent), not executed. No test result is claimed.
- No live probe was run. Nothing here claims untested success.
- Paths were verified against the GitHub API tree at base `94e6466` (2,078 entries, not truncated) and the four shared files were re-checked with raw HEAD fetches. The HANDOFF's line citations (for example `migrations/sql/AI_PostgreSQL_Schema_v2_0.sql` lines 60–96, `packages/contracts/contracts/__init__.py` lines 168–205 and 212) were copied from the HANDOFF, not re-read line by line.
- Whether the HANDOFF's "must not touch" list conflicts with its own "build" list beyond the gaps in section 7 was not checked line by line.
