# Stubs for M07 multi-agent

Base `origin/main` `2b65507a`. See [README](README.md) for what a stub is. Section: [M07 HANDOFF](../04-sections/M07-multi-agent/HANDOFF.md).

| Missing dependency | Stub | Replaced by | Tested in |
|---|---|---|---|
| Model calls in a handoff chain | `MockModelProvider` | the real provider chosen by the router | `tests/unit/test_handoff_registry_m7.py` (proposed) |
| Auditor role permission set | use the existing `agent:read`, `agent:write`, `agent:approve` only | permission set the lead adds to `packages/policies/policies/__init__.py` | `tests/unit/test_agent_resolver_m7.py` (proposed) |
| Resolver switch | `A30_REGISTRY_AGENTS_ENABLED` unset (off): the worker keeps `resolve_agent_for_task` | the flag turned on after approval | same file; off-state must leave existing tests unchanged |
| Broker for `agent.handoff.v1` and `agent.escalation.v1` | assert on the `outbox_events` rows written by `enqueue_outbox_event`; no broker | the worker dispatch when the worker runs | outbox assertion in the same tests |
| Registry definition rows | rows inserted by the test with a low `max_autonomy_level` and an approved status | rows made through `POST /api/v1/agents/definitions` and `.../approve` | `tests/unit/test_eval_suites_m7.py` (proposed) |

## Not verified

The stub shapes were not coded. The exact fixtures in the existing M07 tests were not read.
