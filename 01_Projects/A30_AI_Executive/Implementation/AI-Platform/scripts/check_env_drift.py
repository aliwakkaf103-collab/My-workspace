#!/usr/bin/env python3
"""H08 Env-var drift checker.

Compares env vars the Python code reads (os.getenv / os.environ[...]) with the
keys declared in render.yaml.  Prints three lists and exits 1 with --strict when
render.yaml declares a key no code reads (likely a typo or leftover).

  python scripts/check_env_drift.py [--strict]

Vars read by code but absent from render.yaml are reported as info only: many have
safe defaults or are provided by the platform (PORT, RENDER_GIT_COMMIT).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODE_DIRS = ("apps", "packages", "scripts")
READ_RE = re.compile(r"""(?:os\.(?:getenv|environ\.get|environ)|\benv_(?:int|float))\s*[\(\[]\s*["']([A-Z][A-Z0-9_]+)["']""")
YAML_KEY_RE = re.compile(r"^\s*-\s*key:\s*([A-Z][A-Z0-9_]+)\s*$", re.MULTILINE)
PLATFORM_PROVIDED = {"PORT", "RENDER_GIT_COMMIT", "RENDER", "RENDER_EXTERNAL_URL"}


def vars_read_by_code(root: Path = ROOT) -> set[str]:
    found: set[str] = set()
    for d in CODE_DIRS:
        for path in (root / d).rglob("*.py"):
            if "node_modules" in path.parts or path.name == Path(__file__).name:
                continue
            found.update(READ_RE.findall(path.read_text(encoding="utf-8", errors="ignore")))
    return found


def vars_declared_in_render(root: Path = ROOT) -> set[str]:
    path = root / "render.yaml"
    return set(YAML_KEY_RE.findall(path.read_text(encoding="utf-8"))) if path.exists() else set()


def compare(read: set[str], declared: set[str]) -> dict[str, list[str]]:
    return {
        "declared_but_unread": sorted(declared - read),
        "read_but_undeclared": sorted(read - declared - PLATFORM_PROVIDED),
    }


def main(argv: list[str]) -> int:
    result = compare(vars_read_by_code(), vars_declared_in_render())
    for title, names in result.items():
        print(f"{title} ({len(names)}):")
        for n in names:
            print(f"  {n}")
    if "--strict" in argv and result["declared_but_unread"]:
        print("FAIL: render.yaml declares variables no code reads", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
