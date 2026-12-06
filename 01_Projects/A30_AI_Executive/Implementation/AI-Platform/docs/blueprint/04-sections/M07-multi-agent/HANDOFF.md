# HANDOFF M7: Multi-agent registry, supervised handoffs, evaluations

Milestone source: `docs/POST_V1_PLAN.md`, section "M7 — Multi-agent: persistent registry, supervised handoffs, evaluations" (effort 8-13 days). Design reference named by the plan: `AGENTS_AND_SKILLS.md` (at `01_Projects/A30_AI_Executive/AGENTS_AND_SKILLS.md`).

## Scope

Outcome from the plan: agents become registry rows with versions, permissions, evaluations and approval-gated activation, instead of only the static worker catalog; structured agent messages with task and correlation IDs; a supervisor that catches timeouts, low confidence and repeated failures. No new library; PostgreSQL plus the existing worker. Temporal was considered and rejected for the free tier (`docs/POST_V1_PLAN.md`, M7 Libraries).

Already built in "M7 slice 1" (verified, do not rebuild):
- Registry rows with versions and approval: table `agent_definitions` (`key, name, version, status draft|approved|deprecated|archived, profile, capabilities, policies, max_autonomy_level 1..5, approved_by, approved_at, review_note`, unique on tenant, project, key, version) and `agent_instances` (`state` among created, queued, starting, running, waiting, degraded, stopping, stopped, failed, quarantined) in `migrations/sql/AI_PostgreSQL_Schema_v2_0.sql` (lines 60-96).
- Routes in `apps/api/app/main.py`: `GET/POST /api/v1/agents/definitions`, `POST .../definitions/{id}/approve` (needs `agent:approve`, uses `If-Match` or body `version`, 409 on a version conflict), `POST /api/v1/agents/instances` (202, needs approved definition, autonomy not above `max_autonomy_level`, supports `Idempotency-Key`), `POST .../instances/{id}/stop`, `GET /api/v1/agents/instances`, `GET /api/v1/agents/catalog`, `GET /api/v1/agents/presets`, `POST /api/v1/agents/presets/{role}/clone`.
- Clone, disable, enable: `apps/api/app/agent_definition_ops.py`.
- Role presets planner, researcher, writer, reviewer: `apps/api/app/services/agent_presets.py` (`PRESET_VERSION = 1`).
- Evaluations, structured messages, supervisor scan: `apps/api/app/agent_registry.py` and migration `0037_agent_registry_m7.py`. Routes: `POST/GET /api/v1/agents/definitions/{id}/evaluations`, `POST/GET /api/v1/agents/messages`, `POST /api/v1/agents/supervisor/scan`, `GET /api/v1/agents/supervisor/findings`, `POST /api/v1/agents/supervisor/findings/{id}/resolve`. Evaluation gate: a definition with `policies.require_evaluation = true` cannot be approved until its latest evaluation passed (`check_evaluation_gate`). The scan records at most one open finding per (task, kind) for `timeout`, `repeated_failure`, `low_confidence` (confidence under 0.5) and never changes a task.
- Worker loop runs the scan when `A30_SUPERVISOR_SCAN_ENABLED` is on, every `A30_SUPERVISOR_SCAN_INTERVAL_SECONDS` (default 300) (`apps/worker/worker/main.py`, `run_supervisor_scan_safely`).
- Static catalog the worker actually uses: `AGENT_CATALOG`, `resolve_agent_for_task`, `execute_agent_handoff` (loop detection and `can_handoff_to` check) in `apps/worker/worker/agents.py`.

