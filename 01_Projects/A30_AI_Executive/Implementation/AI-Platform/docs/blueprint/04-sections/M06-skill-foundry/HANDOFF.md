# HANDOFF M6: Skill Foundry, from conversation to an approved, signed, reversible skill

Milestone source: `docs/POST_V1_PLAN.md`, section "M6 — Skill Foundry: the owner turns a conversation into a reusable, approved skill" (effort 8-13 days).

## Scope

Outcome from the plan: from a chat, A30 drafts a skill, scans it, runs it in the sandbox, shows evidence, and activates it only after the owner approves; signed versions with rollback.

Much of this already exists. Read this list first so nothing is rebuilt (all verified):
- Draft from a conversation: `POST /api/v1/skills/from-conversation` body `{conversation_id}`; returns a draft that is not saved and never published (`apps/api/app/skill_foundry_api.py`, `skill_from_conversation`; permission `skill:write`; tests `tests/unit/test_skill_from_conversation.py`).
- Guided draft, validate, dry-run, history, diff, rollback: `POST /api/v1/skills/draft`, `POST /api/v1/skills/validate`, `POST /api/v1/skills/{id}/dry-run`, `GET /api/v1/skills/{id}/history`, `GET /api/v1/skills/{id}/diff?from=&to=`, `POST /api/v1/skills/{id}/rollback` body `{to_version?}` (`apps/api/app/skill_versions.py`).
- Lifecycle in the main app: `GET/POST /api/v1/skills`, `GET/PATCH/DELETE /api/v1/skills/{id}`, `POST .../activate`, `POST .../test`, `POST .../publish`, `POST .../execute`, `GET .../runs`, `GET .../versions` (`apps/api/app/main.py`, route lines ~4446-5300).
- Approval reset: a PATCH that changes the manifest on a `tested`, `approved` or `published` skill sends it back to `draft` (`main.py`, `update_skill`; test `tests/unit/test_skill_patch_resets_approval.py`).
- Versions: table `skill_versions(id, tenant_id, skill_id, version_no, manifest, description, note, created_by, created_at)` with RLS (`migrations/versions/0025_skill_versions.py`). Publish and rollback each append a version (`snapshot_skill`).
- Status values allowed in the database: `draft, testing, tested, review, approved, published, disabled, rejected, deprecated` (`migrations/versions/0006_p7_skills_sandbox_oauth.py`).
- Static check today is only manifest validation: required keys, forbidden permissions, registered tools, timeout 1-120 s, egress allowlist, budget (`apps/worker/worker/skill_sandbox.py`, `validate_skill_manifest`, `run_static_security_checks`). There is no code scan: a skill is a manifest of tool steps, not free Python (see Risks).
- Sandbox: the `skill_runner` container (`apps/skill_runner/main.py`, `POST /execute`, `GET /health`, shared-secret header `X-Runner-Token`, fail closed in staging and production). Execution backends are gVisor or Firecracker, or the opt-in free `gateway_mediated` adapter limited to read-only tools (`skill_sandbox.py`).
- Daily run quota: `GET /api/v1/skill-quota`, `QUOTA_EXCEEDED` 429 (`skill_foundry_api.py`).
- Direct execution never takes `approval_valid` from the request (`main.py`, `execute_skill` comment).

