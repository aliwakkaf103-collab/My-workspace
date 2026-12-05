# 06 Independence matrix

Which milestones can be built alone, and what couples them. The lead's first view: M09, M05, M11, M03, M04 buildable alone against stubs; M06 and M07 coupled to the worker; M01 and M02 need the owner's physical phone. Below is that view checked against the "files it owns" and "files it must not touch" sections of each HANDOFF (M10 has none on this base).

## Verdict per milestone

| M | Verdict | Why |
|---|---|---|
| M09 Telegram | Alone | One new module, one migration, one registration line in `main.py`; fake Telegram API as stub. |
| M05 Web research | Alone, with one shared-file clash | New provider and fetch modules plus a table. Edits `packages/providers/providers/tool_gateway.py` (`_register_defaults`) and the `research` entry in `apps/worker/worker/agents.py`. M07 also owns `agents.py`. |
| M11 Money sense | Alone | Reads `usage_records` and budget tables. Must not touch `budget.py` or `budget_warnings.py` (M08 owns `budget_warnings.py`). |
| M03 Email | Alone for code; owner needed for live proof | Modules are its own. Live proof needs a sending domain. |
| M04 Voice | Alone for code; quota and phone for proof | Owns voice modules and the two voice routes. Shares `MainActivity.kt` with M02 (see below). |
| M12 Lab | Alone | No new route needed. Staging files (`render.yaml`, workflows) are lead-only. |
| M06 Skill Foundry | Coupled | Edits `apps/worker/worker/skill_sandbox.py` (additive keys) and the `test_skill`, `publish_skill`, `execute_skill` handlers in `apps/api/app/main.py`. |
| M07 Multi-agent | Coupled to worker | Edits the step loop and synthesis call in `apps/worker/worker/main.py`, and owns `agents.py`. Behind `A30_REGISTRY_AGENTS_ENABLED`, default off. |
| M08 Monitoring | Coupled to worker | Edits `run_monitors_safely` and the loop block in `apps/worker/worker/main.py` (about lines 949 to 1025). |
| M01 Phone control | Needs the phone | Code files are its own; proof needs the device. |
| M02 Google sign-in | Needs the phone | Android and web auth files; proof needs the device and a registered redirect URI. |
| M10 | Unknown | No HANDOFF. |

## Shared files (found by comparing the HANDOFF file lists)

| File | Touched by | What each may do | Risk |
|---|---|---|---|
| `apps/api/app/main.py` | M06, M07 (handlers); M01, M05, M08, M09 (one registration line, lead applies); M04 (two voice routes) | Narrow diffs only | Merge conflicts in a very large file. The lead applies registration lines last. |
| `apps/worker/worker/main.py` | M07, M08 | M07: step loop and synthesis call. M08: monitors loop block | Both edit one file. Do M07 and M08 patches in separate commits; the lead merges one, then the other builder rebases. |
| `apps/worker/worker/agents.py` | M05 (`allowed_tools` of `research`), M07 (owner of the file) | M05: one line. M07: resolver wiring and catalog | Small conflict. M05 should rebase on M07 or the reverse; lead picks order. |
| `apps/android/.../MainActivity.kt` | M02 (deep link handling), M04 (mic permission code) | Separate functions | Same file, different areas. Keep each change to its own function. |
| `packages/providers/providers/tool_gateway.py` | M05 only (`_register_defaults`) | M06 and M07 must not touch it | None if M06 and M07 obey. |
| `render.yaml` and workflows | M12 owns; M05, M06, M08 must not touch | Lead only | Deploy changes wait for the lead. |
| `apps/api/app/services/budget_warnings.py` | M08 owns; M11 must not touch | | None if obeyed. |
| `docs/ENV_VARS_REFERENCE.md` and `03-contracts/env-names.md` | Every milestone adding a variable | One row per new name | Parallel edits to one table conflict. Send env rows in their own commit. |

## Migrations

M05, M06, M07, M08 and M09 each propose an additive migration after head `0039_perf_indexes` (their HANDOFF "data it owns"). M11 and M12 may need one. Migrations are numbered by the lead, one head, never reordered ([03-contracts/data-models.md](03-contracts/data-models.md) section 2). Two builders must not both claim `0040`. Ask the lead for a number before writing the file.

## Order that avoids rework (proposal, lead decides)

1. M09, M11, M12, M03, M04: no shared code files (except M04 and M02 in `MainActivity.kt`).
2. M05 before the user-defined-monitor part of M08 (hard dependency in [01-phases-and-dependencies.md](01-phases-and-dependencies.md)).
3. M07 and M08 worker edits one after the other, not in parallel.
4. M01 and M02 when the owner has the phone.

## Not verified

- The overlap table was produced by comparing path lists in the HANDOFFs; a script found `main.py`, `agents.py` and worker `main.py` overlaps and the `MainActivity.kt` overlap was found by reading M02 and M04. Paths written without a full prefix may hide further overlaps.
- Whether the files named in each HANDOFF exist at their stated paths was not re-checked here, except those I opened (`scripts/*`, `apps/api/app/*` sampled).
- M10 is not in the matrix.
