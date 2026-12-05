# Coverage in CI (implementation notes for B111)

Status: proposed, not implemented. No coverage tooling is installed today (2026-12-05, B090 finding): apps/web has no `@vitest/coverage-v8` and no coverage script, and the API test env has no `pytest-cov`. This doc is the agreed plan once the owner approves the new dev dependencies.

## Baseline (2026-12-05, main @ bce4d15d)

- Web: vitest, 124 test files / 571 tests, all passing. Split: `tests/unit` 41, `src/screens` 22, `src/components` 20, `src/subscriber` 11, `src` root 9, `src/api` 7, `src/i18n` 5, `src/attachments` 3, `src/foundry` 2, `src/voice` 1, `src/styles` 1, `src/compat` 1.
- API: pytest, 1947 tests collected across `tests/unit` (569 files) and `tests/security` (28 files).

## Web: @vitest/coverage-v8

1. `cd apps/web && npm install --save-dev @vitest/coverage-v8` (version must match the installed vitest major).
2. Add to `apps/web/package.json` scripts: `"coverage": "vitest run --coverage"`.
3. Optional `vitest.config` coverage block: provider `v8`, reporters `["text", "html", "lcov"]`, include `src/**`, exclude `**/*.test.*` and generated assets.
4. CI step after the existing vitest step: `npm run coverage`, then upload `apps/web/coverage/` as a workflow artifact.

## API: pytest-cov

1. Add `pytest-cov` to the API test requirements (the same file CI installs for the pytest job).
2. CI step: `PYTHONPATH=apps/api python3 -m pytest tests/unit tests/security --cov=apps/api/app --cov-report=term-missing --cov-report=html`.
3. Upload the HTML report as a workflow artifact.

## Free-tier and gating rules

- Coverage runs add CI minutes; keep them in the PR workflow only, not on every push to feature branches.
- No threshold gates at first. Record the first numbers in `PERF_BUDGET.md` as the baseline, then discuss thresholds at the next 25-done review.
- Artifacts count against storage on the free tier; set artifact retention to 7 days.
- Never print env vars or secrets in coverage output; the docs guard test (`tests/unit/test_docs_b7.py`) applies to any doc quoting reports.
