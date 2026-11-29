from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

ROOT_DIR = Path(__file__).resolve().parents[2]
for pkg in ("apps/api", "apps/worker", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    p = str(ROOT_DIR / pkg)
    if p not in sys.path:
        sys.path.insert(0, p)

from worker.skill_sandbox import (  # noqa: E402
    SkillSandboxRunner,
    SkillSandboxUnavailableError,
    SkillSandboxViolation,
    detect_isolation_backend,
)

app = FastAPI(title="A30 Isolated Skill Runner", version="2.0.0")


class RunnerExecuteRequest(BaseModel):
    tenant_id: str = Field(min_length=1)
    manifest: dict[str, Any]
    inputs: dict[str, Any] = Field(default_factory=dict)
    approval_valid: bool = False


@app.get("/health")
def health() -> dict[str, str]:
    backend = detect_isolation_backend()
    return {"status": "ok", "isolation_backend": backend}


@app.post("/execute")
def execute(body: RunnerExecuteRequest) -> dict[str, Any]:
    runner = SkillSandboxRunner()
    try:
        res = runner.execute_skill(
            tenant_id=body.tenant_id,
            manifest=body.manifest,
            inputs=body.inputs,
            approval_valid=body.approval_valid,
        )
        return {
            "ok": res.ok,
            "output": res.output,
            "error": res.error,
            "duration_ms": res.duration_ms,
            "sandbox_runtime": res.sandbox_runtime,
        }
    except SkillSandboxUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except SkillSandboxViolation as exc:
        raise HTTPException(status_code=403, detail=str(exc))
