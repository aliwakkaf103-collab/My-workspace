# HANDOFF M10: Security team, independent auditor, incident playbooks, scoped telemetry

Milestone source: `docs/POST_V1_PLAN.md`, section "M10" (effort 6-10 days). Role definitions: `01_Projects/A30_AI_Executive/AGENTS_AND_SKILLS.md` section 6 (Cyber Defense, Security Auditor, Incident Response; "the first security agent does not self-certify"; auditor "read-only by default"). Written against origin/main `2b65507a3a1febcaf3ae8772537aabebe252d107`. Paths are relative to `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`.

## Scope

- Independent auditor: a Security Auditor path that can read Cyber Defense evidence (assets, events, incidents, responses, audit events) and record its own finding or block, without being able to change them.
- Incident playbooks: written playbooks for the incident types the SOC rules produce, and one rehearsal run, recorded as evidence.
- App-layer telemetry: security events from the app itself (auth failures, rate limits, lockdown refusals) feed the existing SOC event ingest for an authorized asset, scoped per tenant.

What exists today (verified in code):
- SOC routes live in `apps/api/app/main.py` under `/api/v1/soc/`: assets, events, rules, incidents, `propose-response`, and `responses/{id}/execute` (`propose_soc_response`, `execute_soc_response`). Execution requires an approved approval row, else 403 `POLICY_DENIED`.
- Logic in `apps/worker/worker/soc_agent.py`: `assert_asset_authorized`, `classify_event_mitre`, `ingest_security_event`, `correlate_incident`.
- Permissions `soc:read`, `soc:write`, `soc:respond` in `packages/policies/policies/__init__.py`. Admin and Reviewer hold all three; Owner holds `*`; Operator, Developer and Member hold none of them.
- The `security_audit` catalog agent has tools `knowledge_search` and `document_reader` only, 5 steps, 1.5 USD (`apps/worker/worker/agents.py`, `AGENT_CATALOG["security_audit"]`). It is a defensive reviewer, not an independent evidence reader today.
- Weekly digest: `docs/dev/services/security_digest.md`. Credential sweep: `docs/dev/services/credential_sweep.md`.

## Out of scope

- A SIEM. Wazuh is rejected for the free tier; osquery only if a real host needs telemetry (`docs/POST_V1_PLAN.md` M10).
- Any offensive testing, or any asset not in the authorized asset list.
- Automatic containment. Responses stay human-approved.
- Paid scanners or hosted services.

## Interface contracts with API shapes

Envelope, auth and roles: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [error-codes](../../03-contracts/error-codes.md), [data-models](../../03-contracts/data-models.md), [events-and-queue](../../03-contracts/events-and-queue.md), [env-names](../../03-contracts/env-names.md).

Existing, unchanged: the SOC routes listed above.

Proposed new, to confirm with the lead in a first docs patch (none exist yet):

| Route | Shape |
|---|---|
| `GET /api/v1/soc/audit/evidence?incident_id=` | read-only bundle for one incident: events, rule hits, proposed responses, approvals, related audit events. New permission `soc:audit`, held by a new auditor role and not by the role that holds `soc:respond`. |
| `POST /api/v1/soc/audit/findings` | body `{incident_id, verdict: "confirmed"|"disputed"|"escalate", note}`; stores the auditor's finding; `disputed` or `escalate` blocks `execute_soc_response` for that response until a human clears it. |
| `GET /api/v1/soc/playbooks` | list of playbook ids and titles from the repo (read-only). |

Independence rule to enforce in code: the same user or agent that proposed or executed a response cannot file the audit finding for it. Return 403 `POLICY_DENIED` otherwise.

## Data it owns

New tenant tables with RLS and a migration ([HOWTO_MIGRATIONS](../../../dev/HOWTO_MIGRATIONS.md)): `security_audit_findings`. Reads `security_incidents`, `incident_responses`, `approval_requests`, `audit_events`, and the SOC event tables. Audit events to add through `record_audit_event`: `soc.audit_finding`, `soc.response_blocked`. Where the SOC tables were created (migration number) is [UNVERIFIED]; the plan says migration 0007, find it before writing the new migration.

## Env names (names only)

Proposed: `A30_APP_TELEMETRY_ENABLED` (default off, like `A30_MONITORS_ENABLED`). Register in the env-names contract and `docs/dev/ENV_VARS_REFERENCE.md` through the lead. Never commit values.

## Files it owns

- New: auditor module and routes, `security_audit_findings` migration, tests, `docs/playbooks/` (one file per incident type).
- `docs/dev/api/` page for the new module.

## Files it must not touch

- `apps/worker/worker/soc_agent.py` correlation and MITRE classification rules, except a failing test that proves a bug.
- `execute_soc_response` approval check beyond adding the block rule.
- `apps/api/app/security.py`, auth, cookies, rate limiters.
- Role tables for existing roles: adding a role or permission goes through the lead.

## Acceptance criteria

1. A user with only `soc:audit` can read the evidence bundle and file findings, and cannot create assets, events, rules, incidents or responses (403).
2. The proposer or executor of a response cannot audit it.
3. A `disputed` or `escalate` finding makes `execute_soc_response` return 403 until cleared by a human with the right permission.
4. Tenant A never sees tenant B evidence or findings (RLS test).
5. One playbook rehearsal is run on a test tenant and the record is stored as a doc: steps taken, time, what failed. A playbook never rehearsed is marked untested.
6. With `A30_APP_TELEMETRY_ENABLED` off, no new events are written. With it on, an auth-failure burst produces one normalized event on an authorized asset, and no password, token or email address is in the event text.
7. No existing SOC test changes.
8. Gate passes and a live probe of the three new routes is recorded, or marked untested.

## Tests first

Write failing tests for: independence rule, `soc:audit` read-only, block on dispute, RLS isolation, telemetry off by default, telemetry redaction. Existing SOC tests to keep green: `tests/unit/test_soc_asset_window.py`, `test_soc_incident_newest_events.py`, `test_soc_pg_types.py`, `test_soc_rules_and_oauth_providers_b6.py`.

## Risks

- The auditor is only meaningful if independence is enforced in code, not in a prompt.
- Admin and Reviewer already hold `soc:respond`; adding the auditor role must not let a user hold both `soc:respond` and `soc:audit` by accident [needs a lead decision on role design].
- Telemetry can leak personal data into event text; redact at the source.
- Playbooks never rehearsed are paperwork.
- Scheduled image scans (Trivy) depend on the CI setup; the workflow files were not found at the AI-Platform root, so their location and current Trivy config are [UNVERIFIED].

## How to deliver patches back

- Base: `git am` target is `origin/main` of `github.com/aliwakkaf103-collab/My-workspace`. Name the exact base SHA in every cover note. This file was written against `2b65507a3a1febcaf3ae8772537aabebe252d107`.
- Format: `git format-patch --stdout <base>..HEAD > <section>.patch`, applying with `git am --3way` and no conflicts. No pull request, no push to `main`.
- Our gate decides: tsc, vitest and pytest, with docs-only changes covered by `tests/unit/test_docs_b7.py`. Whether `scripts/pre_push_gate.sh` is the exact gate command is [UNVERIFIED]; ask the lead.
- Every patch includes tests.
- The builder never merges and never deploys. The lead merges after the gate and a live probe.
- If `origin/main` moves, rebase and resend. Report conflicts in files this section must not touch.
- No secrets, tokens or personal data in a patch, fixture or cover note. Label every claim live, emulator, code-only or untested.
