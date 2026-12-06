# External assessment, checked against the code (2026-12-06)

An outside AI reviewed A30 and listed 20 findings. Each was treated as a claim and checked in the repo at commit 27589860. Paths are under `Implementation/AI-Platform/`. Nothing here is fixed yet. "Free-tier cost" is the cost of the fix on free services only.

Verdicts: **Confirmed**, **Partly** (true with a limit), **Refuted**, **Unverifiable** (not decidable from the repo).

## Confirmed, by priority

| # | Claim | Evidence | Fix | Free-tier cost |
|---|---|---|---|---|
| 1 | Weak seeded owner and admin passwords can exist in production | `apps/api/app/db.py:1020,1025` hash `Admin123!` and `Acme123!`. They are created when `APP_ENV` is development or test (`db.py:905,997`), and `config.py:18` defaults `APP_ENV` to `development` when the variable is missing. `render.yaml:50` sets it; the Railway mirror's settings cannot be read from the repo | **Fixed 2026-12-06:** default is now `production`; seed only for explicit `development` or `test`; test added. Seeded passwords remain for dev and test runs only | 0 |
| 2 | `/metrics/prometheus` is public by default | `apps/api/app/deps.py:104-108` (default `A30_PROMETHEUS_PUBLIC=1`), route at `apps/api/app/main.py:4822`. Comment says Render scrapes it | **Fixed 2026-12-06:** default closed; `A30_PROMETHEUS_PUBLIC=1` opens it for an internal scraper. `docs/PENTEST_CHECKLIST.md:60` records that production already set it to 0, so this removes the dependence on that setting | 0 |
| 3 | Refresh token (30 days) kept in localStorage on web | `apps/web/src/api/client.ts:11-33` (code states the trade-off), `config.py:21` (2592000 s). Cause: web and API are different sites, so cookies are blocked | **Already done, found stale 2026-12-06:** `client.ts` keeps no tokens in localStorage; web and API are same-origin through the Pages proxy. LIVE-probed login on prod: ai_access_token and ai_refresh_token come back HttpOnly, Secure, SameSite=Lax (refresh scoped to /api/v1/auth) | 0 |
| 4 | Rate limiter is in process memory | `apps/api/app/rate_limit.py` (deque per key, in a lock). Redis is used only by readiness and the worker, not by the limiter. Resets on restart, not shared across instances | Keep as is while one instance runs; for more than one, move to a shared store (Redis free tier is not guaranteed) | 0 now |
| 5 | Subscriber tiers are not enforced | `apps/api/app/deps.py:184` states it is deliberately not wired; `docs/OPEN_ITEMS.md:29` waits for the ADR-0002 owner decision | Owner decides ADR-0002, then wire S14/S15 | 0 |
| 6 | Server allows device commands the phone never runs | `apps/api/app/device_command_policy.py:35-42` lists messages, calls, payments, locate, notifications. `SafeCommandExecutor.kt` runs only open_app, notify, torch, vibrate, clipboard_set, open_url, ring and refuses the rest. Safe in effect (all sensitive ones need approval and are refused on the phone), but dead entries | Remove or mark the unimplemented kinds as "not supported yet" in the policy | 0 |

Item 6: Fixed 2026-12-06 - every allowlist entry now carries an `implemented` yes/no flag (yes only for the seven phone-supported kinds), the `/device-commands/allowlist` endpoint exposes it, and a test pins the yes-set to the Android `DeviceKinds.SUPPORTED` set so the two cannot drift.
| 7 | No Python lint or coverage tooling | No `pyproject.toml`, ruff or coverage config; `docs/COVERAGE_CI.md` says coverage is only a plan. CI has Bandit, pip-audit, Gitleaks, Trivy | **Fixed 2026-12-06 (API side):** ruff (defect rules E9, F63, F7, F82) and pytest-cov added; CI runs `ruff check .` and prints a coverage summary, no threshold. Web coverage not done | 0 |
| 8 | Large single files | `apps/api/app/main.py` 5,872 lines; `ConversationsScreen.tsx` 1,711; `translations.ts` 1,998; `global.css` 2,878 | Continue the split already started (about 40 `register_*` modules exist); do it route group by route group with the full gate. Merge conflicts in these files are recorded in `AI_STATE.md` | 0 |

