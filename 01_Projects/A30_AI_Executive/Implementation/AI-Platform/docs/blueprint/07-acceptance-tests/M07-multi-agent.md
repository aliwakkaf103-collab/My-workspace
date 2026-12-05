# Acceptance tests M07: multi-agent

Source: `04-sections/M07-multi-agent/HANDOFF.md`, "Acceptance criteria" 1 to 11. Proposed names below follow the "Tests first" list in that file.

| # | Criterion | Proof | Test file | How it is checked |
|---|---|---|---|---|
| 1 | Flag `A30_REGISTRY_AGENTS_ENABLED` off: same behavior | unit | Existing: `tests/unit/test_agent_registry_m7.py`, `test_supervisor_worker_m7.py`, `test_migration_0037_agent_registry.py` | Run untouched. Add one new test that with the flag off the worker still calls the catalog path only. |
| 2 | Approved definition runs with effective limits, clamped to platform ceilings; clamp shown by `GET .../resolved` | unit | Proposed: `tests/unit/test_agent_resolver_m7.py` | Clamp table: values above and below the ceiling (coding agent: 6 steps, 2.0 USD, 60 s), missing keys, unknown tool names dropped and listed in `clamped`. |
| 3 | Draft, deprecated, archived and other-tenant definitions are never used | unit + db | Proposed: same file; RLS case in the db lane | One case per status. Fallback or `CONFLICT` is a product decision to settle with the lead; test both before choosing. |
| 4 | No handoff outside `can_handoff_to`, none to an already visited agent | unit | Proposed: `tests/unit/test_handoff_registry_m7.py` | Matrix: allowed, not allowed (`HANDOFF_NOT_ALLOWED`, 403), loop (`HANDOFF_LOOP`, 409), unknown agent; run for registry and catalog agents and compare with `execute_agent_handoff` in `apps/worker/worker/agents.py`. |
| 5 | Every handoff writes an `agent_messages` row with `task_id` and `correlation_id` equal to the task's `operation_id` | unit | Proposed: same file | Fake DB or recorder; assert one row per handoff with the right kind (`handoff`, `result`, `escalation`). |
| 6 | One open finding per (task, kind); escalation never changes task status | unit + db | Proposed: `tests/unit/test_supervisor_escalation_m7.py` | Scan twice, expect one finding; unique index `uq_supervisor_open` in the db lane. Exactly one notification per open finding per day, none after resolve. Task status identical before and after. |
| 7 | `require_evaluation` still blocks approval; failed latest evaluation blocks launch | unit | Existing: `test_agent_registry_m7.py` (gate). Proposed: launch case in `test_agent_resolver_m7.py` | Launch rule is marked "decision to confirm with the lead" in the handoff; do not test it until decided. |
| 8 | Auditor role cannot write | unit | Proposed: `tests/unit/test_auditor_permissions_m7.py` | Assert the role's permission set contains no `*:write` and no approve permission on production-affecting resources. The permission set itself is requested from the lead (`packages/policies/` is not editable here). |
| 9 | Cross-tenant invisibility of definitions, messages, findings | unit + db | Proposed: authz matrix in the same files; RLS lane | Owner, member, other tenant, for the new `resolved` and `handoffs` routes too. |
| 10 | Budget accounting unchanged | unit | Proposed: case in `test_handoff_registry_m7.py` | Each LLM call goes through `check_budget_before_execution` and records usage; fake provider with `MODEL_PROVIDER=mock`. |
| 11 | Live two-agent handoff, flag on then off | live | none | Lead's probe after the gate. If not run, report "untested". |

Also from "Tests first": evaluation suite runner posts to the existing evaluations route with a fake provider (Proposed: `tests/unit/test_eval_suites_m7.py`), and a migration test copied from `test_migration_0037_agent_registry.py` for the two new nullable columns.

Not verified: the exact assertions of the existing M7 tests were not re-read for this page; open them before extending.
