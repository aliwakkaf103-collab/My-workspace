# Skill execution status

Status date: 2026-12-05. Skill execution is switched off in production. The
skill system around it — drafting, review, approval, publishing — exists.
Running a skill does not.

## What is off

- In production and staging, `execute_skill` refuses every run unless the
  opt-in free adapter is enabled (`apps/worker/worker/skill_sandbox.py`,
  `SkillSandboxRunner.execute_skill`, `skill_sandbox.py:247-267`). With no adapter set, it raises
  `SkillSandboxUnavailableError` (`skill_sandbox.py:260-267`), and the API route turns that into HTTP 503
  (`apps/api/app/main.py:5102-5140`, mapping at `:5132-5133`).
- The opt-in adapter is `SKILL_EXEC_ADAPTER=gateway_mediated`, and in
  production/staging it also requires `SKILL_EXEC_ACK_WEAKER_ISOLATION=1`,
  the operator's acknowledgement that it is weaker than gVisor/Firecracker
  (`apps/worker/worker/skill_sandbox.py:69-86`). Neither variable is set in
  `render.yaml`, so production runs with execution off.
- Even when gVisor is detected, production execution stays off with no adapter
  set: the runner raises "A real isolated execution adapter must be implemented before
  production enablement" (`apps/worker/worker/skill_sandbox.py:265-266`, in
  `SkillSandboxRunner.execute_skill`). A gVisor preflight is not treated as isolation of
  host-executed tool calls. Source: `docs/P9.2_PRODUCTION_BLOCKERS_AND_PATCHES.md:18`.
- The project status page states it plainly:
  "Skill execution, monitors and any unattended model work are switched off
  in production" (`docs/PROJECT_STATUS.md:7`).
- The web app tells the user the same: the `sfAdapterOff` string says
  "Skill execution is disabled on this server, so a real run would be
  refused for now" (`apps/web/src/i18n/translations.ts`, key `sfAdapterOff`).

## What exists

- The full skill lifecycle, short of running:
  - Propose a skill: `POST /api/v1/skills` (`apps/api/app/main.py:4343`).
  - Approve and activate: `POST /api/v1/skills/{skill_id}/activate`
    (`apps/api/app/main.py:4369`).
  - Update or disable: `PATCH /api/v1/skills/{skill_id}`
    (`apps/api/app/main.py:4968`); disable/delete:
    `DELETE /api/v1/skills/{skill_id}` (`apps/api/app/main.py:5009`).
  - Versions: `GET /api/v1/skills/{skill_id}/versions`
    (`apps/api/app/main.py:5033`).
  - Static security check and sandbox test:
    `POST /api/v1/skills/{skill_id}/test` (`apps/api/app/main.py:5050`) —
    this runs `run_static_security_checks` only; it does not execute the
    skill.
  - Publish a tested/approved skill: `POST /api/v1/skills/{skill_id}/publish`
    (`apps/api/app/main.py:5073`).
  - Run history: `GET /api/v1/skills/{skill_id}/runs`
    (`apps/api/app/main.py:5174`) — empty in production while execution is off.
- The skill foundry for drafting templates from text
  (`apps/api/app/skill_foundry_api.py`, `run_template_text`, `:198`): drafting and
  testing a template's wording, not executing a skill.
- The sandbox machinery, ready but not wired to a real isolated runtime:
  - `apps/worker/worker/skill_sandbox.py` — manifest validation
    (`validate_skill_manifest`), gVisor command builder
    (`build_gvisor_command`), isolation-backend detection
    (`detect_isolation_backend`, `skill_sandbox.py:88-112`: gVisor via `runsc` + Docker,
    Firecracker via the `firecracker` binary + a readable/writable `/dev/kvm`), and the
    runner (`SkillSandboxRunner`, `skill_sandbox.py:215`).
  - `packages/providers/providers/tool_gateway.py` — `ProductionToolGateway.execute`
    (`tool_gateway.py:209`): every tool call from a skill goes through it with tenant
    and agent scoping (tenant allowlist, approval gate for side-effect tools).
  - `apps/worker/worker/sandbox_limits_audit.py` — audit of the sandbox limits
    (`audit_command`, `audit_manifest_limits`).

