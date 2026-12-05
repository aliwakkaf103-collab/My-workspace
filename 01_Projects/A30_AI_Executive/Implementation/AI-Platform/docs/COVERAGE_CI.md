# Coverage in CI (implementation notes for B111)

Status: proposed, not implemented. No coverage tooling is installed today (2026-12-05, B090 finding): apps/web has no `@vitest/coverage-v8` and no coverage script, and the API test env has no `pytest-cov`. This doc is the agreed plan once the owner approves the new dev dependencies.

## Baseline (2026-12-05, main @ bce4d15d)

- Web: vitest, 124 test files / 571 tests, all passing. Split: `tests/unit` 41, `src/screens` 22, `src/components` 20, `src/subscriber` 11, `src` root 9, `src/api` 7, `src/i18n` 5, `src/attachments` 3, `src/foundry` 2, `src/voice` 1, `src/styles` 1, `src/compat` 1.
- API: pytest, 1947 tests collected across `tests/unit` (569 files) and `tests/security` (28 files).

## Web: @vitest/coverage-v8

1. `cd apps/web && npm install --save-dev @vitest/coverage-v8` (version must match the installed vitest major).
2. Add to `apps/web/package.json` scripts: `"coverage": "vitest run --coverage"`.
3. Optional coverage block in `apps/web/vite.config.ts` (`test.coverage` — there is no separate `vitest.config` file; the `test` block in `vite.config.ts` is the vitest config): provider `v8`, reporters `["text", "html", "lcov"]`, include `src/**`, exclude `**/*.test.*` and generated assets.
4. CI step in the web job of `.github/workflows/a30-source-validation.yml`, after the existing `npm run test` (vitest) run inside the "Install & Build Web Dashboard" step: `npm run coverage`, then upload `apps/web/coverage/` as a workflow artifact.

## API: pytest-cov

1. Add `pytest-cov` to `requirements-dev.txt` (test/dev-only dependencies; CI installs `-r requirements.txt -r requirements-dev.txt -c requirements-constraints.txt` for the pytest job).
2. CI step (same working directory and `PYTHONPATH` as the existing pytest job in `.github/workflows/a30-source-validation.yml`): `PYTHONPATH=apps/api:apps/worker:packages/domain:packages/contracts:packages/policies:packages/providers python -m pytest tests/test_platform.py tests/unit tests/security --cov=apps/api/app --cov-report=term-missing --cov-report=html`.
3. Upload the HTML report as a workflow artifact.

## Free-tier and gating rules

- Coverage runs add CI minutes; keep them in the PR workflow (`.github/workflows/a30-source-validation.yml`, `pull_request` to `main`) only — that workflow has no `push` trigger, so branch pushes without a PR do not run it; every push to an open PR does re-run it.
- No threshold gates at first. Record the first numbers in `PERF_BUDGET.md` as the baseline, then discuss thresholds at the next 25-done review.
- Artifacts count against storage on the free tier; set artifact retention to 7 days.
- Never print env vars or secrets in coverage output. Note: the docs guard test (`tests/unit/test_docs_b7.py`, run by `.github/workflows/a30-docs-check.yml`) covers only the docs listed in its `B7_DOCS`, and this doc is not in that list — so its link/secret guards do not run on this file unless the lead adds it.

## Review notes (2026-12-05)

Clarity pass and link check (task 54, branch `muse/coverage-ci-review`). Every
claim below was checked against the live repo on `main` (raw.githubusercontent.com
and the workflow listing) before changing anything; facts, numbers and dates in
the body stay as written unless a checked source says otherwise.

### What changed and why (checked sources named)

- Web coverage config: the doc said "Optional `vitest.config` coverage block".
  Checked live: there is no `vitest.config.ts` / `vitest.config.js` under
  `apps/web/` (both 404); the vitest config is the `test` block in
  `apps/web/vite.config.ts` (200, imports `vitest/config`). Fixed to name that file.
- Web CI step: the doc said "after the existing vitest step". Checked live:
  `.github/workflows/a30-source-validation.yml` (200) runs `npm run test`
  (vitest) inside the "Install & Build Web Dashboard" step, not as a standalone
  vitest step. Fixed to name the workflow and the step.
- API requirements file: the doc said "the API test requirements (the same file
  CI installs for the pytest job)" without naming it. Checked live: CI installs
  `pip install -r requirements.txt -r requirements-dev.txt -c requirements-constraints.txt`
  (`a30-source-validation.yml`, pytest job) and `requirements-dev.txt` (200) is
  the test/dev-only file (currently only Pillow lines). Fixed to name
  `requirements-dev.txt`.
- API CI command: the doc gave `PYTHONPATH=apps/api python3 -m pytest
  tests/unit tests/security`. Checked live against the pytest job in
  `a30-source-validation.yml`: the job uses
  `PYTHONPATH=apps/api:apps/worker:packages/domain:packages/contracts:packages/policies:packages/providers`
  and runs `python -m pytest tests/test_platform.py tests/unit tests/security -q`.
  Fixed the command to match (same working directory, `python -m pytest`,
  full `PYTHONPATH`, `tests/test_platform.py` included).
- PR-workflow wording: checked live, `a30-source-validation.yml` triggers on
  `pull_request` to `main` plus `workflow_dispatch` — no `push` trigger. So
  "PR workflow only" is right, but "not on every push to feature branches"
  was imprecise: every push to an open PR does re-run it. Reworded.
