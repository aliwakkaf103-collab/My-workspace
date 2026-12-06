# `scripts/postdeploy_smoke.py`

Developer page for `scripts/postdeploy_smoke.py` (198 lines), read at base commit `0ac4617a`. Smoke checks against a live deployment (task T46). Read-only by default; two write checks are opt-in.

## What it does

`main()` (line 137) runs, in order, and prints one `PASS` or `FAIL` line per check through `check()` (line 66):

1. `GET /api/v1/livez` and `GET /api/v1/health/live` must return 200 (lines 141 to 145).
2. The web root must return 200 and contain `index-`; the `assets/index-*.js` bundle it names must return 200 and be over 100000 characters (lines 148 to 157).
3. `/api/v1/tasks`, `/contacts`, `/budgets`, `/admin/health` without a token must return 401 or 403 (lines 160 to 162).
4. With `TOKEN`: `tasks`, `budgets`, `contacts`, `integrations` must return 200, and `admin/health` must return 200 and contain `git_commit` (lines 165 to 175). Without it, the auth checks print `SKIP`.
5. Opt-in write checks (lines 182 to 191), only when `TOKEN` is set:
   - `A30_SMOKE_WRITE_DOCS=1` runs `run_doc_checks()` (line 112): uploads a tiny txt through `POST /api/v1/documents/upload` (expects 201), then deletes it in `finally`.
   - `A30_SMOKE_WRITE_TASKS=1` runs `run_task_checks()` (line 72): takes the first project from `/api/v1/projects`, creates a task with an `Idempotency-Key` (expects 202), reads it back, then cancels it in `finally` (expects 202). The docstring warns that the live worker may start a model run between create and cancel.

The last line is `ALL PASS` or `FAILURES: ...` with the API, web and bundle names. Exit 0 only when nothing failed (line 194).

## Inputs

`API`, `WEB` and `TOKEN` from the environment (lines 37 to 39). `API` and `WEB` default to the Pages frontend `https://a30-ai-executive.pages.dev`, which proxies `/api` to the API mirror. Timeout is 60 seconds per request (line 40). Requests send a browser-like `User-Agent` because Cloudflare Pages answers 403 to the default urllib agent.

## Who calls it

`scripts/smoke_with_auth.py` runs it with a token. The runbooks name it: `docs/OPERATIONS_RUNBOOK.md` section 1 and `docs/OPERATOR_RUNBOOK.md` (checked by `tests/unit/test_operator_runbook_j04.py`). No workflow runs it.

## Tests

`tests/unit/test_smoke_postdeploy_writes_b7.py`: full lifecycle, auth and idempotency headers, no project, failed get still cancels, failed upload skips delete, failed delete reported, and the flag combinations (`test_no_flags_no_write_checks`, `test_docs_flag_runs_docs_only`, `test_tasks_flag_runs_tasks_only`). The read-only checks in `main()` have no unit test that was found.

## Not verified

Run live read-only on 2026-12-06 against the defaults: ALL PASS (liveness, web index and bundle, four anonymous-denied checks; auth checks skipped, no TOKEN).
