# Sandbox limits audit — `apps/worker/worker/sandbox_limits_audit.py`

Developer page for the F02 skill sandbox limits audit module. Base commit
`64bee44` (`aliwakkaf103-collab/My-workspace`).

## What it does

`sandbox_limits_audit.py` is a small, pure-Python audit module (no I/O, no
imports beyond `typing.Any`). Its module docstring says:

> F02 Skill sandbox limits audit: verify the hardened container command and
> manifest limits.

It provides two functions that take a value, check it against a fixed set of
ceilings, and return a list of finding strings. An empty list means "passed".

It does **not** run containers, enforce anything, or change any state. It only
reports. Nothing in the module writes to disk, the database, or the network,
and nothing in it reads any file, environment variable, or external service.

## Entry points

There is no CLI (`__main__` block), no HTTP endpoint, and no scheduled job in
this module. The only entry points are the two functions, called by importing
the module:

- `audit_command(cmd: list[str]) -> list[str]`
- `audit_manifest_limits(manifest: dict[str, Any]) -> list[str]`

## `audit_command(cmd)`

Checks a container run command (a list of strings, as produced by
`build_gvisor_command` in `apps/worker/worker/skill_sandbox.py`) against the
hardened gVisor profile:

| Check | Rule (from the code) |
| --- | --- |
| Required flags | Each of `REQUIRED_FLAGS` must be present: `--rm`, `--runtime=runsc`, `--network=none`, `--read-only`, `--cap-drop=ALL`, `--security-opt=no-new-privileges`, `--user=65534:65534`. Missing flag → `missing required flag <flag>`. |
| Forbidden options | `FORBIDDEN_FRAGMENTS` must not appear anywhere in the joined command: `--privileged`, `docker.sock`, `--network=host`, `--pid=host`, `--cap-add`, `--volume=/:`. Present → `forbidden option present: <fragment>`. |
| Memory ceiling | `--memory=` above `MAX_MEMORY_MB` (512) → `memory limit above audit ceiling`. |
| CPU ceiling | `--cpus=` above `MAX_CPUS` (2.0) → `cpu limit above audit ceiling`. |
| PID ceiling | `--pids-limit=` above `MAX_PIDS` (128) → `pids limit above audit ceiling`. |
| Writable volumes | Any `--volume=` argument not ending in `:ro` → `writable volume mount: <arg>`. |
| Missing resource limits | `--memory=`, `--cpus=`, `--pids-limit=` must each be present; absent → `missing resource limit <flag>`. |

Note: the memory comparison parses the value with
`int(arg.split("=")[1].rstrip("m"))`, so it expects the `--memory=<n>m` form
that `build_gvisor_command` produces.

## `audit_manifest_limits(manifest)`

Checks a skill manifest dict (the same shape `validate_skill_manifest` in
`skill_sandbox.py` validates) against the same ceilings:

- `execution_policy.max_memory_mb` above 512 → `execution_policy.max_memory_mb above ceiling` (default 128 if absent).
- `execution_policy.max_cpu` above 2.0 → `execution_policy.max_cpu above ceiling` (default 0.5 if absent).
- `timeout` must be within 1–120 seconds → otherwise `timeout must be within 1..120 seconds` (a missing or zero timeout fails this check).

## What calls it

**No production code calls it.** Every file in `apps/worker/worker/` was
checked at base `64bee44` (`agents.py`, `approval_timeout.py`,
`catalog_validation.py`, `cost_attribution.py`, `documents.py`,
`gateway_allowlist_review.py`, `heartbeat_feed.py`, `main.py`, `queue.py`,
`run_timeline.py`, `skill_foundry.py`, `skill_sandbox.py`, `soc_agent.py`,
`stale_recovery.py`, `sandbox_limits_audit.py` itself), plus
`apps/api/app/skill_foundry_api.py` and `apps/api/app/skill_versions.py`
(the API files that reference skills). None of them imports
`sandbox_limits_audit`, `audit_command`, or `audit_manifest_limits`.

The only caller found is the unit test
`tests/unit/test_sandbox_limits_audit_f02.py`, which imports both functions
(`from worker.sandbox_limits_audit import audit_command, audit_manifest_limits`)
and exercises them against `build_gvisor_command` from
`worker.skill_sandbox`:

- `test_shipped_command_passes` — the default command from
  `build_gvisor_command(image="img", workdir="/w")` audits clean (`[]`).
- `test_weakened_command_fails` — removing `--read-only` and adding
  `--privileged` plus `--volume=/data:/d` produces findings naming
  `--read-only`, `--privileged`, and a writable volume.
