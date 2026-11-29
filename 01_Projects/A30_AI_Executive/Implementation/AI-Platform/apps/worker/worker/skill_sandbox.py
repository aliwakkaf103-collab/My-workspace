from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from domain import AutonomyLevel
from providers.tool_gateway import ProductionToolGateway

REQUIRED_MANIFEST_KEYS = {
    "skill_id",
    "name",
    "version",
    "description",
    "inputs",
    "outputs",
    "permissions",
    "allowed_tools",
    "model_policy",
    "budget_limits",
    "timeout",
    "execution_policy",
}

FORBIDDEN_PERMISSIONS = {
    "root",
    "host_fs",
    "docker_socket",
    "raw_db",
    "raw_redis",
    "raw_secrets",
    "shell_exec",
    "network_unrestricted",
}

HOST_FORBIDDEN_PATHS = ("/etc/", "/var/run/docker.sock", "/proc/", "/sys/", "/root/")


class SkillManifestError(ValueError):
    pass


class SkillSandboxViolation(PermissionError):
    pass


class SkillSandboxUnavailableError(RuntimeError):
    """Raised in staging/production when no verified OS/MicroVM isolation runtime (gVisor/Firecracker) is available."""


def detect_isolation_backend() -> str:
    """Detect an operational isolation runtime; environment hints are never trusted."""
    runsc = shutil.which("runsc")
    docker = shutil.which("docker")
    if runsc and docker:
        try:
            result = subprocess.run(
                [docker, "info", "--format", "{{json .Runtimes}}"],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            if result.returncode == 0:
                runtimes = json.loads(result.stdout or "{}")
                if isinstance(runtimes, dict) and "runsc" in runtimes:
                    return "gvisor"
        except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
            pass

    firecracker = shutil.which("firecracker")
    kvm_device = Path("/dev/kvm")
    if firecracker and kvm_device.exists() and os.access(kvm_device, os.R_OK | os.W_OK):
        return "firecracker"
    return "none"


def build_gvisor_command(
    *,
    image: str,
    workdir: str,
    memory_mb: int = 128,
    cpus: float = 0.5,
    pids_limit: int = 32,
) -> list[str]:
    """Build hardened rootless gVisor (runsc) ephemeral container command."""
    return [
        "docker",
        "run",
        "--rm",
        "--runtime=runsc",
        "--network=none",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--user=65534:65534",
        f"--memory={memory_mb}m",
        f"--cpus={cpus}",
        f"--pids-limit={pids_limit}",
        "--tmpfs=/tmp:rw,noexec,nosuid,size=16m",
        f"--volume={workdir}:/workspace:ro",
        image,
    ]


def validate_skill_manifest(manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if not isinstance(manifest, dict):
        return ["Manifest must be a JSON object"]

    missing = sorted(REQUIRED_MANIFEST_KEYS - set(manifest.keys()))
    if missing:
        errors.append(f"Missing required manifest keys: {', '.join(missing)}")

    perms = manifest.get("permissions", [])
    if not isinstance(perms, list):
        errors.append("permissions must be a list")
    else:
        bad_perms = [p for p in perms if str(p).lower() in FORBIDDEN_PERMISSIONS]
        if bad_perms:
            errors.append(f"Forbidden permissions requested: {', '.join(bad_perms)}")

    gw = ProductionToolGateway()
    registered_tools = {t["name"] for t in gw.list_tools()}
    allowed_tools = manifest.get("allowed_tools", [])
    if not isinstance(allowed_tools, list):
        errors.append("allowed_tools must be a list")
    else:
        unregistered = [t for t in allowed_tools if t not in registered_tools]
        if unregistered:
            errors.append(f"Unregistered or forbidden tools in allowed_tools: {', '.join(unregistered)}")

    timeout = manifest.get("timeout", 0)
    if not isinstance(timeout, (int, float)) or timeout <= 0 or timeout > 120:
        errors.append("timeout must be between 1 and 120 seconds")

    exec_policy = manifest.get("execution_policy", {})
    if not isinstance(exec_policy, dict):
        errors.append("execution_policy must be an object")
    else:
        if exec_policy.get("allow_host_fs") is True:
            errors.append("execution_policy.allow_host_fs cannot be true")
        if exec_policy.get("allow_docker_socket") is True:
            errors.append("execution_policy.allow_docker_socket cannot be true")

    return errors


@dataclass(frozen=True)
class SandboxExecutionResult:
    ok: bool
    output: dict[str, Any]
    duration_ms: int
    sandbox_runtime: str
    error: str | None = None


class SkillSandboxRunner:
    """
    Hardened Skill Sandbox Runner (P7.1):
    - Production/Staging FAIL-CLOSED: refuses untrusted skill execution if gVisor (runsc) or Firecracker is unavailable.
    - All tool invocations are strictly mediated through ProductionToolGateway.
    """

    def __init__(self, tool_gateway: ProductionToolGateway | None = None) -> None:
        self.tool_gateway = tool_gateway or ProductionToolGateway()

    def run_static_security_checks(self, manifest: dict[str, Any]) -> dict[str, Any]:
        errors = validate_skill_manifest(manifest)
        backend = detect_isolation_backend()
        return {
            "passed": len(errors) == 0,
            "errors": errors,
            "isolation_backend": backend,
            "runtime_available": backend in {"gvisor", "firecracker"},
            "execution_adapter_ready": False,
            "production_ready": False,
            "isolation_profile": {
                "rootless": True,
                "network_default_deny": True,
                "host_fs_mounted": False,
                "docker_socket_mounted": False,
                "max_memory_mb": int(manifest.get("execution_policy", {}).get("max_memory_mb", 128)),
                "max_cpu": float(manifest.get("execution_policy", {}).get("max_cpu", 0.5)),
                "pids_limit": 32,
            },
        }

    def execute_skill(
        self,
        *,
        tenant_id: str,
        manifest: dict[str, Any],
        inputs: dict[str, Any],
        approval_valid: bool = False,
    ) -> SandboxExecutionResult:
        t0 = time.monotonic()
        app_env = os.getenv("APP_ENV", "development").lower()
        backend = detect_isolation_backend()

        if app_env in {"production", "staging"}:
            if backend != "gvisor":
                raise SkillSandboxUnavailableError(
                    f"Untrusted skill execution is blocked because the detected '{backend}' backend has no verified execution adapter."
                )
            raise SkillSandboxUnavailableError(
                "Untrusted skill execution remains disabled: the current runner performs tool calls in the host process after a gVisor preflight. A real isolated execution adapter must be implemented before production enablement."
            )

        errors = validate_skill_manifest(manifest)
        if errors:
            return SandboxExecutionResult(
                ok=False,
                output={},
                duration_ms=int((time.monotonic() - t0) * 1000),
                sandbox_runtime=backend,
                error="; ".join(errors),
            )

        serialized_in = json.dumps(inputs, ensure_ascii=False)
        for bad_path in HOST_FORBIDDEN_PATHS:
            if bad_path in serialized_in:
                raise SkillSandboxViolation(f"Host filesystem path '{bad_path}' is forbidden in sandbox")

        exec_policy = manifest.get("execution_policy", {})
        egress_allowlist = set(exec_policy.get("egress_allowlist", []))
        requested_url = str(inputs.get("target_url", ""))
        if requested_url:
            host = urlparse(requested_url).hostname or ""
            if host not in egress_allowlist:
                raise SkillSandboxViolation(f"Network egress to '{host}' denied (not in egress_allowlist)")

        allowed_tools = set(manifest.get("allowed_tools", []))
        budget_max = float(manifest.get("budget_limits", {}).get("max_cost_usd", 0.5))

        with tempfile.TemporaryDirectory(prefix=f"a30_sbx_{tenant_id[:8]}_") as tmp_dir:
            steps = exec_policy.get("steps", [])
            if not steps:
                steps = [{"tool": next(iter(allowed_tools), "knowledge_search"), "payload": {"query": str(inputs.get("query", manifest["name"]))}}]

            step_outputs: list[dict[str, Any]] = []
            for step in steps:
                tool_name = str(step.get("tool", ""))
                payload = dict(step.get("payload", {}))
                if not payload and "query" in inputs:
                    payload = {"query": str(inputs["query"])}

                outcome = self.tool_gateway.execute(
                    tool_name,
                    payload,
                    tenant_id=tenant_id,
                    allowed_tools=allowed_tools,
                    autonomy_level=AutonomyLevel.L3_LIMITED,
                    remaining_budget_usd=budget_max,
                    approval_valid=approval_valid,
                )
                if not outcome.ok:
                    return SandboxExecutionResult(
                        ok=False,
                        output={"completed_steps": step_outputs},
                        duration_ms=int((time.monotonic() - t0) * 1000),
                        sandbox_runtime=f"{backend}-mediated",
                        error=outcome.error,
                    )
                step_outputs.append({"tool": tool_name, "output": outcome.output})

            (Path(tmp_dir) / "run.json").write_text(json.dumps({"steps": len(step_outputs)}), encoding="utf-8")

        return SandboxExecutionResult(
            ok=True,
            output={"results": step_outputs, "sandbox_cleaned": True, "isolation_backend": backend},
            duration_ms=int((time.monotonic() - t0) * 1000),
            sandbox_runtime=f"{backend}-mediated",
        )
