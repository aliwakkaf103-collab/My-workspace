# M12 HANDOFF: Self-Development Lab and release hardening

Base `origin/main` `b59ecd23`. Docs only. Source of the milestone: `docs/POST_V1_PLAN.md`, section "M12" (outcome, libraries, risks, effort 6 to 10 days). Lab rules: `01_Projects/A30_AI_Executive/AGENTS_AND_SKILLS.md` section 8 and section 10. Shared contracts: `docs/blueprint/03-contracts/` (not on this base until the contracts patch lands). Nothing here was run in a browser or against a live service.

## 1. Scope

1. A non-production environment for experiments: a Neon branch plus a staging API service on free tiers (`POST_V1_PLAN.md`, M12 outcome). The repo has no staging definition today: `render.yaml` has one API service (`a30-ai-platform-api`, plan free, `autoDeployTrigger: checksPass`) and no staging entry; `docs/LOAD_AND_ZAP.md` says the staging service "does not exist yet".
2. Promotion only through test evidence and approval (AGENTS_AND_SKILLS section 8: "Promotion requires test evidence, security review, approval where required, staged rollout, monitoring, and rollback").
3. Run the OWASP ZAP baseline against staging. The workflow exists: `.github/workflows/a30-zap-baseline.yml` at the repo root (manual run, passive scan, `-I`, artifact `zap-baseline-report`), per `docs/LOAD_AND_ZAP.md`. It has never run.
4. Run a locust load test against staging. The harness exists: `tests/load/locustfile.py` and `tests/load/target_guard.py` (`assert_safe_target`, `PRODUCTION_HOSTS`).
5. Record the Lab rules as code-level guards: synthetic data only, no production credentials, a production guard on every load or scan tool.

## 2. Out of scope

- Any load test or scan against production (`POST_V1_PLAN.md` risk: "staging only").
- Paid hosting, a second always-on paid service, a SIEM.
- k6 (AGPL-3.0, rejected in `POST_V1_PLAN.md`).
- Building the full lab entities named in AGENTS_AND_SKILLS section 9 (`development_proposals`, `development_runs`, `evaluation_results`). A grep of `*.py`, `*.sql` and `*.md` under the app directory found no definition of them, so they are future work, not part of this first cut. Ask the lead before adding them.
- Skill Foundry lifecycle (M6), agent registry (M7), security roles (M10).
- Changing production deploy settings or the production database.

## 3. Interface contracts with API shapes

No new public HTTP route is required for the first cut. Everything below already exists or is a file.

| Contract | Shape | Anchor |
|---|---|---|
| Production guard | `assert_safe_target(url) -> host`; raises `ValueError` for a production host or an unusable URL | `tests/load/target_guard.py` |
| Load profile | unauthenticated GETs only: `/api/v1/livez`, `/readyz`, `/public/status`, `/auth/session-state` | `tests/load/locustfile.py`, `docs/LOAD_AND_ZAP.md` |
| ZAP run | manual `workflow_dispatch`, required `target` input, report artifact | `.github/workflows/a30-zap-baseline.yml` |
| Environment name | `APP_ENV=staging` turns on the same strict validation as production (secret length, CORS, secure cookies, PostgreSQL only) | `docs/ENV_VARS_REFERENCE.md` row `APP_ENV`; `apps/api/app/config.py` |
| Skill runner | fails closed in staging and production | `docs/ARCHITECTURE_ONE_PAGER.md`, `apps/skill_runner/main.py` |
| Smoke | `scripts/postdeploy_smoke.py` takes `API`, `WEB`, optional `TOKEN` from the environment and exits 0 only when nothing failed | `docs/dev/scripts/postdeploy_smoke.md` |
| Health | readiness path `/api/v1/readyz` | `render.yaml` `healthCheckPath` |

Rules from [../../03-contracts/api-envelope-and-auth.md](../../03-contracts/api-envelope-and-auth.md) and [../../03-contracts/env-names.md](../../03-contracts/env-names.md) apply to anything added. If a promotion record route is later wanted, it is a new route under those rules and needs the lead's approval first.

## 4. Data it owns

None at the start. Staging uses its own Neon branch, so no production table is shared. The branch holds synthetic data only. If promotion evidence needs a table, it must follow [../../03-contracts/data-models.md](../../03-contracts/data-models.md) (Alembic file, SQLite mirror, RLS, probe, number assigned by the lead).

## 5. Env names (names only)

Reuse existing names: `APP_ENV` (value `staging`), `DATABASE_URL`, `CORS_ALLOWED_ORIGINS`, `COOKIE_SECURE`, `A30_WORKER_DISABLED`. The staging service sets different values from production for all secrets; values are never committed. Any new name needs a row in `docs/ENV_VARS_REFERENCE.md` plus, for deploy-level ones, a `render.yaml` key, or `scripts/check_env_drift.py --strict` fails. The workflow target is a manual input, not a repo secret.