- `test_resource_ceiling` — `memory_mb=4096, cpus=8, pids_limit=1000`
  produces exactly 3 findings.
- `test_manifest_limits` — a manifest with `timeout: 30` and an empty
  `execution_policy` passes; `timeout: 999` with `max_memory_mb: 9999` and
  `max_cpu: 9` produces exactly 3 findings.

Whether any caller exists elsewhere in the repo outside the files listed
above is **not verified**.

## The command it audits — and what actually runs

The command under audit is built by `build_gvisor_command` in
`apps/worker/worker/skill_sandbox.py` (lines 115–142). With defaults
(`memory_mb=128`, `cpus=0.5`, `pids_limit=32`) it builds a hardened rootless
gVisor command: `docker run --rm --runtime=runsc --network=none --read-only
--cap-drop=ALL --security-opt=no-new-privileges --user=65534:65534` with
`--memory=128m --cpus=0.5 --pids-limit=32`, `--tmpfs=/tmp:rw,noexec,nosuid,size=16m`,
and `--volume=<workdir>:/workspace:ro`.

However, `build_gvisor_command` itself is **not called by any production code
checked**: inside `skill_sandbox.py` only its definition exists, and no other
file checked calls it. `SkillSandboxRunner.execute_skill` (same file) does not
invoke Docker or runsc at all — it runs skill steps through
`ProductionToolGateway.execute` in the host process. In production/staging it
raises `SkillSandboxUnavailableError` when no free execution adapter is
available, with the message that untrusted skill execution "remains disabled"
until "a real isolated execution adapter must be implemented". So the audit
currently guards a command builder that is only exercised by its test, not a
live execution path.

Related, but separate, enforcement that **is** live in code:
`validate_skill_manifest` in `skill_sandbox.py` re-checks the same manifest
rules (timeout 1–120s, `allow_host_fs` / `allow_docker_socket` must not be
true) and is called by `SkillSandboxRunner.execute_skill`,
`skill_foundry.py` (via import), `apps/api/app/skill_foundry_api.py`
(lines 516–522), and `apps/api/app/skill_versions.py` (lines 88, 182).
That function does **not** call `audit_manifest_limits` and does not check the
memory/CPU ceilings — the audit's ceilings are only checked by the test.

## Reads and writes

- Reads: none. Both functions operate only on the argument passed in.
- Writes: none. Both functions return a list of strings and change nothing.
- Configuration: none. The ceilings are module-level constants
  (`MAX_MEMORY_MB = 512`, `MAX_CPUS = 2.0`, `MAX_PIDS = 128`), not
  environment variables or settings.

## Is it active in production?

No — as far as the code checked shows. The audit module has no production
caller, and `render.yaml` at the platform root defines **no worker service
at all**: its services are the static web site (`AI-Platform`), the API
(`a30-ai-platform-api`, Docker), the Redis key-value store
(`a30-ai-platform-redis`), and the Postgres database (`a30-ai-platform-db`).
So the worker — and therefore this audit module — is not deployed by
`render.yaml`. Whether the worker runs anywhere else (another host, a
workflow, a manual run) is **not verified**. The test suite is the only place
the audit is known to run.

## Review notes (2026-12-05)

- The audit is test-only in practice: its only caller is
  `tests/unit/test_sandbox_limits_audit_f02.py`. If the lead intends it as a
  production gate, it needs to be wired into a caller — e.g. called from
  `SkillSandboxRunner` before execution, or from `validate_skill_manifest` —
  because today nothing invokes it outside tests.
- The ceilings it enforces (512 MB, 2.0 CPUs, 128 PIDs) are stricter than the
  defaults `build_gvisor_command` uses (128 MB, 0.5 CPUs, 32 PIDs), so the
  default command passes with headroom; a manifest may request up to the
  ceiling without tripping the audit.
- `audit_manifest_limits` and `validate_skill_manifest` overlap on the
  1–120s timeout rule but are not connected: a manifest can pass validation
  while exceeding the audit's memory/CPU ceilings, and vice versa the audit
  does not check `allow_host_fs`, `allow_docker_socket`, permissions, or
  `allowed_tools`.
- `audit_command` does not verify the `--tmpfs` flags or the image name, and
  its `--volume=/:` forbidden fragment only catches a root mount written
  exactly that way; other host paths mounted read-only are allowed by design
  (`--volume=<workdir>:/workspace:ro` is the intended form).
- The `render.yaml` check found no worker service; if the worker is meant to
  run in production, that deployment gap is a separate open item for the lead.