Build (proposed, in this order):
1. Evidence bundle per skill version: validation result, scan results, dry-run plan, one sandbox test run output, all stored and shown to the approver before `activate` or `publish`.
2. Scan step in `POST /api/v1/skills/{id}/test`: add scanner results (bandit and semgrep OSS for any code artifact; `pip-audit` for declared dependencies) as additional entries in `last_test_report`. For manifest-only skills the scanners have nothing to scan; the step records `"scanners": {"applicable": false}` rather than pretending a pass.
3. Signed versions: sign the canonical manifest hash of each published version with a key the platform controls (cosign is the plan's choice; a plain Ed25519 signature stored with the version is an acceptable first step) and verify the signature before `execute` and before `rollback` restores a version.
4. Approval UI contract: evidence plus an explicit approve action by a user holding `skill:approve`. The approver can never be the creator when the tenant setting says so (proposed, see Acceptance).
5. Rollback safety kept as is: a version that no longer passes validation cannot be re-published (`rollback` already enforces this).

## Out of scope

- Letting a skill run arbitrary Python or shell. The sandbox boundary stays the container, not RestrictedPython alone (`docs/POST_V1_PLAN.md`, M6 Risks).
- Any new tool for skills that has a side effect. The free adapter only allows tools the gateway marks `side_effect=False` (`skill_sandbox.py`).
- Auto-approval. Approval stays human.
- A public skill marketplace or sharing across tenants (`skills.visibility` allows `private` and `tenant` only: `0006_p7_skills_sandbox_oauth.py`).
- Changes to the skill runner's isolation backends or to Render deployment.
- Built-in template gallery content (`/api/v1/skill-templates`), except keeping it working.

## Interface contracts with API shapes

Shared rules: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [error-codes](../../03-contracts/error-codes.md). Envelope: `{"data": ..., "meta": {"request_id", "schema_version": "1.0"}}`.

Existing shapes that must not change (verified in code):
```
POST /api/v1/skills/validate   {manifest: object}                    -> {valid: bool, errors: [{...coded}]}
POST /api/v1/skills/draft      {name, description?, wanted_tools?[]} -> {manifest, validation_errors, name, checksum, available_tools[]}
POST /api/v1/skills/{id}/dry-run {inputs?: object}                   -> plan object + approval_status
GET  /api/v1/skills/{id}/history                                     -> {items:[{version_no, note, created_by, created_at}], current}
GET  /api/v1/skills/{id}/diff?from=&to=                              -> {from, to, changes[], identical}
POST /api/v1/skills/{id}/rollback {to_version?: int>=1}              -> {id, approval_status:"published", restored_version, version_no}
POST /api/v1/skills/{id}/test                                        -> {id, approval_status, report}  (400 VALIDATION_ERROR when report.passed is false)
POST /api/v1/skills/{id}/publish                                     -> {id, approval_status:"published", approved_at, version_no}
POST /api/v1/skills/{id}/execute {inputs}                            -> {run_id, status, output, error, duration_ms}
```
Permissions: read routes `skill:read`; write, test, dry-run `skill:write`; activate, publish, rollback `skill:approve` (`skill_versions.py`, `main.py`). Role sets: `packages/policies/policies/__init__.py`.

Additive changes (proposed, backward compatible: new fields only, no renames):
```
POST /api/v1/skills/{id}/test  -> report gains:
  "scanners": {"applicable": bool, "bandit": {"ran": bool, "high": int, "medium": int, "low": int}|null,
               "semgrep": {...}|null, "pip_audit": {"ran": bool, "vulnerabilities": int}|null}
  "evidence_id": str

GET /api/v1/skills/{id}/evidence?version=<n|draft>  (permission skill:read)
  -> {"version": int|"draft", "manifest_sha256": str, "validation": {...}, "scanners": {...},
      "dry_run": {...}, "sandbox_run": {"run_id": str, "status": str, "duration_ms": int, "output_preview": str}|null,
      "signature": {"alg": str, "key_id": str, "signed_at": str, "valid": bool}|null}

GET  /api/v1/skills/{id}/history -> items[] gain "manifest_sha256": str, "signature_valid": bool|null
```
New error codes (via the lead): `SIGNATURE_INVALID` (409 on execute or rollback of a version whose signature fails), `SCAN_FAILED` (400, a scanner reported a high finding). Reuse `VALIDATION_ERROR`, `CONFLICT`, `POLICY_DENIED`, `QUOTA_EXCEEDED`.

Runner contract (existing, do not change): `POST /execute` body `{tenant_id, manifest, inputs, approval_valid=false}`; header `X-Runner-Token`; replies `{ok, output, error, duration_ms, sandbox_runtime}` or 503 (unavailable) or 403 (violation) (`apps/skill_runner/main.py`).

Manifest contract (existing): required keys `skill_id, name, version, description, inputs, outputs, permissions, allowed_tools, model_policy, budget_limits, timeout, execution_policy`; forbidden permissions `root, host_fs, docker_socket, raw_db, raw_redis, raw_secrets, shell_exec, network_unrestricted`; at most 10 steps; input 64 KiB, step payload 16 KiB, output 256 KiB (`skill_sandbox.py`).

## Data it owns

Existing: `skills`, `skill_versions`, `skill_runs` (`migrations/versions/0006_p7_skills_sandbox_oauth.py`, `0025_skill_versions.py`). Existing columns on `skills` include `checksum`, `risk_level`, `approval_status`, `approved_by`, `approved_at`, `changelog`, `last_test_report` (`main.py` INSERT and UPDATE statements; full column list is in `migrations/sql/AI_PostgreSQL_Schema_v2_0.sql` [UNVERIFIED line, confirm]).
Proposed additive migration (next revision after the head on your base): add `manifest_sha256 TEXT`, `signature TEXT`, `signature_key_id TEXT`, `signed_at TIMESTAMPTZ` to `skill_versions`. Keep the existing grant `SELECT, INSERT` and RLS policy (`0025`). Add a `skill_evidence` table `(id, tenant_id, skill_id, version_no NULL, report JSONB, created_by, created_at)` with `ENABLE` and `FORCE` RLS and the `tenant_isolation` policy.
It does not own `users`, `tenants`, `conversations`, `messages` (read only for from-conversation).

## Env names (names only)

Existing: `SKILL_EXEC_ADAPTER`, `SKILL_EXEC_ACK_WEAKER_ISOLATION`, `SKILL_RUNNER_TOKEN`, `SKILL_DAILY_RUN_LIMIT`, `APP_ENV` (`skill_sandbox.py`, `apps/skill_runner/main.py`, `skill_foundry_api.py`).
Proposed: `A30_SKILL_SIGNING_KEY` (private key material, secret, never in repo or logs), `A30_SKILL_SIGNING_KEY_ID`, `A30_SKILL_REQUIRE_SIGNATURE` (default off until the key exists), `A30_SKILL_SCANNERS` (list). Register in [env-names](../../03-contracts/env-names.md).

## Files it owns

Existing (edit allowed within this section): `apps/api/app/skill_versions.py`, `apps/api/app/skill_foundry_api.py`, `apps/worker/worker/skill_foundry.py`.
New (proposed): `apps/worker/worker/skill_scan.py`, `apps/api/app/skill_signing.py`, `apps/api/app/skill_evidence.py`, one migration, tests `tests/unit/test_skill_scan.py`, `tests/unit/test_skill_signing.py`, `tests/unit/test_skill_evidence.py`, `docs/SKILL_FOUNDRY_M6.md`.
Edit with a narrow diff only (these are shared): `apps/worker/worker/skill_sandbox.py` (the `run_static_security_checks` return value, additive keys only) and the `test_skill`, `publish_skill`, `execute_skill` handlers in `apps/api/app/main.py` (add calls into the new modules; this one file needs the lead's eye in review).

## Files it must not touch

`apps/skill_runner/main.py` auth logic, the isolation functions in `skill_sandbox.py` (`detect_isolation_backend`, `build_gvisor_command`, egress checks), `packages/providers/providers/tool_gateway.py`, `packages/policies/policies/__init__.py`, migrations `0001` to `0039`, `apps/api/app/deps.py`, `apps/api/app/envelope.py`, `apps/web/` and `apps/android/` (UI is separate), CI workflows (adding scanner jobs is the lead's), `openapi.yaml`, `render.yaml`, and `docs/blueprint/` outside this folder.

## Acceptance criteria

1. Every existing skill test still passes unchanged (`tests/unit/test_skill_*.py`, `test_create_skill_manifest.py`, `test_skills_limit.py`).
2. A skill cannot reach `published` without a passing `test` report that includes a scanners block, and an edit to the manifest after that returns it to `draft` (existing behavior, add a regression test with scanners present).
3. `GET /api/v1/skills/{id}/evidence` returns validation, scanners, dry-run and the last sandbox run for the requested version, readable by `skill:read`, and never returns another tenant's data.
4. A published version carries `manifest_sha256` and a signature; tampering with the stored manifest makes `execute` and `rollback` fail with `SIGNATURE_INVALID`.
5. With `A30_SKILL_REQUIRE_SIGNATURE` off, unsigned legacy versions still execute (no break for existing data).
6. Scanner high findings block `test` from reporting `passed`. Scanner crash or missing tool is reported as `ran: false`, not as a pass.
7. Approval remains a human action by `skill:approve`; no code path sets `approved` or `published` automatically. `approval_valid` is never read from a request body.
8. Rollback still refuses a version that fails today's validation (`rollback` code path) and now also one whose signature fails.
9. Audit events remain: `skill.activated`, `skill.published`, `skill.rolled_back`, `skill.executed`, `skill.draft_from_conversation`; add `skill.signed` and `skill.scan_completed` (`helpers.record_audit_event`).
10. The signing key never appears in logs, errors, audit metadata or test output.
11. Gate passes plus a live probe: draft from a real conversation, test, approve, publish, execute (read-only tool), roll back.

## Tests first

Write failing tests first for: scanner result shapes with a fake scanner runner (no network, no real bandit needed in unit tests); `evidence` route authz matrix (reader, writer, approver, other tenant) copying the style of `tests/unit/test_skill_lifecycle_gates_b6.py`; signature round trip and tamper test with a throwaway test key generated in the test (never committed); backward compatibility test that an unsigned version executes when signature is not required; migration test modeled on `tests/unit/test_migration_0037_agent_registry.py`; RLS cross-tenant test modeled on the 0025 policy.

## Risks

- Sandbox escape is the worst case. Keep the container boundary; scanners are advisory and miss things, so human approval stays (`docs/POST_V1_PLAN.md`, M6 Risks).
- Today a skill is a manifest of gateway tool steps, so bandit and semgrep have nothing to scan unless the design adds code artifacts. Decide this with the lead before building scan code; the honest default is `applicable: false`.
- Signing key storage on a free tier: the key is a secret env var on Render; losing it breaks verification of old versions. Document rotation with `key_id` per version.
- Semgrep OSS is LGPL-2.1 and cosign needs a binary in the image; both change the Docker build [UNVERIFIED size and free-tier impact].
- The free `gateway_mediated` adapter is weaker than gVisor and Firecracker; production needs the explicit ack env (`skill_sandbox.py`). Keep the report's `production_ready: false` honest.
- Quota and cost: scanners and test runs count against `SKILL_DAILY_RUN_LIMIT` only if executed as runs; decide and test it.
- Arabic UI strings for new messages must follow the owner string review process (`docs/AR_EN_PARITY.md`, `docs/OWNER_STRING_REVIEW_LIST_AR.md`); do not invent final Arabic wording.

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