## 6. Files it owns

- `docs/LOAD_AND_ZAP.md` (update status and run results as they happen)
- `tests/load/` (locustfile and guard)
- `.github/workflows/a30-zap-baseline.yml`
- A new `docs/STAGING_LAB.md` describing the staging setup and promotion checklist
- A staging entry in `render.yaml`, only after the lead approves (see risks)

## 7. Files it must not touch

- The production service entry in `render.yaml` and any production deploy setting.
- `PRODUCTION_HOSTS` in `tests/load/target_guard.py` may only grow, never shrink.
- Migrations (`migrations/versions/`) unless the lead assigns a number.
- `apps/api/app/` auth, tenancy and RLS code.
- Other milestones' HANDOFF files and sections owned by M6, M7, M10.

## 8. Acceptance criteria

Each item needs evidence in the patch notes, not a claim.

1. A staging API runs on a free tier with `APP_ENV=staging`, its own Neon branch, and no production credential. Evidence: `GET /api/v1/readyz` returns 200 on staging; the production database URL is absent from staging settings (names checked, values not printed).
2. `scripts/postdeploy_smoke.py` passes against staging with `API` and `WEB` set to staging.
3. The ZAP workflow completes on staging and its report artifact is attached. Findings are triaged in `docs/LOAD_AND_ZAP.md`; passive scan findings do not fail the run (`-I`), so a human reads them.
4. A locust run against staging records requests, failures, median and p99, with the exact command and flags. Resolve the open mismatch in `docs/LOAD_AND_ZAP.md` between `-r 5 -t 25s` and the locustfile docstring `-r 2 -t 60s`.
5. Both tools still refuse the two production hosts (test below stays green).
6. Promotion checklist exists and names: test evidence, security review, approval, staged rollout, monitoring, rollback (the AGENTS_AND_SKILLS section 8 list).
7. No production data was copied into staging.

## 9. Tests first

1. Unit: `assert_safe_target` raises for each host in `PRODUCTION_HOSTS` and for an empty or non-URL string, and returns the host for `http://127.0.0.1:8000` and a staging host. Write before any change to `tests/load/`.
2. Source test: the ZAP workflow contains the guard step and the `-I` flag (same style as the existing source-text tests under `tests/unit/`).
3. Env drift: if a name is added, `python scripts/check_env_drift.py --strict` passes.
4. If a `render.yaml` staging entry is added, a test asserts it uses `plan: free`, sets `APP_ENV` to `staging`, and does not reuse the production service name.
5. Existing gate: `tests/security/` subset and the pytest subset from the AI-Platform root.

## 10. Risks

- Free-tier quota: a second always-on service spends the quotas that production relies on (`POST_V1_PLAN.md`). Decide whether staging runs only when needed (manual start) and say so in `STAGING_LAB.md`.
- Neon project limits: ROADMAP.md records that Neon rejected a branch-protection request at the plan's protected-branch limit, so branch count may also be capped. Not verified for staging branches; check the current plan first.
- Free hosts suspend on idle and cold-start slowly, so load numbers are a harness check, not a capacity number (`docs/LOAD_AND_ZAP.md`).
- A load run pointed at the wrong URL is the main danger. The guard only knows two hostnames; a renamed or added production host is not covered until `PRODUCTION_HOSTS` is extended.
- Staging with `render.yaml` `autoDeployTrigger: checksPass` and `branch: main` would deploy on every green main. Choose the trigger on purpose.
- The Lab must keep synthetic data only (AGENTS_AND_SKILLS section 8). Copying a production dump into staging breaks the rule and the privacy pages.
- Worker: Render runs the worker as a child process of the free API service (ROADMAP.md). Behaviour of staging with the worker on or off follows [../../03-contracts/events-and-queue.md](../../03-contracts/events-and-queue.md) section 6.

## 11. How to deliver patches back

1. Fetch, then branch from the base the lead names (default: current `origin/main`).
2. Build the work as small commits; docs and tests may be one commit each.
3. Run our gate: `tsc` and `vitest run` for web changes, the pytest subset from the AI-Platform root, and playwright when web code changed. For docs only, say nothing was run in a browser.
4. Produce one patch with `git format-patch`, confirm it applies with `git am` on a detached copy of the named base, and send it to the lead through the parent as an attachment.
5. The builder never merges and never deploys. Any `render.yaml` or workflow change waits for the lead.
6. Say in the report that browser checks, if any, were Chromium 83 emulation and not the phone.

## Not verified

- Whether a Render free staging service plus a Neon branch fit the current free-tier limits.
- That no lab table exists: a text search found none, but the database was not queried.
- The behaviour of the ZAP workflow beyond what `docs/LOAD_AND_ZAP.md` states (the workflow file was not re-read in this pass).
- The directory name `M12-lab-and-release-hardening` is my guess at the lead's slug convention; the lead's structure had not landed on this base.
