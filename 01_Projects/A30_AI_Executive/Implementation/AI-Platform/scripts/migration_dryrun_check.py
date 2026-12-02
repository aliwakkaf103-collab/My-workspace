#!/usr/bin/env python3
"""H06 Migration dry-run check (no database needed, safe for CI).

Verifies the Alembic chain statically: unique revisions, exactly one head, every
down_revision exists, one root, numeric file prefixes in order, and every file
defines upgrade() and downgrade().  Exit 1 on any problem.

  python scripts/migration_dryrun_check.py [versions_dir]
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

DEFAULT_DIR = Path(__file__).resolve().parents[1] / "migrations" / "versions"


def load(directory: Path) -> list[dict]:
    out = []
    for path in sorted(directory.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        info = {"file": path.name, "revision": None, "down": None, "funcs": set()}
        for node in tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                name = node.targets[0].id
                if name in ("revision", "down_revision") and isinstance(node.value, (ast.Constant,)):
                    info["revision" if name == "revision" else "down"] = node.value.value
            elif isinstance(node, ast.FunctionDef):
                info["funcs"].add(node.name)
        out.append(info)
    return out


def check(migrations: list[dict]) -> list[str]:
    problems: list[str] = []
    revs = [m["revision"] for m in migrations]
    if len(set(revs)) != len(revs):
        problems.append("duplicate revision ids")
    known = set(revs)
    prefixes = []
    for m in migrations:
        if not m["revision"]:
            problems.append(f"{m['file']}: no revision")
        if m["down"] is not None and m["down"] not in known:
            problems.append(f"{m['file']}: down_revision {m['down']!r} does not exist")
        for fn in ("upgrade", "downgrade"):
            if fn not in m["funcs"]:
                problems.append(f"{m['file']}: missing {fn}()")
        head = m["file"].split("_", 1)[0]
        if head.isdigit():
            prefixes.append(int(head))
        else:
            problems.append(f"{m['file']}: filename must start with a number")
    if prefixes and prefixes != list(range(prefixes[0], prefixes[0] + len(prefixes))):
        problems.append("file number prefixes are not consecutive")
    roots = [m for m in migrations if m["down"] is None]
    if len(roots) != 1:
        problems.append(f"expected exactly 1 root, found {len(roots)}")
    parents = {m["down"] for m in migrations if m["down"]}
    heads = [m["revision"] for m in migrations if m["revision"] not in parents]
    if len(heads) != 1:
        problems.append(f"expected exactly 1 head, found {len(heads)}: {heads}")
    return problems


def main(argv: list[str]) -> int:
    directory = Path(argv[0]) if argv else DEFAULT_DIR
    migrations = load(directory)
    problems = check(migrations)
    for p in problems:
        print("PROBLEM:", p)
    print(f"{len(migrations)} migrations checked, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