## What does NOT exist

- No real isolated execution adapter. The only working execution path is
  the opt-in `gateway_mediated` free adapter, which runs tool calls in the
  host process through the gateway — not inside gVisor or Firecracker.
- The free adapter is read-only: it refuses any skill whose steps (or
  allowed tools, when no steps are declared) include a tool the gateway does
  not mark `side_effect=False` (`docs/SANDBOX_AND_OAUTH.md`, Known
  limitations).
- Skill timeout is not a hard kill: a skill thread that exceeds its timeout
  returns a timeout result, but the thread keeps running as a daemon, and a
  side-effecting step can still complete after the caller saw the timeout
  (`docs/SANDBOX_AND_OAUTH.md`, Known limitations).
- Direct skill execution has no approval linkage yet: the route comment says
  it "always runs unapproved (side-effect tools return requires_approval)"
  (`apps/api/app/main.py:5123-5126`). This matters only if execution is ever
  enabled; today nothing runs at all.

## What this means for users

- A published skill cannot be run from the app in production. The execute
  route exists (`POST /api/v1/skills/{skill_id}/execute`) but answers 503
  while the adapter is off.
- Drafting, reviewing, approving, and publishing skills all work; only the
  run step is blocked.

## Review notes (2026-12-05)

- Whether the `gateway_mediated` adapter should ever be enabled in
  production is an owner/lead decision: it is weaker isolation by design,
  read-only, and its timeouts are best-effort. This page does not recommend
  enabling it.
- `docs/SANDBOX_AND_OAUTH.md` section 1 still describes the gVisor/Firecracker
  container as the recommended production setup without saying the code
  refuses to use it today; that gap is already flagged in that file's own
  review notes.

- Claim-by-claim check (2026-12-05, task 422, base `64bee44`): every claim
  above was checked against the code at the base commit and verified, with
  two corrections and added citations (see below). Sources:
  `apps/worker/worker/skill_sandbox.py` (`selected_free_adapter` `:69-86`,
  `detect_isolation_backend` `:88-112`, `build_gvisor_command` `:115`,
  `validate_skill_manifest` `:143`, `SkillSandboxRunner.execute_skill`
  `:247-267`, daemon timeout thread `:368-371`), `apps/api/app/main.py`
  (skill routes `:4343`, `:4369`, `:4968`, `:5009`, `:5033`, `:5050`, `:5073`,
  `:5102`, `:5174`; 503 mapping `:5132-5133`; approval comment `:5123-5126`),
  `render.yaml` (`APP_ENV=production`, no `SKILL_EXEC_*` vars),
  `docs/PROJECT_STATUS.md:7`, `apps/web/src/i18n/translations.ts:1849`
  (`sfAdapterOff`), `docs/P9.2_PRODUCTION_BLOCKERS_AND_PATCHES.md:18`,
  `apps/api/app/skill_foundry_api.py:198` (`run_template_text`),
  `packages/providers/providers/tool_gateway.py:209` (`execute`),
  `apps/worker/worker/sandbox_limits_audit.py`, `docs/SANDBOX_AND_OAUTH.md`
  (Known limitations). `apps/worker/worker/skill_foundry.py` (`draft_skill`)
  also confirms drafts start read-only with `approval_status = draft`.
- Changed: (a) the no-approval-linkage route comment citation was
  `main.py:5125-5128`; the comment is at `:5123-5126` — fixed. (b) Firecracker
  detection was described as "via `/dev/kvm`" only; `detect_isolation_backend`
  also requires the `firecracker` binary — fixed. (c) Added the qualifier
  "with no adapter set" to the gVisor bullet and precise line citations
  throughout; no correct claim's meaning was changed.
- Not live-tested: the lifecycle routes (propose/activate/update/delete/
  versions/test/publish/runs) were verified to exist in `main.py` at the cited
  lines and to call only the stated code paths; no live server run was made,
  so "drafting, reviewing, approving, and publishing all work" is a
  code-reading claim, not a probed one.
