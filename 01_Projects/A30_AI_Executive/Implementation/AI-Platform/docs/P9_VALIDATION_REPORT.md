# P9 Validation & Gate Status Report

> Pointer: this is the earlier record, from the offline sandbox. The live-deployment record that followed is `03_Archive/A30_AI_Executive/docs-history/P9.1_VALIDATION_REPORT.md`. Keep both: this one still covers the gates it lists; P9.1 covers the live checks.

This report records the exact verification status of every P9 gate in the current execution environment, distinguishing locally executed checks from gates blocked by missing external runtimes/network access.

| Gate | Status | Details & Evidence |
| :--- | :--- | :--- |
| Git Integrity & Branching | **Passed** | `main` untouched at `e2656c6`; `feat/p7-1-sandbox-hardening` at `1e8a2f5`; `feat/p8-defensive-security-soc` at `64f0074`; `feat/p9-production-readiness` branched cleanly. |
| Python Unit, Contract, Security & SOC Tests | **Passed** | `tests/test_platform.py`, `tests/unit/*`, `tests/security/*` (including `test_sandbox_hardening_p7_1.py`, `test_soc_defensive_p8.py`, `test_production_readiness_p9.py`) executed and passed. |
| API Liveness, Readiness, Prometheus & Rate Limiting | **Passed** | Verified `/livez`, `/readyz`, `/api/v1/metrics/prometheus`, `X-Trace-Id`, and HTTP 429 rate-limit enforcement in `test_production_readiness_p9.py`. |
| Production Config, CI/CD, Monitoring & Backup Artifacts | **Passed** | Verified the live repo-root workflow `.github/workflows/a30-source-validation.yml` (the former in-project `ci-cd.yml` was a dead copy GitHub never ran and has been removed), `docker-compose.prod.yml` (`internal: true` backend/sandbox nets, `runsc` on `skill_runner`), `nginx.prod.conf`, Prometheus/Grafana configs, and backup/restore scripts. |
| Live PostgreSQL RLS & pgvector Tests | **Blocked** | Requires live PostgreSQL + pgvector instance (`TEST_POSTGRES_URL` not set in offline sandbox). |
| Real OpenAI / Gemini LLM Smoke Tests | **Blocked** | Requires outbound internet and `OPENAI_API_KEY` / `GEMINI_API_KEY`. |
| Web Production Build (`npm run build`) & Playwright E2E | **Blocked** | Offline environment without `node_modules` / npm registry / Playwright browsers. |
| Android Gradle Build & APK (`assembleDebug`) | **Blocked** | Offline environment without Android SDK / Gradle cache. |
| Live `gVisor (runsc)` / `Firecracker` Sandbox Execution | **Blocked** | `runsc` / `firecracker` / Docker daemon not installed in this VM; fail-closed gate (`503`) verified in `test_sandbox_hardening_p7_1.py`. |
| Live PostgreSQL Backup & Restore Execution | **Blocked** | Requires running PostgreSQL server (`pg_dump` / `pg_restore` against live DB). |

## Review notes (2026-12-05)

Second pass, numbers and dates only (task 200, branch `muse/p3-p9-validation-report`). No body text changed.

- Totals recomputed: 10 gates — 4 Passed, 6 Blocked; 4 + 6 = 10. No percentages anywhere in this file.
- No dates anywhere in this file; the report carries no "as of" date. Last change to the file on main: commit `7b4056c9`, 2026-12-05 03:05 +0300 ("ci: remove dead in-project workflow copies; p9 test checks the live one (N8)").
- Git Integrity row is stale (not corrected here — no replacement SHAs invented): `e2656c6`, `1e8a2f5`, `64f0074` do not exist in this repo (checked against a full clone of all refs on 2026-12-05; the GitHub commit pages also return 404). The branches `feat/p7-1-sandbox-hardening`, `feat/p8-defensive-security-soc` and `feat/p9-production-readiness` do not exist among remote branches. `main` is now at `3211453d` ("MUSE_TASKS: batch 7 (179-228)", 2026-12-05 11:16 +0300), not `e2656c6`. Needs the lead to re-verify or re-date this row.
- HTTP `429` verified: `tests/security/test_production_readiness_p9.py`, `test_02_auth_rate_limiter_enforces_429` (lines 62-73): 3 requests return 401, the 4th returns 429 with code `RATE_LIMITED` and a `Retry-After` header. The "3" is a test-only limit set inside the test.
- HTTP `503` verified in code, not in the cited test: `apps/api/app/main.py:5132-5133` maps `SkillSandboxUnavailableError` to `ApiError(503, "SERVICE_UNAVAILABLE")`, and `apps/skill_runner/main.py:75` raises `HTTPException(status_code=503)`. The cited `tests/security/test_sandbox_hardening_p7_1.py` asserts only the exception (`test_01`) and never contains the literal `503`. The source for the 503 is the API code, not the test file.
- File paths verified live on main: `docker-compose.prod.yml` is `infra/containers/docker-compose.prod.yml`; `nginx.prod.conf` is `infra/nginx/nginx.prod.conf`; the workflow is the repo-root `.github/workflows/a30-source-validation.yml`. The bare filenames in the table are correct names but not repo paths.
- Conflict with `03_Archive/A30_AI_Executive/docs-history/P9.1_VALIDATION_REPORT.md`: its row 2.1 marks the "Skill Sandbox Fail-Closed Gate (503 without runsc/firecracker)" **PASSED**, verified in the same test file, while this report marks live sandbox execution **Blocked**. Same underlying check, different verdicts — needs a lead decision, not a silent edit. P9.1 also supplies counts this report omits (62/62 local tests; 3/3 web; 3/3 Android; 4/4 model router; 2/2 SOC; OpenAPI 3.1, 61+ paths) — flagged only, not imported here.
- No live UI strings in this file; nothing removed or altered.
