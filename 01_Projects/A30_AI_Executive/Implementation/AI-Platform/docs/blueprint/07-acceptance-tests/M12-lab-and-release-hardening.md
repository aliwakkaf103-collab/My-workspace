# Acceptance tests M12: lab and release hardening

Source: `04-sections/M12-lab-and-release-hardening/HANDOFF.md`, section 8 (criteria 1 to 7) and section 9 (tests first). Staging only; production hosts are always refused.

| # | Criterion | Proof | Test or evidence | How it is checked |
|---|---|---|---|---|
| 1 | Staging API on a free tier, `APP_ENV=staging`, own Neon branch, no production credential | live + source | Evidence: `GET /api/v1/readyz` returns 200 on staging; names of settings checked, values not printed. Proposed source test if `render.yaml` gets a staging entry | Test asserts `plan: free`, `APP_ENV` set to `staging`, and a service name different from production. |
| 2 | `scripts/postdeploy_smoke.py` passes against staging | live | Command output with `API` and `WEB` set to staging | Lead's run. |
| 3 | ZAP workflow completes on staging; report attached; findings triaged in `docs/LOAD_AND_ZAP.md` | live + source | Source test: the workflow has the guard step and the `-I` flag | Passive findings do not fail the run, so a human reads the report. |
| 4 | Locust run records requests, failures, median, p99, exact command | live | Evidence in patch notes | Also fix the mismatch in `docs/LOAD_AND_ZAP.md` between `-r 5 -t 25s` and the locustfile docstring `-r 2 -t 60s`. |
| 5 | Both tools refuse the two production hosts | unit | Proposed: unit test of `assert_safe_target` | Raises for each host in `PRODUCTION_HOSTS` and for an empty or non-URL string; returns the host for `http://127.0.0.1:8000` and a staging host. Write before any change under `tests/load/`. |
| 6 | Promotion checklist names test evidence, security review, approval, staged rollout, monitoring, rollback | source | Proposed: source test on the checklist doc | Each of the six words must appear as a heading or list item. |
| 7 | No production data copied into staging | owner | Evidence note | Cannot be proven by a unit test; the lead checks how the Neon branch was created. |

Also from section 9: if an env name is added, `python scripts/check_env_drift.py --strict` passes; the existing `tests/security/` subset and the pytest subset from the AI-Platform root still pass.

Not verified: `PRODUCTION_HOSTS` and `assert_safe_target` were taken from the M12 handoff, not re-read in `tests/load/` for this page.