- Docs-guard claim: the doc said the guard test "applies to any doc quoting
  reports". Checked live: `tests/unit/test_docs_b7.py` (200) exists and runs in
  `.github/workflows/a30-docs-check.yml`, but its `B7_DOCS` list does not
  contain `COVERAGE_CI.md` (grep: no match). The guard therefore does not run
  on this file. Reworded to state that; adding this doc to `B7_DOCS` is a
  lead decision (the test file is code, out of scope for this docs-only task).

### Link / file-reference check (all live, 2026-12-05)

- This doc has no markdown links; all references are file/code paths, all resolve:
  `docs/PERF_BUDGET.md` (200), `tests/unit/test_docs_b7.py` (200),
  `apps/web/package.json` (200), `apps/web/vite.config.ts` (200),
  `requirements-dev.txt` (200), `requirements-constraints.txt` (200),
  `.github/workflows/a30-source-validation.yml` (200),
  `.github/workflows/a30-docs-check.yml` (200).
- Status claims re-verified live: `apps/web/package.json` has no `coverage`
  script and no `@vitest/coverage-v8` (only `vitest` `^5.1.1`); neither
  `requirements.txt` nor `requirements-dev.txt` contains `pytest-cov`
  (`requirements.txt` has no pytest line at all — CI installs bare `pytest`).
- Arabic: `apps/web/src/i18n/arCopy.test.ts` was read first (200). This doc
  contains no Arabic strings, so no Arabic wording decision was needed
  (tanwin-then-alef `ًا`, never `اً`; `sfStep2` has no "(manifest)").

### Not changed / not verified

- Baseline numbers (web 124 files / 571 tests; API 1947 tests, 569 unit files,
  28 security files; main @ `bce4d15d`) are left exactly as written: verifying
  them would need a test run, and no build/test runs are done in this task.
  The lead verifies.
- No thresholds, retention, or artifact names were changed; the 7-day retention
  and "no threshold gates at first" rules stay as written.

### Open items

- Lead decision: add `COVERAGE_CI.md` to `B7_DOCS` in
  `tests/unit/test_docs_b7.py` so the link/secret guards run on this file
  (code change, out of scope here).
- Lead verifies the corrected API coverage command and the baseline counts
  when the plan is implemented; nothing here is tested.

### Second pass — claims against code / live source (task 190, branch `muse/p3-coverage-ci`)

Every body claim was re-checked against live `main` on 2026-12-05 before
changing anything. No body line was wrong, so no body line changed; the
findings below are the verification record, with sources named.

- Status still "proposed, not implemented" — re-verified live:
  `apps/web/package.json` (200) has no `coverage` script and no
  `@vitest/coverage-v8` (only `vitest` `^5.1.1`, script `"test": "vitest run"`);
  neither `requirements.txt` nor `requirements-dev.txt` contains `pytest-cov`
  (CI installs bare `pytest`, see below); `apps/web/vite.config.ts` has a
  `test` block and no `coverage` block; there is still no
  `apps/web/vitest.config.ts` / `vitest.config.js` (both 404).
- Web CI step — correct as written: `.github/workflows/a30-source-validation.yml`
  (repo root; the doc's path is repo-root-relative) runs `npm run test` inside
  the "Install & Build Web Dashboard" step (after `npm ci`, `npm audit`,
  `npm run build`).
- API CI command — correct as written: the pytest job in
  `a30-source-validation.yml` installs
  `pip install -r requirements.txt -r requirements-dev.txt -c requirements-constraints.txt pytest`
  and runs
  `PYTHONPATH=apps/api:apps/worker:packages/domain:packages/contracts:packages/policies:packages/providers python -m pytest tests/test_platform.py tests/unit tests/security -q`
  with working directory `01_Projects/A30_AI_Executive/Implementation/AI-Platform`
  — the doc's proposed command matches except for the `-q` flag, which is a
  verbosity choice, not an error.
- PR-workflow gating — correct as written: the workflow triggers on
  `workflow_dispatch` and `pull_request` to `main` only (no `push` trigger),
  and its concurrency group cancels the superseded run on a new push, so every
  push to an open PR does re-run it.
- Docs-guard claim — still correct: `tests/unit/test_docs_b7.py` (200) has no
  `COVERAGE_CI.md` in its `B7_DOCS` list (grep: no match), and
  `.github/workflows/a30-docs-check.yml` runs that test file — so the guards
  still do not run on this file. The open item above (lead adds it) stands.
- `docs/PERF_BUDGET.md` (200) exists and contains no "coverage" mention yet —
  consistent with "record the first numbers" being a future step, not a done one.
- Retention note (not a fix): the doc says set coverage-artifact retention to
  7 days. The workflow's existing artifact upload sets `retention-days: 90`
  explicitly (sourcemaps artifact) and the other uploads use the GitHub
  default — so 7 days is a deliberate shorter choice for coverage artifacts,
  not the repo convention. Lead decision; left as written.

### Not changed / not verified (second pass)

- Baseline numbers (web 124 files / 571 tests; API 1947 tests, 569 unit
  files, 28 security files; main @ `bce4d15d`) are still left exactly as
  written: verifying them needs a test run, and no build/test runs are done
  in this task. The `bce4d15d` tag is the baseline's own dated measurement,
  not a claim about current main (now `3211453d`). The lead verifies.
- No thresholds, retention, or artifact names were changed.
