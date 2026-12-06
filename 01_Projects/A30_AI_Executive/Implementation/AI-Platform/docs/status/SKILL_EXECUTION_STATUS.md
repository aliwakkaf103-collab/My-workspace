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
  host-executed tool calls. Source: ``../../../../../../03_Archive/A30_AI_Executive/docs-history/P9.2_PRODUCTION_BLOCKERS_AND_PATCHES.md`:18`.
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
