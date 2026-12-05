# Stubs M06: Skill Foundry

Source: `04-sections/M06-skill-foundry/HANDOFF.md`, "Tests first" and criteria 1 to 11.

## Existing tests to keep green
`tests/unit/test_skill_*.py`, `test_create_skill_manifest.py`, `test_skills_limit.py`, plus `tests/security/test_skill_*` files and `tests/unit/test_skill_lifecycle_gates_b6.py` (the authz style to copy). Migration style: `tests/unit/test_migration_0037_agent_registry.py`.

## New test stubs
| Name | Asserts | Fakes |
|---|---|---|
| `test_scanner_result_shapes` | Scanner output has the documented shape; a high finding blocks `passed`; a crash or missing tool gives `ran: false`, never a pass. | Fake scanner runner (no bandit needed). |
| `test_publish_needs_passing_test_with_scanners` | A skill cannot reach `published` without a passing `test` report that includes a scanners block; a manifest edit afterwards returns it to `draft`. | None. |
| `test_evidence_route_authz_matrix` | `GET /api/v1/skills/{id}/evidence` works for `skill:read`, and is denied for other tenants; cases: reader, writer, approver, other tenant. | API test client. |
| `test_signature_round_trip_and_tamper` | A published version has `manifest_sha256` and a signature; changing the stored manifest makes `execute` and `rollback` fail with `SIGNATURE_INVALID`. | Throwaway key generated inside the test, never committed. |
| `test_unsigned_legacy_executes_when_not_required` | With `A30_SKILL_REQUIRE_SIGNATURE` off, unsigned legacy versions still run. | None. |
| `test_rollback_refuses_failed_validation_or_signature` | Rollback refuses a version failing today's validation or its signature. | None. |
| `test_no_auto_approve_path` | No code path sets `approved` or `published` without `skill:approve`; `approval_valid` is never read from a request body. | Source test plus API test. |
| `test_audit_events_present` | `skill.signed` and `skill.scan_completed` are added; the existing five stay. | Recorder for `helpers.record_audit_event`. |
| `test_signing_key_not_in_output` | The key is absent from logs, errors, audit metadata and test output. | Capturing logger. |
| `test_migration_0038_style` | Migration test in the style of `test_migration_0037_agent_registry.py` (number to be set by the lead). | None. |
| `test_rls_cross_tenant_skill_rows` | Cross-tenant invisibility, modeled on the 0025 policy. | Postgres lane. |

## Not stubbable
Draft from a real conversation, test, approve, publish, execute a read-only tool, roll back, as a live probe. Signing key storage on a free tier is an owner decision.

## Not verified
The test names are proposals; the migration number and the existing test contents were not checked for this page.
