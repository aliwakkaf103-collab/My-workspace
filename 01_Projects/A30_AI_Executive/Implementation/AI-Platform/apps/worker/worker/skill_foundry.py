"""F06 Skill foundry draft flow: turn a plain description into a *draft* skill manifest and validate it.

A draft is never executable: it starts with the least permissions, read-only
tools only, and ``approval_status = draft``. Promotion needs human approval
elsewhere (existing skills approval flow).
"""

from __future__ import annotations

import re
from typing import Any

from worker.skill_sandbox import validate_skill_manifest

SAFE_TOOLS = {"knowledge_search", "document_reader", "calculator"}


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", (name or "").strip().lower()).strip("-")
    return slug[:48] or "skill"


def draft_skill(name: str, description: str, *, wanted_tools: list[str] | None = None, timeout: int = 30) -> dict[str, Any]:
    wanted = list(dict.fromkeys(wanted_tools or ["knowledge_search"]))
    dropped = [t for t in wanted if t not in SAFE_TOOLS]
    tools = [t for t in wanted if t in SAFE_TOOLS] or ["knowledge_search"]
    manifest = {
        "skill_id": slugify(name),
        "name": (name or "").strip() or "Untitled skill",
        "version": "0.1.0",
        "description": (description or "").strip(),
        "inputs": {"type": "object", "properties": {"query": {"type": "string"}}},
        "outputs": {"type": "object"},
        "permissions": [],
        "allowed_tools": tools,
        "model_policy": {"complexity": "low"},
        "budget_limits": {"max_cost_usd": 0.1},
        "timeout": timeout,
        "execution_policy": {"allow_host_fs": False, "allow_docker_socket": False, "max_memory_mb": 128, "max_cpu": 0.5},
    }
    errors = validate_skill_manifest(manifest)
    return {
        "approval_status": "draft",
        "manifest": manifest,
        "validation_errors": errors,
        "dropped_tools": dropped,
        "needs_human_review": True,
    }
