# Engine 10 gap — AI Evaluation & Quality Assurance

Status date: 2026-12-05. Status word: **None**
(`docs/status/ENGINES_STATUS.md`). Checked against the code at current
main, HEAD `8e3e5e4c`, in
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/`. "None" means no
code module exists for the engine as named. This page describes what the
engine would need that the code lacks today; it proposes no build and no
date.

A sibling page already covers this engine:
`docs/status/ENGINE_10_EVALUATION_GAP.md` (batch 10, task 351, base
39aaf91, merged in 2febc4e). This page re-runs its checks against current
main instead of repeating its words; where the two pages agree, the
agreement is stated and the source is this run.

## What the design says

`MASTER_ARCHITECTURE.md`, section 3, engine 10:

> AI Evaluation & Quality Assurance — Test cases, accuracy, hallucination
> checks, instruction compliance, agent evaluation, regression, benchmarks,
> and quality reports.

The design also puts evaluation duties next to this engine, not inside
it: section 1, principle 7 ("Verify outcomes; never equate 'command sent'
with 'task succeeded'") and section 7, step 9 ("Verify the actual result
using evidence"). Engine 02 (Agent Orchestration) includes "evaluate"
for specialist agents, and engine 09 (Model Intelligence & Model Gateway)
includes "evaluation" in model routing. Neither is this engine: engine
10 is the quality check on the AI's own outputs, not agent bookkeeping
and not model selection.

So the designed job is: a repeatable check that what the AI produced was
right, grounded, compliant with its instructions, and no worse than the
last run — with a report the owner can read.

## What code exists today

Verified against the full recursive repo tree at `8e3e5e4c` (1583 paths
under `AI-Platform/`, `truncated: false`). No file path contains
`benchmark`, `hallucination`, `accuracy`, `golden`, `rubric`, `judge`,
`grade`, `scoring`, or `evaluate`. The only `regression` path match is a
single unit test (`tests/unit/test_is_past_regression_p45.py`), not a
runner. The near-misses below were each read at this HEAD:

- `apps/api/app/agent_registry.py` — the nearest fragment, and it belongs
  to engine 02, not engine 10. `check_evaluation_gate` (line 49) blocks
  approval of an agent definition when `require_evaluation` is set and
  the latest recorded evaluation did not pass. `record_evaluation`
  (line 134) and `list_evaluations` (line 151) store and list evaluations
  per agent definition in the `agent_evaluations` table
  (`migrations/versions/0037_agent_registry_m7.py:26`, created with RLS).
  The score, pass/fail, and evidence are supplied by the caller; nothing
  in this file computes a score, runs a test case, or checks an answer.
  It is a record-keeping gate for agent definitions, not an evaluation
  runner. `supervisor_scan` (line 88) records findings about tasks; it
  does not score model output quality.
- `apps/api/app/services/chunk_quality.py` — `check_chunks` (line 12)
  flags document chunks that are empty, too short, too long, duplicated,
  or contain replacement characters. It is a retrieval-input check for
  document chunking, not a check of model answers.
- `apps/api/app/services/memory_retrieval_filter.py` — `filter_for_prompt`
  (line 17) decides which memory rows may go into a model prompt, by
  sensitivity ceiling, status, and expiry. It matched the tree search
  for `eval` only because the filename contains the letters; it
  evaluates nothing.
- `scripts/postdeploy_smoke.py` — a post-deploy smoke pack that hits the
  live deployment (read-only by default) to verify the deployed build
  serves traffic. It checks the deployment, not the quality of model
  answers.
- `apps/web/src/qaPreview.ts` — reviewer-only preview switches
  (`?qa=empty`, `?qa=notifs`) that change what the web app displays in
  the current browser tab. `scripts/seed_qa_notifications.py` seeds
  sample notification rows so a reviewer can see them on a deployed
  build. Both are manual-review aids; neither checks model output.
- `tests/` — 626 files under `tests/` in this tree. They test code
  behaviour. No test file runs accuracy, hallucination, regression, or
  benchmark checks against live model output, and no evaluation runner
  exists for them to call. The content of the test suite as a whole was
  not read; the claim here rests on the tree search and the files listed
  above.

No quality-report output exists either: no file in the tree produces an
evaluation or quality report for model output. What the platform reports
today is operational (monitors, audit, cost), not output quality.

This agrees with the two earlier checks: `docs/status/ENGINES_STATUS.md`
(engine 10: "None") and the batch-5 review of `MASTER_ARCHITECTURE.md`
(task 91, same five engines with no code), and with the batch-10 gap
page cited above, whose tree search this page re-ran at `8e3e5e4c`.

## The gap

| Designed capability | State today |
|---|---|
| Test cases (a fixed set of prompts with expected behaviour) | Not built. No golden set exists anywhere in the tree. |
| Accuracy (did the answer get it right) | Not built. Nothing scores answers. |
| Hallucination checks (is the answer grounded) | Not built. No grounding check on outputs exists. |
| Instruction compliance (did it follow its instructions) | Not built. No compliance check on outputs exists. |
| Agent evaluation | Nearest fragment only: `agent_registry.py` records caller-supplied scores per agent definition; nothing runs the evaluation. |
| Regression (is it worse than last run) | Not built. No stored baseline and no comparison run exist. |
| Benchmarks | Not built. No benchmark file, suite, or result exists. |
| Quality reports | Not built. No quality report is produced. |

Consequence, stated plainly: today nobody — not the owner, not the lead,
not the system itself — has a repeatable, recorded answer to "is the AI
getting better or worse?" Each release is judged by ad-hoc use, not by a
suite. That is the gap this engine exists to close.

Scope note, per `MASTER_PLAN_FULL_VERSION.md` section 9: building all 25
engines as designed is a separate, longer program and is not promised
inside the 4 to 6 week full-version window. This page describes the gap;
it does not promise a build date.

## Review notes (2026-12-05)

- New page, batch 12 task 469, branch `muse/p12-engine-10-gap`, base
  9f75c92. Verified against current main, HEAD `8e3e5e4c`
  ("MUSE_TASKS: batch 13 (tasks 479-528)"); the file did not exist at
  that HEAD (`docs/status/engine_gaps/` has no files in the tree).
- Method: git-free. Base files were fetched with curl from
  raw.githubusercontent.com at current main; no git command was used.
  The patch was built with plain `diff -u` against `/dev/null` and
  verified with `patch -p1 --dry-run` on a fresh scratch directory.
- Sources read at `8e3e5e4c`: `docs/status/ENGINES_STATUS.md` (64 lines),
  `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md` (section 3 row
  10 and the engine-10 review note), `MASTER_PLAN_FULL_VERSION.md`
  (section 9), `docs/status/ENGINE_10_EVALUATION_GAP.md` (batch-10 page,
  for the overlap), `apps/api/app/agent_registry.py` (229 lines),
  `apps/api/app/services/chunk_quality.py` (34 lines),
  `apps/api/app/services/memory_retrieval_filter.py` (29 lines),
  `scripts/postdeploy_smoke.py` (198 lines, docstring and structure
  read), `migrations/versions/0037_agent_registry_m7.py` (table
  definition lines), `apps/web/src/qaPreview.ts` (header and sample
  data), `scripts/seed_qa_notifications.py` (docstring).
  Tree search used the GitHub API recursive tree at `8e3e5e4c` (1583
  paths under `AI-Platform/`, `truncated: false`).
- Counts stated are from that tree: 1583 paths under `AI-Platform/`,
  626 files under `tests/`, 32 Python files under
  `apps/api/app/services/`. No other counts are claimed.
- Not verified: the content of the 626 test files as a whole (only path
  matches were checked); whether the QA-tenant smoke account is still
  available for live eval runs.
- This page has no Arabic copy, so no Arabic wording decision arose; it
  follows the English style of the sibling pages in `docs/status/`.
