# B090: coverage snapshot

Date: 2026-12-05. Base: main @ fd9157f3.

No coverage tooling is installed in the repo (no `@vitest/coverage-v8`, no `pytest-cov`; adding either is a dependency decision - see `COVERAGE_CI.md` and backlog B111/B112). Until then this suite-size baseline is the honest proxy. Percentages arrive with B111.

## Web (vitest, full run just now on fd9157f3)

133 test files / 607 tests, all passing. Growth since the 2026-12-05 morning baseline (124/571): +9 files, +36 tests.

| Area | Test files |
| --- | --- |
| tests/unit (web) | 41 |
| src/screens | 28 |
| src/components | 21 |
| src/subscriber | 11 |
| src (root) | 10 |
| src/api | 7 |
| src/i18n | 5 |
| src/attachments | 3 |
| src/foundry | 2 |
| src/voice | 1 |
| src/styles | 1 |
| src/pwa | 1 |
| **Total** | **131** (+2 outside src/tests, e.g. root configs) |

## API (pytest)

1,959 tests collected across tests/unit + tests/security (was 1,947 this morning). Collection count only - the full Python suite was not re-run for this snapshot; the PR gate runs it on every A30-code PR.

## E2E (Playwright)

26 tests across 11 specs (see `GATE_E2E_SUBSET_B088.md` for the proposed smoke split).

## How to reproduce

```
cd apps/web && npx vitest run
PYTHONPATH=apps/api python3 -m pytest tests/unit tests/security --collect-only -q
```
