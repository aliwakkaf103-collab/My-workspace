# A30 docs index: where to look

For a new AI or person. Read in this order, then jump by need.

## Start here (10 minutes)
1. Repo root `AGENTS.md` (rules for the whole repo; A30 is the one allowed build project).
2. `01_Projects/A30_AI_Executive/AI_READ_FIRST.md`, then `01_Projects/A30_AI_Executive/AI_STATE.md` (truth about what works), `01_Projects/A30_AI_Executive/AI_DECISIONS.md` (settled decisions, do not reopen), `01_Projects/A30_AI_Executive/AI_PERSONA.md` (who the owner is and how he talks).
3. This page, then `docs/PROJECT_STATUS.md` (what is live, done, and still open), then `docs/OPEN_ITEMS.md` (what to do next).

## By need
| I want to... | Read |
|---|---|
| Know what is live-tested vs not | `01_Projects/A30_AI_Executive/AI_STATE.md`, `docs/MATRIX_wave34.md` |
| Know what is left to finish | `docs/OPEN_ITEMS.md`, `docs/FINISH_LINE.md` (11 yes/no checks) |
| Verify v1 is complete | `docs/V1_ACCEPTANCE.md` (every v1 feature, exact live check, status) |
| See what comes after v1 | `docs/POST_V1_PLAN.md` (ordered milestones, libraries, risks, effort ranges) |
| See the plan for waves 5 to 8 | `docs/ops_plan.md` (100 ops, S/W/P ids, specs) |
| Release notes, changelog, v1 announcement checklist | `docs/release/README.md` (index of every file in that folder) |
| Handover pack: start page for the owner (v0.1) | `docs/release/V0_1_HANDOVER_PACK_AR.md` |
| See the honest known limits of v0.1 | `docs/release/V0_1_KNOWN_LIMITS.md` |
| Owner handover guide (Arabic, plain words) | `docs/OWNER_GUIDE_AR.md` |
| Saturday phone test (14 steps) and honest works/off list | `docs/release/V0_1_PHONE_TEST_AR.md`, `docs/release/V0_1_WORKS_AND_OFF_AR.md` |
| FAQ for first users (Arabic) | `docs/FAQ_AR.md` |
| Fix a problem (Arabic) | `docs/TROUBLESHOOTING_AR.md` |
| Give a first non-technical user a start (Arabic, 10 minutes) | `docs/QUICKSTART_AR.md`, then `docs/USER_GUIDE_AR.md` |
| Run, test, deploy, probe | `docs/RUNBOOK_QUICKSTART.md`, then `docs/OPERATOR_RUNBOOK.md` (Arabic, daily operation) |
| Deploy to a fresh host | `docs/PRODUCTION_DEPLOYMENT_GUIDE.md` (Docker/self-host path; the live site runs on Render free) |
| Back up or restore the database | `docs/DISASTER_RECOVERY.md`, `scripts/neon_backup.py` |
| Operate the live site (health, logs, rollback, key rotation, restore) | `docs/OPERATIONS_RUNBOOK.md` |
| Run the API on a mirror host while Render is suspended | `docs/MIRROR_HOSTING_RUNBOOK.md` |
| Know the free-tier limits and monitoring | `docs/FREE_TIER_LIMITS_AND_MONITORING.md` (free tier only) |
| Set or change the support contact (Help & Support screen) | `docs/SUPPORT_CONTACT_SETUP.md` |
| Set security headers on Render | `docs/RENDER_HEADERS_STEP.md` (paste four security headers in the Render dashboard) |
| Understand the architecture | `01_Projects/A30_AI_Executive/ARCHITECTURE.md` (canonical), `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md` (25 engines), `docs/images/A30_Project_Map.png` (one-page picture, dated 2026-12-03) |
| Understand security | `01_Projects/A30_AI_Executive/SECURITY.md`, `docs/SECURITY_SOC_ARCHITECTURE.md`, `docs/SANDBOX_AND_OAUTH.md` |
| Know the API | `docs/API_REFERENCE.md`, `docs/API_ENDPOINTS.generated.md`, `openapi.yaml` |
| Know why something was decided | `01_Projects/A30_AI_Executive/AI_DECISIONS.md` (U-001.. user decisions, ADR-025.. engineering) |
| Know product scope | `01_Projects/A30_AI_Executive/REQUIREMENTS.md`, `01_Projects/A30_AI_Executive/ROADMAP.md`, `01_Projects/A30_AI_Executive/TRACEABILITY.md` |
| Review Arabic strings | `docs/AR_REVIEW.md` |
| Find the Arabic-English glossary (one term per concept) | `docs/GLOSSARY_AR_EN.md` |
| Work on Android | `apps/android/`, finish-line items 1 to 3, `docs/ANDROID_PHONE_TEST.md` (first-run phone checklist), `docs/ANDROID_RELEASE_SIGNING.md` (signing plan, placeholders only) |
| Product analytics / browser tests | `docs/POSTHOG_INTEGRATION.md`, `docs/BROWSER_AUTOMATION.md` |

## Code layout (`Implementation/AI-Platform/`)
- `apps/api` FastAPI `/api/v1`; `apps/worker` task runner and outbox; `apps/web` React + TypeScript, Arabic RTL; `apps/android` WebView app (v2.1.0); `apps/skill_runner`.
- `packages/` domain, contracts, policies, providers. `migrations/` Alembic (current head: the newest numbered file in `migrations/versions/`). `infra/` containers and monitoring. `scripts/` gate, smoke, backup, deploy helpers. `render.yaml` Render config.

## Trust order when documents disagree
the owner's chat words > `01_Projects/A30_AI_Executive/AI_STATE.md` > `01_Projects/A30_AI_Executive/AI_DECISIONS.md` > everything else. Older docs (P9.x reports, parts of the human docs) were written with aspiration and may describe plans as fact. The archived history is in `07_Archive/A30_AI_Executive/` and is not current state.

## Housekeeping rules
Facts go in `01_Projects/A30_AI_Executive/AI_STATE.md` with date and method. Decisions go in `01_Projects/A30_AI_Executive/AI_DECISIONS.md`. Open work goes in `OPEN_ITEMS.md`. Do not add dated checkpoints to README or this index. Never commit secrets.

## Review notes (2026-12-05)

Links-only second pass (task 150). Every file path, folder and URL named above was checked live against main at 3211453d on 2026-12-05: each named file returned HTTP 200 from raw.githubusercontent.com, each named folder returned HTTP 200 on its GitHub tree page.

- Fixed: bare `AI_STATE.md` and `AI_DECISIONS.md` in "Trust order" and in "Housekeeping rules" were plainly wrong — no such files exist under `docs/` (both return 404 there). The real files live at `01_Projects/A30_AI_Executive/AI_STATE.md` and `01_Projects/A30_AI_Executive/AI_DECISIONS.md`.
- Not decided: the "dated 2026-12-03" claim for `docs/images/A30_Project_Map.png` — the file exists, but its date could not be verified (GitHub API rate-limited, 403; the commits page gave no date). The "v2.1.0" Android version, the "100 ops" count for `docs/ops_plan.md`, the "11 yes/no checks" for `docs/FINISH_LINE.md`, and the "U-001.." / "ADR-025.." ranges are claims, not links, and were not re-verified in this pass.