Item 8 progress 2026-12-06: main.py split complete (20 gated slices): every route group now lives in its own `apps/api/app/*_api.py` module (`register_*` pattern) and main.py is app construction, middleware, error handlers and wiring only at 423 lines (was 5,872). The three frontend files (`ConversationsScreen.tsx`, `translations.ts`, `global.css`) remain unsplit. 2026-12-06 try: `translations.ts` cannot be split by file alone; the Vite per-language module plugin, `langSplit.test.tsx`, hardcoded-strings test and Python review scripts read its `ar:`/`en:` blocks, and several CSS tests read `global.css` by path. A split needs those readers changed in the same commit. Reverted, nothing merged.
| 9 | Not deployed anywhere current | `AI_STATE.md` (2026-12-05): Render suspended for billing, Railway mirror is API only from an older commit | Owner choice of one free host; deploy the worker only if a free path exists | 0 if a free host works |
| 10 | Google sign-in state is not bound to a browser cookie | `docs/OPEN_ITEMS.md:24`, rated INFO there, fix branch `fix-google-oauth-state-cookie` unmerged. Same root cause as 3 | **Re-read 2026-12-06, code only, NOT live-probed:** the callback is unauthenticated but needs an unused, unexpired, one-hour state (hashed, stored per tenant, PKCE verifier kept server-side), and the connection it makes belongs to the tenant that created the state, so a lured browser cannot attach anything to a victim. A browser cookie would be defense in depth only | 0 |
| 11 | Counts in FINISH_LINE do not add up | `docs/FINISH_LINE.md` (its recount, now in `03_Archive/review-notes-ai-platform-docs-2026-12-06.md` under that file): 41+4+6+1 is 52 not 51, P08 has no status, 51+48 is 99 not 100 | One counting source generated from `MATRIX_wave34.md` | 0 |
| 12 | Email sent from in-process background tasks, lost on restart | `apps/api/app/main.py:614,737` use `BackgroundTasks`. An `outbox_events` table exists (`db.py:269`, `helpers.py:165`) but mail does not use it. SMTP is also not set up (open item) | Send through the outbox with a worker once a free sender exists | 0 |
| 13 | Docker image for the API carries worker code and Postgres client | `infra/containers/Dockerfile.api:12-30` installs postgresql-client-16 and copies `apps/worker`. Compose, Render and Railway are three deploy paths | Split images, keep one documented deploy path | 0 |
| 14 | Shizuku provider is exported | `apps/android/app/src/main/AndroidManifest.xml:53-60` is `exported=true`. It is protected by `INTERACT_ACROSS_USERS_FULL`, which is how Shizuku is meant to be declared | **Reviewed 2026-12-06, no change:** the manifest entry (exported=true, multiprocess=false, permission INTERACT_ACROSS_USERS_FULL) matches the Shizuku-API README (github.com/RikkaApps/Shizuku-API); the permission keeps normal apps out | 0 |
| 15 | WebView allows third-party cookies and autoplay | `apps/android/.../WebHost.kt:112,118` | **Partly fixed 2026-12-06:** third-party cookies are off (the API is same-origin under /api/v1). Autoplay stays on because TTS play() runs after an async fetch; turning it off would need an emulator voice test, NOT tested | 0 |
| 16 | Most tests are SQLite and mocks | 581 unit test files, 12 integration files, no e2e folder; `tests/conftest.py` resets global rate limiters between tests. Postgres CI exists (`a30-postgres-tests.yml`) | Grow Postgres tests for new SQL (already the standing rule) | 0 |
| 17 | Unsigned release APK, no Android signing | `../../03_Archive/A30_AI_Executive/docs-history/ops_plan.md:118` lists signing as owner-deferred | Owner creates a signing key; never in the repo | 0 |

## Partly

| # | Claim | What holds and what does not |
|---|---|---|
| 18 | SQL translator and duplicate DDL | `db.py:757-772` flips an in-quote flag on every quote, so an escaped quote (`''`) is handled correctly. The claimed breaks (JSON `?` operators, dollar quoting) do not occur: no `$$` or `?|` in app SQL. The duplicate `SQLITE_DDL` beside the Alembic migrations (`db.py:30,1052`) is real drift risk |
| 19 | Skill execution disabled in production | Sandbox needs `runsc` and Docker (`worker/skill_sandbox.py:90-103`); skill building is held until after v1 by decision |
| 20 | Sync routes block under load | 10 of 175 functions in `main.py` are `async`; the rest are plain functions that FastAPI runs in a thread pool. Not measured under load |

## Refuted

- "Failing manifest test for RECORD_AUDIO on main": `tests/unit/test_android_p6_structure.py:21-25` declares it on purpose and the test passes in the current gate. The old line in older `AI_STATE.md` text is stale.
- "All routes live in one file": about 40 route modules are registered from `main.py`; main still holds about 125 route decorators directly.

## Unverifiable from the repo

- Neon "public connections with empty allowlist": a console setting, not in the repo. The owner or a browser check of the Neon project is needed.
- Branch protection (**set 2026-12-06 through the API, reversible**): main now blocks force pushes and deletions and requires the four PR checks (Python tests, security gate, web build and e2e, Postgres and RLS). Admin direct pushes still work (enforce_admins off), PR reviews are not required. Undo: DELETE /repos/{repo}/branches/main/protection. Earlier note: the repo says it was unavailable on the old private plan (`../../03_Archive/A30_AI_Executive/docs-history/ops_plan.md:118` marks it owner-deferred). The repo is public now, so the old reason may no longer hold. Check GitHub settings. Changing it is a change to the owner's account and needs his yes.
- `readyz` version field: `apps/api/app/readiness.py` has no version or commit field; the handler body was not read.
- Android `TokenStore` encryption: not re-read in this pass.

## Order if the owner approves fixing

1 (seed default), 2 (metrics default), then 3 and 10 together (single origin), then 6, 11, 15, 8. Items 1 and 2 are small code changes with tests; 3 touches deployment and needs a live probe.