Not built yet (this section's job):
1. The worker still resolves agents only from the static `AGENT_CATALOG`. No code path was found that makes the worker read an approved `agent_definitions` row to choose tools, budget or handoff targets (`apps/worker/worker/main.py` calls `resolve_agent_for_task`; grep for `agent_definitions` in `apps/worker` found nothing). Build a resolver: a task may name a `definition_id` (or the tenant maps a task type to one); if the row is `approved` it supplies `allowed_tools` (from `capabilities`), `max_steps`, `max_cost_usd`, `timeout_seconds`, `can_handoff_to` (from `policies`), clamped by the platform ceilings. Fallback is the catalog.
2. Supervised handoff in the worker: write `agent_messages` rows (`handoff`, `result`, `escalation`) with `task_id` and `correlation_id` at each handoff, and enforce loop detection and `can_handoff_to` for registry agents the same way `execute_agent_handoff` does for the catalog.
3. Supervisor acting on findings: today it only records. Add an explicit, human-visible escalation path: a finding of `low_confidence` or `repeated_failure` creates an in-app notification (use the M8 notification path, see [M8 handoff](../M08-proactive-monitoring/HANDOFF.md)) and a task flag; it still never changes or cancels a task by itself.
4. Conflict handling: when two agents return conflicting results, return both to the planning agent for evidence-based resolution and escalate critical security disagreements to an independent Security Auditor role (`AGENTS_AND_SKILLS.md` lines 69, 82-85, 148). The Auditor must be read-only, enforced in code by permissions, not by documentation.
5. Evaluation suites that actually run: a small fixed suite per preset role whose result is posted to the existing evaluations route. Scores are evidence; the gate only reads `passed`.

## Out of scope

- Self-created agents that activate themselves. Activation stays approval-gated and human (`docs/POST_V1_PLAN.md`, M7 Risks).
- Any agent tool with an outside side effect beyond the existing `external_notify`, which already requires explicit approval (`packages/providers/providers/tool_gateway.py`).
- New model providers or paid models.
- Durable workflow engines such as Temporal.
- The Cyber Defense and SOC agents (`apps/worker/worker/soc_agent.py`) and M10 role work, except the read-only Auditor permission named above.
- UI screens (separate section) and Android.
- Raising `max_autonomy_level` ceilings or changing `authorize_action` (`packages/policies/policies/__init__.py`).

## Interface contracts with API shapes

Shared rules: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [data-models](../../03-contracts/data-models.md), [events-and-queue](../../03-contracts/events-and-queue.md), [error-codes](../../03-contracts/error-codes.md).

Existing (verified; must not change):
```
POST /api/v1/agents/definitions   {project_id, key(2..64), name(1..200), profile{}, capabilities[<=50], policies{}, max_autonomy_level 1..5}
POST /api/v1/agents/definitions/{id}/approve  {version, review_note?}  header If-Match? -> {id, status:"approved", version, approved_at}
POST /api/v1/agents/instances     {definition_id, autonomy_level 1..5 (default 2), config{} (<=64KB)} header Idempotency-Key? -> 202
POST /api/v1/agents/definitions/{id}/evaluations {suite, score 0..1, passed, evidence{}} -> 201 {id, definition_id, definition_version, passed, created_at}
GET  /api/v1/agents/definitions/{id}/evaluations -> {items[]}
POST /api/v1/agents/messages {task_id, correlation_id(<=200), kind in request|result|handoff|escalation|info, payload{}, confidence?, sender_instance_id?, recipient_instance_id?} -> 201 {id, task_id, kind, created_at}
GET  /api/v1/agents/messages?task_id= -> {items[]}
POST /api/v1/agents/supervisor/scan -> {opened[], count}
GET  /api/v1/agents/supervisor/findings?open_only=true -> {items[]}
POST /api/v1/agents/supervisor/findings/{id}/resolve
```
(sources: `packages/contracts/contracts/__init__.py` lines 168-205; `apps/api/app/agent_registry.py`; `apps/api/app/main.py`). Permissions: reads `agent:read`; writes `agent:write`; approve and enable `agent:approve`.

Proposed additive (new fields, new route; no rename):
```
POST /api/v1/tasks body gains optional "definition_id": str   (`TaskCreateRequest` in `packages/contracts/contracts/__init__.py` line 212 has `project_id, title, task_type, priority, input` today and no `definition_id`; the alternative is to carry it in `input`)
GET  /api/v1/agents/definitions/{id}/resolved  (agent:read) ->
     {"definition_id": str, "version": int, "effective": {"allowed_tools": [str], "max_steps": int,
      "max_cost_usd": float, "timeout_seconds": float, "can_handoff_to": [str]}, "clamped": [str]}
GET  /api/v1/tasks/{task_id}/handoffs (agent:read) -> {"items":[{"from": str, "to": str, "correlation_id": str, "kind": str, "created_at": str}]}
```
Policy keys inside `agent_definitions.policies` (proposed, stored verbatim JSON): `max_steps`, `max_cost_usd`, `timeout_seconds`, `can_handoff_to`, `require_evaluation` (existing key). Platform ceilings are the maxima in `AGENT_CATALOG` (coding is the highest: 6 steps, 2.0 USD, 60 s). A registry value above a ceiling is clamped and reported in `clamped`, never silently accepted.
New error codes (via the lead): `HANDOFF_LOOP` (409), `HANDOFF_NOT_ALLOWED` (403). Reuse `CONFLICT`, `POLICY_DENIED`, `NOT_FOUND`, `VALIDATION_ERROR`.

Event contract: approval and handoff events use the outbox the worker already writes (`enqueue_outbox_event`, for example `approval.requested.v1` and `task.<status>.v1` in `apps/worker/worker/main.py`). New event types: `agent.handoff.v1`, `agent.escalation.v1`, data `{task_id, from, to, correlation_id}`. See [events-and-queue](../../03-contracts/events-and-queue.md).

## Data it owns

Existing: `agent_definitions`, `agent_instances`, `agent_evaluations`, `agent_messages`, `supervisor_findings` (`migrations/sql/AI_PostgreSQL_Schema_v2_0.sql`, `0037_agent_registry_m7.py`, all tenant RLS with `FORCE`). Grants are `SELECT, INSERT` on evaluations and messages and `SELECT, INSERT, UPDATE` on findings (`0037`).
Proposed additive migration: `agent_messages.from_agent_key TEXT NULL` and `to_agent_key TEXT NULL` (catalog agents have no instance row); `supervisor_findings.escalated_at TIMESTAMPTZ NULL`. No other table changes.
It reads but does not own: `tasks`, `notifications`, `users`.

## Env names (names only)

Existing: `A30_SUPERVISOR_SCAN_ENABLED`, `A30_SUPERVISOR_SCAN_INTERVAL_SECONDS`, `MODEL_PROVIDER`, `APP_ENV`, `REDIS_URL`, `WORKER_IDLE_MIN_SECONDS`, `WORKER_IDLE_MAX_SECONDS` (`apps/worker/worker/main.py`).
Proposed: `A30_REGISTRY_AGENTS_ENABLED` (default off; when off the worker uses only `AGENT_CATALOG`), `A30_SUPERVISOR_LOW_CONFIDENCE` (default 0.5, currently a constant `LOW_CONFIDENCE` in `agent_registry.py`). Register in [env-names](../../03-contracts/env-names.md).

## Files it owns

Existing (edit within this section): `apps/api/app/agent_registry.py`, `apps/api/app/agent_definition_ops.py`, `apps/api/app/services/agent_presets.py`, `apps/worker/worker/agents.py`, `apps/worker/worker/catalog_validation.py`.
New (proposed): `apps/worker/worker/agent_resolver.py`, `apps/worker/worker/handoff.py`, `apps/worker/worker/eval_suites.py`, one migration, tests `tests/unit/test_agent_resolver_m7.py`, `tests/unit/test_handoff_registry_m7.py`, `tests/unit/test_supervisor_escalation_m7.py`, `tests/unit/test_eval_suites_m7.py`, doc `docs/MULTI_AGENT_M7.md`.
Narrow edits only (shared, lead reviews): the step loop and the synthesis call in `apps/worker/worker/main.py` (replace `resolve_agent_for_task(task["task_type"])` with the resolver behind `A30_REGISTRY_AGENTS_ENABLED`), and route registration in `apps/api/app/main.py` for any new module (one line).

## Files it must not touch

`packages/policies/policies/__init__.py` and `packages/providers/providers/tool_gateway.py` (permissions and tool gate; the Auditor role's permission set is requested from the lead, not edited here), `packages/providers/providers/router.py`, `apps/api/app/deps.py`, `apps/api/app/envelope.py`, migrations `0001` to `0039`, `apps/worker/worker/soc_agent.py`, `apps/worker/worker/queue.py`, `apps/worker/worker/stale_recovery.py`, `apps/skill_runner/`, `apps/web/`, `apps/android/`, `openapi.yaml`, CI workflows, and `docs/blueprint/` outside this folder.

## Acceptance criteria

1. With `A30_REGISTRY_AGENTS_ENABLED` off, behavior and all existing tests are identical (`tests/unit/test_agent_registry_m7.py`, `test_supervisor_worker_m7.py`, `test_migration_0037_agent_registry.py` pass untouched).
2. A task bound to an approved definition runs with that definition's effective limits, clamped to the platform ceilings, and the clamp is visible in `GET .../resolved`.
3. A draft, deprecated, archived or other-tenant definition is never used; the task falls back or fails with `CONFLICT`, as the product decision says (decide with the lead and test both).
4. A registry agent cannot hand off to an agent outside its `can_handoff_to`, nor to one already visited in the same task (`HANDOFF_NOT_ALLOWED`, `HANDOFF_LOOP`), matching `execute_agent_handoff`.
5. Every handoff writes an `agent_messages` row with `task_id` and `correlation_id` equal to the task's `operation_id` (`main.py` uses `str(task["operation_id"])` as correlation).
6. The supervisor opens at most one open finding per (task, kind) (existing unique index `uq_supervisor_open`), and escalation never changes a task's status.
7. A definition with `require_evaluation` still cannot be approved without a passing latest evaluation, and a registry agent whose latest evaluation failed is not launched [decision to confirm with the lead].
8. The Auditor role cannot write: a permission test shows it has no `*:write` permission and no approve permission on production-affecting resources.
9. Cross-tenant: tenant A's definitions, messages and findings are invisible to tenant B (API test plus the Postgres RLS lane `docs/POSTGRES_CI.md`).
10. Budget accounting is unchanged: each LLM call still goes through `check_budget_before_execution` and records actual usage.
11. Gate passes and a live probe runs one two-agent handoff end to end with the flag on, then off again.

## Tests first

Write these failing tests before code: resolver clamp table (values above and below ceilings, missing keys, unknown tool names are dropped and reported); handoff matrix (allowed, not allowed, loop, unknown agent) for registry and catalog agents; supervisor escalation creates exactly one notification per open finding per day and none for resolved ones; authz matrix for the new `resolved` and `handoffs` routes; migration test copying `tests/unit/test_migration_0037_agent_registry.py`; eval suite runner posts a result through the existing route with a fake provider (no network, `MODEL_PROVIDER=mock`, which is refused in production by `_default_model_provider`).

## Risks

- Scope creep: the design allows self-created agents; keep creation human and activation approved (`docs/POST_V1_PLAN.md`, M7 Risks).
- State complexity multiplies the test surface. The feature flag exists so the catalog path can never be broken by registry bugs.
- Conflict handling and the Auditor escalation must be real code, not a document; today they are described only in `AGENTS_AND_SKILLS.md`.
- Capabilities in a registry row are free text lists; map them only to tools that exist in the gateway and drop the rest, otherwise a row could name a tool it cannot use (`ProductionToolGateway.execute` rejects unregistered tools, `packages/providers/providers/tool_gateway.py`).
- Prompt injection between agents: handoff payloads are untrusted data for the next agent; reuse `_escape_untrusted` and the `<untrusted_data>` wrapper in `agents.py`.
- Cost: more agents per task means more LLM calls against the tenant budget; keep per-task caps from the definition and the existing tenant budget check.
- Lines in `AGENTS_AND_SKILLS.md` were cited from the plan's review notes (archived in ../../../../../../../../03_Archive/review-notes-ai-platform-docs-2026-12-06.md) and a text search; read the file in full before coding the Auditor path [UNVERIFIED beyond the cited lines].

## How to deliver patches back

- Base: `git am` target is `origin/main` of `github.com/aliwakkaf103-collab/My-workspace`. This handoff was written against commit `b59ecd2394263b92c10b8473dd44b444c7ed998d`. Build on that commit or a newer `origin/main`; name the exact base SHA in the cover note of every patch. All paths below are relative to `01_Projects/A30_AI_Executive/Implementation/AI-Platform/` (called AI-Platform).
- Format: one or more patches made with `git format-patch --stdout <base>..HEAD > <section>.patch`. Each patch must apply with `git am --3way` on the named base with no conflicts. Do not send a pull request or push to `main`.
- Our gate decides. The reviewer applies the patch on a throwaway branch and runs the gate: tsc, vitest and pytest, with a docs-only change covered by `tests/unit/test_docs_b7.py` (source: `docs/BACKLOG_PROCESS.md` line 10, `CONTRIBUTING.md` line 20). `scripts/pre_push_gate.sh` exists in the repo; whether it is the exact gate command is [UNVERIFIED], ask the lead.
- Every patch includes tests. A patch without a test is not reviewed (same two sources).
- The builder never merges. Merge into `main` is done only by the lead after the gate passes and a live probe is done. A section is "done" only after both.
- If `origin/main` moves, rebase and resend against the new SHA. Do not resolve conflicts in files this section must not touch; report them instead.
- No secrets, tokens or personal data in a patch, in test fixtures or in the cover note.
- Shared contracts live in the sibling Front 2 documents. This section links to them by name and does not redefine them: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [data-models](../../03-contracts/data-models.md), [events-and-queue](../../03-contracts/events-and-queue.md), [env-names](../../03-contracts/env-names.md), [error-codes](../../03-contracts/error-codes.md). If a contract file disagrees with the code cited here, the code wins and the disagreement goes in the cover note.

## Conventions used in this document

- "Verified" means the claim cites a file in the repo at the base SHA above. `[UNVERIFIED]` means it was not confirmed against code or docs in this pass.
- "Existing" means already in the repo. "Proposed" means a design for the builder to confirm or change with the lead; it is not in the repo.
- Response envelope for every JSON route: `{"data": ..., "meta": {"request_id": str, "schema_version": "1.0"}}` (`apps/api/app/envelope.py`, `ok_response`). Errors raise `ApiError(status, code, message, details)` (`apps/api/app/deps.py`). Permission check is `require_perm("<resource>:<action>")` (`apps/api/app/deps.py`), with role-to-permission sets in `packages/policies/policies/__init__.py`.
