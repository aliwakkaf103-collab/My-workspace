# A30 AI Executive — AI Handoff and Continuation Guide

**Canonical workspace:** My-workspace  
**Executable source snapshot:** `Implementation/AI-Platform/`  
**Captured source branch:** `fix/p9-3-bandit-render-bind`  
**Captured source commit:** `45021654a09f3b23c3fd619234d4585a2730a95d`  
**Capture date:** 2026-11-30 UTC

## Mandatory start sequence

1. Read repository-root `AGENTS.md`, `README.md`, and `00_System/Rules.md`.
2. Read this folder's `README.md`, `PROJECT_HISTORY.md`, `DECISIONS.md`, `ROADMAP.md`, `TRACEABILITY.md`, `REQUIREMENTS.md`, `ARCHITECTURE.md`, `MASTER_ARCHITECTURE.md`, `AGENTS_AND_SKILLS.md`, `DATA_AND_API_CONTRACTS.md`, `UX_AND_COMMUNICATION.md`, `BUSINESS_AND_RESOURCE_GOVERNANCE.md`, `SECURITY.md`, and `VALIDATION.md`.
3. Read `IMPLEMENTATION_MIGRATION.md` and the implementation's own `README.md`.
4. Treat `Implementation/AI-Platform/` as the executable source baseline. It is the advanced P9.3 source plus PR #10 changes. Do not rebuild from V5 or from scratch.
5. Inspect source, tests, migrations, CI, Docker/Compose, Render config and validation evidence before changes. Keep modifications small, tested and documented.

## What was copied

The source Git tree at the captured commit contains 147 file blobs. All 147 now exist in the destination with original relative paths and file modes. A recursive comparison confirms 147 exact path/mode/Git-blob-SHA matches, zero missing files, and zero mismatches. All six source ZIP archives are present. The original source Git history is preserved in `Implementation/Repository_History/AI-Platform-full-history.bundle` (12 branches, 0 tags), and the bundle passed a clean mirror-clone and `git fsck --full` restore test.

Included areas:
- `apps/api`: FastAPI API, authentication/session, database, provider and policy controls.
- `apps/worker`: queue worker, agents, document handling, SOC and sandbox.
- `apps/web`: React + TypeScript console.
- `apps/android`: native Kotlin/Jetpack Compose client.
- `apps/skill_runner`: skill runner.
- `packages/`: contracts, domain, policies, providers and tool gateway.
- `migrations/`: Alembic and SQL migrations.
- `tests/`: unit, integration and security tests.
- `infra/`: containers, Compose, backup/restore, monitoring and runtime checks.
- `docs/`: API, deployment, recovery, security, traceability and ADR docs.
- `render.yaml`, OpenAPI, environment template and GitHub workflows.

A root-level CI workflow, `.github/workflows/a30-source-validation.yml`, runs the source tests from this nested path when A30 files change. Its initial attempt (46313844381) failed before steps started, but the subsequent canonical workspace run [46314189666](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46314189666) completed successfully with all six jobs passing: Python tests, dependency/secret/container security, web production build and Playwright E2E, Android unit tests and APK build, PostgreSQL migrations and tenant RLS integration, and workspace source validation. This validates the tested source snapshot, not full production acceptance.

## Historical changes

Full PR patch files are preserved under `Implementation/Repository_History/` for PRs #7–#10. The portable `AI-Platform-full-history.bundle` in the same folder preserves all 12 source branch heads and the original commit graph (0 tags existed); a clean mirror clone and Git integrity check passed. Branch heads and PR states are documented in `IMPLEMENTATION_MIGRATION.md`. The current P9.3 + PR #10 snapshot is the active source; the old `main` branch is only the V5 delivery baseline.

## Verified state at capture

- PR #10 fixes: line-scoped Bandit B104 exception for the intentional Render container bind; Android release URL targets `https://a30-ai-platform-api.onrender.com/api/v1/`.
- PR run `46309571719`: Python, PostgreSQL/RLS, web/Playwright, Android, pip-audit, Bandit, Gitleaks and Trivy all succeeded; PR Release Gate skipped by design.
- Push run `46309566915`: Android, PostgreSQL/RLS, web/Playwright, Python, security scans, Gemini live smoke and Production Release Gate all succeeded.
- Canonical My-workspace run `46314189666`: all six validation jobs succeeded from the nested source copy.
- Archival migration run [46329196429](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46329196429): transferred the final three ZIPs, verified all 147/147 source blobs, created and restore-tested the source-history bundle and full My-workspace Git bundle, and uploaded a complete backup artifact (expires 2027-02-28).
- PR #10 remains open and unmerged.
- Render hosts prototype web/API/PostgreSQL/Redis. Worker remains co-hosted in API; independent worker planning stopped at `need_payment_info`; no paid worker created.
- Free API can sleep; PostgreSQL free plan expiry shown as 2026-12-24; Redis persistence disabled.
- Android release signing and actual Galaxy A30 device acceptance remain incomplete.

## Live infrastructure dependency

The current Render API and static site are still configured to deploy from the former AI-Platform repository, branch `delivery/p9-3-provider-startup-guard`; the API uses the repository root and the static site uses `apps/web`. The Render Blueprint also points to AI-Platform (`feat/render-background-worker-gemini`, `render.yaml`). Copying the source into My-workspace does not retarget those services. Do not delete the old repository until Render deployment ownership is migrated or the loss of automatic deploys is explicitly accepted.

## Rules for every AI

- Do not ask the owner to repeat decisions already recorded.
- Do not start from scratch or substitute V5 for P9.3.
- Do not mix A30 with the separate Image_to_PDF project.
- Do not invent CI results, deployment state, secrets, billing, or device acceptance.
- Never commit real secrets; use templates and user-managed secret stores.
- Do not spend money, create paid infrastructure, rotate production credentials, alter production data, or perform destructive production actions without exact approval.
- Make reviewable changes, run relevant tests/security gates, and update the existing project records.
- If an external service or credential is unavailable, record the exact blocker and continue independent work.

## Operating source

My-workspace now contains the A30 design, project history, decisions, validation records and the executable source snapshot. New work must be made in this workspace copy. The historical AI-Platform repository must not be deleted until the deletion checklist in `IMPLEMENTATION_MIGRATION.md` passes.