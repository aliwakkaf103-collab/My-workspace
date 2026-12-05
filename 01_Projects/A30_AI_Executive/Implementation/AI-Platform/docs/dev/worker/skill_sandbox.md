# Skill sandbox — `apps/worker/worker/skill_sandbox.py`

Developer page for the skill-sandbox module. Base commit `64bee44`
(`aliwakkaf103-collab/My-workspace`). All claims below were checked against
the source file (393 lines) and the caller files named in
[Sources](#sources); anything not read is marked **not verified**.

## What it does

`skill_sandbox.py` is the gatekeeper for running untrusted skill manifests.
It does three things:

1. **Validates a skill manifest** — checks its shape, permissions, tools,
   timeout, execution policy and budget before anything runs
   (`validate_skill_manifest()`).
2. **Detects whether a real isolation runtime exists** on the host
   (`detect_isolation_backend()`), and refuses to run untrusted skills in
   staging/production when none is available (fail closed).
3. **Runs a skill's steps through the tool gateway** — each declared step is
   executed as a mediated `ProductionToolGateway.execute()` call, never as
   direct code execution (`SkillSandboxRunner.execute_skill()`).

Important: the module does **not** actually execute a skill inside an
isolated container today. `execute_skill()` runs the tool calls in the host
process after a gVisor preflight, and in production/staging it raises
`SkillSandboxUnavailableError` unless a verified execution adapter is
configured (see [Production status](#production-status)). The hardened
gVisor container command builder (`build_gvisor_command()`) exists but is
**not called anywhere** in this module or in any caller file checked —
it is dead code until a real isolated execution adapter is wired in.

## Entry points

| Function / method | What it does |
| --- | --- |
| `validate_skill_manifest(manifest)` | Returns a list of error strings (empty = valid). Checks the 13 `REQUIRED_MANIFEST_KEYS` (`skill_id`, `name`, `version`, `description`, `inputs`, `outputs`, `permissions`, `allowed_tools`, `model_policy`, `budget_limits`, `timeout`, `execution_policy`); rejects any permission in `FORBIDDEN_PERMISSIONS` (`root`, `host_fs`, `docker_socket`, `raw_db`, `raw_redis`, `raw_secrets`, `shell_exec`, `network_unrestricted`); rejects `allowed_tools` entries not registered in `ProductionToolGateway.list_tools()`; requires `timeout` in 1–120 seconds; rejects `execution_policy.allow_host_fs` / `allow_docker_socket` set to `true`; requires `egress_allowlist` to be a list of hostnames and `steps` to be a list; requires `budget_limits.max_cost_usd` to be a non-negative number. |
| `selected_free_adapter()` | Returns the opt-in free adapter name (`"gateway_mediated"`) or `None`. Reads `SKILL_EXEC_ADAPTER`; anything other than `gateway_mediated` / `none` / `off` / `disabled` raises `SkillSandboxUnavailableError`. In production/staging it additionally requires `SKILL_EXEC_ACK_WEAKER_ISOLATION=1`, otherwise it raises. |
| `detect_isolation_backend()` | Returns `"gvisor"` (both `runsc` and `docker` found and `docker info` lists a `runsc` runtime), `"firecracker"` (`firecracker` binary plus readable/writable `/dev/kvm`), or `"none"`. Environment hints are never trusted — it probes the host. |
| `build_gvisor_command(*, image, workdir, memory_mb=128, cpus=0.5, pids_limit=32)` | Builds a hardened rootless `docker run --runtime=runsc` command (`--rm`, `--network=none`, `--read-only`, `--cap-drop=ALL`, `--security-opt=no-new-privileges`, `--user=65534:65534`, `--tmpfs=/tmp:rw,noexec,nosuid,size=16m`, workdir mounted read-only at `/workspace`). Defined but not called anywhere checked. |
| `SkillSandboxRunner.__init__(tool_gateway=None)` | Takes an optional `ProductionToolGateway`; creates one by default. |
| `SkillSandboxRunner.run_static_security_checks(manifest)` | Returns a dict with `passed`, `errors` (from `validate_skill_manifest()`), `isolation_backend`, `runtime_available`, `execution_adapter_ready`, `free_adapter`, `production_ready` (always `False`), and an `isolation_profile` (rootless, network default-deny, no host FS, no Docker socket, `max_memory_mb` / `max_cpu` from the manifest, `pids_limit` 32). |
| `SkillSandboxRunner.execute_skill(*, tenant_id, manifest, inputs, approval_valid=False)` | Runs the skill and returns a `SandboxExecutionResult` (`ok`, `output`, `duration_ms`, `sandbox_runtime`, `error`). See [Execution flow](#execution-flow). |
| `SandboxExecutionResult` | Frozen dataclass: `ok`, `output`, `duration_ms`, `sandbox_runtime`, `error=None`. |
| `SkillManifestError`, `SkillSandboxViolation`, `SkillSandboxUnavailableError` | Error types: bad manifest (`ValueError`), a policy violation such as oversize input or denied egress (`PermissionError`), and no usable isolation runtime (`RuntimeError`). |

Hard caps enforced by `execute_skill()` when the free adapter is on:
`MAX_STEPS_HARD_CAP = 10` steps, `MAX_PAYLOAD_BYTES = 16 KiB` per step,
`MAX_INPUT_BYTES = 64 KiB`, `MAX_OUTPUT_BYTES = 256 KiB`.

## Execution flow (`execute_skill()`)

1. Detect the backend with `detect_isolation_backend()` and resolve the free
   adapter with `selected_free_adapter()`.
2. **Production/staging fail-closed gate:** with no free adapter, if the
   backend is not `gvisor` it raises `SkillSandboxUnavailableError`
   ("blocked because the detected backend has no verified execution
   adapter"); even with `gvisor` it raises, because "the current runner
   performs tool calls in the host process after a gVisor preflight" and "a
   real isolated execution adapter must be implemented before production
   enablement".
3. Validate the manifest with `validate_skill_manifest()`; on errors return
   `ok=False` with the joined error string (no exception).
4. Reject inputs that exceed `MAX_INPUT_BYTES` or contain a path in
   `HOST_FORBIDDEN_PATHS` (`/etc/`, `/var/run/docker.sock`, `/proc/`,
   `/sys/`, `/root/`).
5. Enforce network egress: a `target_url` in the inputs (or in a step
   payload) whose host is not in `execution_policy.egress_allowlist` raises
   `SkillSandboxViolation`.
6. With the free (`gateway_mediated`) adapter, enforce the step/payload
   caps and allow **only read-only tools** — any wanted tool whose gateway
   metadata has `side_effect` other than `False` raises
   `SkillSandboxViolation`. (The code comment notes deadlines are not
   propagated into gateway calls and a timed-out thread keeps running, so a
   side-effect tool could still complete after the caller saw a timeout.)
7. Run the steps: if the manifest declares no steps, a single default step
   runs the first allowed tool (or `knowledge_search`) with
   `inputs["query"]` or the manifest name. Each step calls
   `self.tool_gateway.execute(tool_name, payload, tenant_id=...,
   allowed_tools=..., autonomy_level=AutonomyLevel.L3_LIMITED,
   remaining_budget_usd=..., approval_valid=...)`. A failed step stops the
   run; a step past the deadline returns `"Skill execution timed out"`.
8. With the free adapter the run happens on a daemon thread
   (`a30-skill-exec`) joined until the deadline; a live thread after the
   join is reported as a timeout. Steps run inside a
   `tempfile.TemporaryDirectory` (`a30_sbx_<tenant-8>_`) and a `run.json`
   containing only `{"steps": N}` is written there, then the directory is
   removed. Success returns `output={"results": [...],
   "sandbox_cleaned": True, "isolation_backend": ..., "execution_adapter":
   ...}` with `sandbox_runtime` `"gateway-mediated-free"` (free adapter) or
   `"<backend>-mediated"`.

## What calls it

| Caller | How it uses the module |
| --- | --- |
| `apps/worker/worker/skill_foundry.py` | Imports `validate_skill_manifest()` only. `draft_skill()` builds a draft manifest (read-only safe tools `knowledge_search`, `document_reader`, `calculator`, `approval_status = "draft"`) and validates it; `coded_errors()` maps its messages to stable codes for the UI; `dry_run_plan()` validates the manifest to build a plan (never executes a tool). |
| `apps/api/app/skill_foundry_api.py` | Imports `validate_skill_manifest()` (line 516, fallback path of the draft-from-conversation flow) and registers the `/api/v1/skills` routes. Nothing here executes a skill. |
| `apps/api/app/skill_versions.py` | Imports `_free_adapter_ready` and `validate_skill_manifest()`; the version dry-run endpoint calls `dry_run_plan(..., adapter_ready=_free_adapter_ready())`. Registered on the API app (`apps/api/app/main.py`, `register_skill_versions(app)`). |
| `apps/skill_runner/main.py` | The only caller of `SkillSandboxRunner.execute_skill()` and `detect_isolation_backend()`. FastAPI app "A30 Isolated Skill Runner": `GET /health` returns `{"status": "ok", "isolation_backend": ...}`; `POST /execute` requires an `X-Runner-Token` header matching `SKILL_RUNNER_TOKEN` (`_require_runner_token()`; missing token in staging/production returns 503 "Skill runner is not configured"), then runs `SkillSandboxRunner().execute_skill()` and maps `SkillSandboxUnavailableError` to 503 and `SkillSandboxViolation` to 403. |
| `apps/worker/worker/sandbox_limits_audit.py` | Does **not** import this module. It only audits a command list against the expected flags (`audit_command()`) and manifest limits (`audit_manifest_limits()`); whether any caller invokes it was **not verified**. |
| `apps/worker/worker/main.py` | Does **not** reference this module (checked by grep). The worker service itself never runs skills. |

No other caller was found among the files checked. A full-repo code
search was **not verified** (the GitHub code-search API needs
authentication, which this task does not use), so other importers may exist
outside the files listed in [Sources](#sources).

## What it reads and writes

**Reads**

- Environment: `SKILL_EXEC_ADAPTER`, `SKILL_EXEC_ACK_WEAKER_ISOLATION`,
  `APP_ENV` (default `development`).
- The host: `runsc` / `docker` binaries and `docker info` output,
  `firecracker` binary and `/dev/kvm` (`detect_isolation_backend()`).
- The skill manifest and inputs passed in by the caller.
- The registered tool list via `ProductionToolGateway.list_tools()` (used
  by `validate_skill_manifest()` to check `allowed_tools`, and by
  `execute_skill()` for the read-only filter).

**Writes**

- Tool calls only, through `ProductionToolGateway.execute()` — the module
  itself performs no direct database, file or network writes. (What a tool
  does downstream is the tool's business, not this module's; **not
  verified** here.)
- One temporary file, `run.json` (`{"steps": N}`), inside a temporary
  directory that is deleted when the run ends.
- No persistent state: no database rows, no config files, no logs of its own.

## Production status

**Not active in production.**

- `render.yaml` (platform root) defines no skill-runner service and no
  `SKILL_EXEC_*` variable: the deployed services are the static web app,
  the `a30-ai-platform-api` Docker service (`APP_ENV: production`), Redis
  and Postgres. There is no worker service in `render.yaml` either.
- A `skill_runner` service does exist in the Docker Compose files
  (`infra/containers/docker-compose.yml` and `docker-compose.prod.yml`,
  `Dockerfile.skill_runner`, uvicorn on port 8090, `USER 65534:65534`).
  The prod compose file sets `runtime: runsc` and `APP_ENV: production`,
  but sets **neither** `SKILL_EXEC_ADAPTER` **nor**
  `SKILL_RUNNER_TOKEN`. With those unset, `selected_free_adapter()`
  returns `None` and `execute_skill()` raises
  `SkillSandboxUnavailableError` in production, and `POST /execute`
  returns 503 ("Skill runner is not configured"). So even the Compose
  deployment fails closed; execution is disabled until an operator
  explicitly opts in.
- `run_static_security_checks()` hard-codes `"production_ready": False`.
- The API-side foundry surface **is** live in the sense that the routes are
  registered (`apps/api/app/main.py` calls `register_skill_foundry(app)`
  and `register_skill_versions(app)`), but those endpoints only draft,
  validate and dry-run manifests — they never execute a skill. Whether the
  deployed API actually serves them was **not verified** (no live probe in
  this task).

## Review notes (2026-12-05)

- `build_gvisor_command()` is defined but never called in this module or
  any caller file checked; the gVisor hardening it describes is not
  exercised by `execute_skill()`. If the lead intends the gVisor path to be
  real, an execution adapter that calls it still has to be implemented —
  the module itself says so in its production error message.
- The free adapter's read-only restriction exists because timeouts are not
  propagated into gateway calls (in-code comment in `execute_skill()`); a
  timed-out thread keeps running, so a side-effect tool could complete
  after the caller saw a timeout. That is the stated reason the free
  adapter is read-only-only.
- `sandbox_limits_audit.py` duplicates the limits (`MAX_MEMORY_MB = 512`,
  `MAX_CPUS = 2.0`, `MAX_PIDS = 128`) and the required gVisor flags, but
  no caller of `audit_command()` / `audit_manifest_limits()` was found
  among the files checked — **not verified** whether it is wired into any
  CI or runtime check.
- The manifest default in `execute_skill()` falls back to the first allowed
  tool, or `knowledge_search` when none is declared, with
  `inputs["query"]` or the manifest name as the query.

## Sources

Base commit `64bee44`, repo `aliwakkaf103-collab/My-workspace`, platform
root `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`. Files
fetched raw from that commit and read in full or in the cited ranges:

- `apps/worker/worker/skill_sandbox.py` (393 lines, read in full) —
  `REQUIRED_MANIFEST_KEYS`, `FORBIDDEN_PERMISSIONS`,
  `HOST_FORBIDDEN_PATHS`, `selected_free_adapter()`,
  `detect_isolation_backend()`, `build_gvisor_command()`,
  `validate_skill_manifest()`, `SandboxExecutionResult`,
  `SkillSandboxRunner.run_static_security_checks()`,
  `SkillSandboxRunner.execute_skill()`, `MAX_STEPS_HARD_CAP`,
  `MAX_PAYLOAD_BYTES`, `MAX_INPUT_BYTES`, `MAX_OUTPUT_BYTES`.
- `apps/skill_runner/main.py` (78 lines, read in full) — `health()`,
  `_require_runner_token()`, `execute()` (`POST /execute`).
- `apps/worker/worker/skill_foundry.py` (164 lines, read lines 1–110) —
  `draft_skill()`, `coded_errors()`, `dry_run_plan()`.
- `apps/api/app/skill_foundry_api.py` (546 lines; grep + lines 495–546) —
  `validate_skill_manifest()` use at line 516.
- `apps/api/app/skill_versions.py` (203 lines; lines 1–60 and grep) —
  `_free_adapter_ready` use at line 109.
- `apps/api/app/main.py` (grep) — `register_skill_foundry(app)` (line 252),
  `register_skill_versions(app)` (line 5188).
- `apps/worker/worker/main.py` (1,053 lines; grep) — no reference to this
  module.
- `apps/worker/worker/sandbox_limits_audit.py` (50 lines, read in full) —
  `audit_command()`, `audit_manifest_limits()`.
- `render.yaml` (123 lines, read in full) — no skill-runner service, no
  `SKILL_EXEC_*` variables.
- `infra/containers/Dockerfile.skill_runner` (read in full),
  `infra/containers/docker-compose.yml` (skill_runner section, lines
  65–100) and `infra/containers/docker-compose.prod.yml` (skill_runner
  section, lines 180–215) — service exists in Compose, no
  `SKILL_EXEC_ADAPTER` / `SKILL_RUNNER_TOKEN` set.
- Directory listings via the GitHub trees API for
  `apps/worker/worker/` (15 files) and `apps/` (470 files) at base
  `64bee44`.

**Not verified:** a full-repo search for other importers of
`skill_sandbox` (GitHub code search needs authentication); whether
`sandbox_limits_audit.py` is called from anywhere outside the files
checked; whether the deployed API serves the `/api/v1/skills` routes;
whether the Compose `preflight` service (a `depends_on` of the prod
skill_runner) actually verifies a `runsc` runtime.
