# Engine 10 evaluation gap — AI Evaluation & Quality Assurance

Status date: 2026-12-05. Status word: **not built** (MASTER_PLAN_FULL_VERSION.md
section 9). Checked against the code at base commit 39aaf91, in
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/`. "Not built" means
no module runs the engine's designed job; supporting fragments, where they
exist, are named below and are not the engine.

## What the design says

MASTER_ARCHITECTURE.md (2026-11-29), section 3, engine 10:

> AI Evaluation & Quality Assurance — Test cases, accuracy, hallucination
> checks, instruction compliance, agent evaluation, regression, benchmarks,
> and quality reports.

The design also puts evaluation duties next to this engine, not inside it:

- Section 1, principle 7: "Verify outcomes; never equate 'command sent' with
  'task succeeded'."
- Section 7, step 9: "Verify the actual result using evidence."
- Engine 02 (Agent Orchestration) includes "evaluate" for specialist agents,
  and engine 09 (Model Intelligence & Model Gateway) includes "evaluation"
  in model routing. Neither is this engine: engine 10 is the quality check
  on the AI's own outputs, not agent bookkeeping and not model selection.

So the designed job is: a repeatable check that what the AI produced was
right, grounded, compliant with its instructions, and no worse than the last
run — with a report the owner can read.

## What code exists today

Verified against the full recursive repo tree at 39aaf91 (1639 paths, not
truncated). There is no file whose path contains `benchmark`,
`hallucination`, `accuracy`, `golden`, `rubric`, `judge`, `grade`, `scoring`,
or `evaluate`. The only path matches are the near-misses below, each read:

- `apps/api/app/agent_registry.py` — the nearest fragment, and it belongs to
  engine 02, not engine 10. `check_evaluation_gate` (line 49) blocks approval
  of an agent definition when `require_evaluation` is set and the latest
  recorded evaluation did not pass. `record_evaluation` (line 134) and
  `list_evaluations` (line 151) store and list evaluations per agent
  definition in the `agent_evaluations` table
  (`migrations/versions/0037_agent_registry_m7.py:26`, created with RLS).
  The score, pass/fail, and evidence are supplied by the caller; nothing in
  this file computes a score, runs a test case, or checks an answer. It is a
  record-keeping gate for agent definitions, not an evaluation runner.
  `supervisor_scan` (line 88) records findings about tasks; it does not
  score model output quality.
- `apps/api/app/services/chunk_quality.py` — `check_chunks` (line 12) flags
  document chunks that are empty, too short, too long, duplicated, or contain
  replacement characters. It is a retrieval-input check for document
  chunking, not a check of model answers.
- `apps/api/app/services/memory_retrieval_filter.py` — `filter_for_prompt`
  (line 17) decides which memory rows may go into a model prompt, by
  sensitivity ceiling, status, and expiry. It matched the tree search for
  `eval` only because the filename contains the letters; it evaluates
  nothing.
- `scripts/postdeploy_smoke.py` — a post-deploy smoke pack that hits the live
  deployment (read-only by default) to verify the deployed build serves
  traffic. It checks the deployment, not the quality of model answers.
- `tests/` — 621 test files exist (path count from the tree). They test code
  behaviour. No test file runs accuracy, hallucination, regression, or
  benchmark checks against live model output, and no evaluation runner exists
  for them to call. The content of the test suite as a whole was not read;
  the claim here rests on the tree search and the files listed above.

No quality-report output exists either: no file in the tree produces an
evaluation or quality report for model output. What the platform reports
today is operational (monitors, audit, cost), not output quality.

This agrees with the two earlier checks: `docs/status/ENGINES_STATUS.md`
(engine 10: "None") and the batch-5 review of MASTER_ARCHITECTURE.md
(task 91, same five engines with no code). This page re-ran the tree search
at 39aaf91 instead of repeating their words.

## The gap

| Designed capability | State today |
|---|---|
| Test cases (a fixed set of prompts with expected behaviour) | Not built. No golden set exists anywhere in the tree. |
| Accuracy (did the answer get it right) | Not built. Nothing scores answers. |
| Hallucination checks (is the answer grounded) | Not built. No grounding check on outputs exists. |
| Instruction compliance (did it follow its instructions) | Not built. No compliance check on outputs exists. |
| Agent evaluation | Nearest fragment only: `agent_registry.py` records caller-supplied scores per agent definition; nothing runs the evaluation. |
| Regression (is it worse than last run) | Not built. No stored baseline and no comparison run exist. The one `regression` path match is a single unit test (`tests/unit/test_is_past_regression_p45.py`), not a runner. |
| Benchmarks | Not built. No benchmark file, suite, or result exists. |
| Quality reports | Not built. No quality report is produced. |

Consequence, stated plainly: today nobody — not the owner, not the lead,
not the system itself — has a repeatable, recorded answer to "is the AI
getting better or worse?" Each release is judged by ad-hoc use, not by a
suite. That is the gap this engine exists to close.

Scope note, per MASTER_PLAN_FULL_VERSION.md section 9: building all 25
engines as designed is a separate, longer program and is not promised inside
the 4 to 6 week full-version window. This page describes the gap; it does
not promise a build date.

## The smallest first slice that could be built free

One slice, no new service, no database migration, no paid call:

1. **A golden set in the repo (about 10 to 20 cases).** A versioned file
   (for example `tests/eval/golden_cases.json`, path not decided) with fixed
   prompts and the expected behaviour for each: the answer to expect, the
   facts it must contain, and the things it must not claim. Cases cover the
   three cheapest checks: factual accuracy against a named source, grounding
   (every factual claim traces to retrieved memory or a cited doc), and
   instruction compliance (required fields present, forbidden actions
   absent). Writing the cases is owner/lead work; the file itself costs
   nothing.
2. **A deterministic scorer script.** A small script (for example
   `scripts/eval_golden.py`, path not decided) that takes recorded outputs
   for the golden prompts and scores them with plain string and structure
   checks only — no second model call, so no model spend. It reports
   pass/fail per case and per check, and writes a short markdown report.
   Live-model runs, if wanted, reuse the existing QA-tenant smoke pattern
   (`scripts/postdeploy_smoke.py` runs against the QA tenant's smoke
   account); that keeps any model spend inside the existing free-tier
   budget, and is an owner decision, not part of the free slice.
3. **One quality report per run, in the repo.** The report lands in
   `docs/status/` next to this page, so the result is visible and
   comparable run to run. The first report is the baseline; the second run
   is the first real regression check.

What this slice deliberately does not include: a model-as-judge scorer, a
benchmark suite, hallucination detection beyond the grounding check, a
dashboard, or any change to production code paths. Those are later slices,
each needing its own owner decision (a judge model costs spend; a benchmark
needs agreed cases).

Open decisions for the owner/lead: the golden-case file path and the first
10 to 20 cases; whether live-model runs on the QA tenant are allowed and how
often; where the report file lives and who reads it. Nothing in this slice
needs a new account, a payment method, or a deploy.

## Review notes (2026-12-05)

- New page, batch 10 task 351, branch `muse/p10-engine-10`, base 39aaf91.
  The file did not exist at 39aaf91: a curl fetch of the raw file returned
  HTTP 404 before this page was created.
- Method: git-free. Base files were fetched with curl from
  raw.githubusercontent.com at 39aaf91; no git command was used. The patch
  was built with plain `diff -u` against `/dev/null` and verified with
  `patch -p1 --dry-run` on a fresh scratch directory.
- Sources read at 39aaf91: `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`
  (248 lines), `01_Projects/A30_AI_Executive/MASTER_PLAN_FULL_VERSION.md`
  (66 lines, section 9), `docs/status/ENGINES_STATUS.md` (64 lines),
  `apps/api/app/agent_registry.py` (229 lines),
  `apps/api/app/services/chunk_quality.py` (34 lines),
  `apps/api/app/services/memory_retrieval_filter.py` (29 lines),
  `scripts/postdeploy_smoke.py` (198 lines, docstring and structure read),
  `migrations/versions/0037_agent_registry_m7.py` (table definition lines).
  Tree search used the GitHub API recursive tree at 39aaf91 (1639 paths,
  `truncated: false`).
- Counts stated are from that tree: 1639 paths, 621 files under `tests/`,
  32 Python files under `apps/api/app/services/`. No other counts are
  claimed.
- Not verified: the content of the 621 test files as a whole (only path
  matches were checked); the content of `tools/android-smoke/smoke.mjs`
  (path found in the tree search, file not read); whether the QA tenant
  smoke account is still available for live eval runs.
- This page has no Arabic copy, so no Arabic wording decision arose; it
  follows the English style of the sibling pages in `docs/status/`.
