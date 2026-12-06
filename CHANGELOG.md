# Change log

Short, dated, newest first. Every change to the repository structure or to a project's state adds a line here in the same change: date, what, why.

## 2026-12-06
- A30 docs: batch c of the address sweep. Status notes added to the two Render procedures (RENDER_HEADERS_STEP, dev/DEPLOY_CHECKLIST) marking Render suspended; live-URL references updated to the Pages deployment in ENV_VARS_REFERENCE, BACKUP_STATUS, PENTEST_CHECKLIST, GOOGLE_OAUTH_PUBLISH_CHECKLIST, PRODUCTION_DEPLOYMENT_GUIDE, dev/ANDROID_BUILD_GUIDE (release build command), dev/AUTH_FLOW_OVERVIEW, dev/scripts/coldstart_probe and live_probe_unauth. Docs that state render.yaml/code facts, the current-APK descriptions, and dated historical records were left as accurate.
- A30 docs: production-address sweep. Every owner-facing and handover doc now points at the live deployment (Cloudflare Pages web + Railway mirror API, Render marked suspended): QUICKSTART_AR, OWNER_GUIDE_AR, TROUBLESHOOTING_AR, OWNER_SESSION_CHECKLIST, OWNER_PHONE_STEPS_AR (curl blocks gained the browser UA Cloudflare requires, login + devices probed live through the proxy), OPERATOR_RUNBOOK, ANDROID_PHONE_TEST, release/V0_1_USER_GUIDE_AR, WEEKLY_ROUTINE, INCIDENT_QUICK_CARD, HANDOVER_CHECKLIST, PROJECT_STATUS, ACCOUNTS_MAP, AI_STATE (the cross-origin Bearer-only claim corrected: same-origin cookies work since the Pages proxy).
- A30 docs: RUNBOOK_QUICKSTART updated to the current production truth (Pages web + Railway mirror, Render suspended; deploy paths for both; Android build URL via the Pages proxy); 8 dangling "review notes" pointers across 8 docs re-pointed to the archive files that now hold them.
- A30 docs: archived the stale `docs/BOARD.md` lane tracker to `03_Archive/A30_AI_Executive/docs-history/` (owner decision); OPEN_ITEMS corrected: waves 6-8 were assigned and live-probed (not unassigned), Google login-CSRF marked resolved by the nonce binding (47663a8d), Muse row closed.
- A30 docs: archived 16 dated one-time records (wave plans, probe reports, dated audits) from `Implementation/AI-Platform/docs/` to `03_Archive/A30_AI_Executive/docs-history/`; all 30+ references in live docs, code comments and one existence-pinning test re-pointed, links inside the moved files fixed. Why: keep the live docs tree to living documents.
- A30 docs: moved the appended "Review notes" and recount blocks out of 223 files under `Implementation/AI-Platform/` into `03_Archive/review-notes-ai-platform-docs-2026-12-06.md` (unchanged, source heading per block). Why: verification-log filler made the live docs hard to read.
- A30 code: `/api/v1/metrics/prometheus` is now closed by default (needs a session with `usage:read`; `A30_PROMETHEUS_PUBLIC=1` opens it). Tests, env docs and deployment guide updated in the same change (audit item 2).
- A30 code: `APP_ENV` now defaults to `production`; demo accounts only for explicit `development` or `test` (audit item 1). Docs, decision record and test updated in the same change.
- A30: added `AUDIT_BACKLOG_2026-12-06.md`, an outside assessment's 20 claims checked against the code (confirmed, partly, refuted, unverifiable), linked from `AI_STATE.md`. No fixes made yet.
- A30: moved `IMPLEMENTATION_MIGRATION.md` (one-time migration record) to `03_Archive/A30_AI_Executive/`; repointed its three references; replaced the stale "destination is private" line in `ROADMAP.md` with the current public status.
- Added `01_Projects/A30_AI_Executive/LONG_TERM_VISION.md`: the owner's long-term vision (Arabic original, English summary, honest assessment of what is near and what is open research). Labeled not a promise and not currently buildable.
- A30: merged `AI_HANDOFF.md` into `AI_READ_FIRST.md` (now the single entry for any AI); removed the duplicate and fixed links. Why: two overlapping start pages.
- Fixed the OR-40 row in `REQUIREMENTS_COVERAGE.md` (folder list was out of date).
- Added `00_System/Start_Here_Prompt.md`: one paste-ready message (Arabic and English) for any person or AI, pointing to `AGENTS.md` and this log. Why: the owner wants anyone to find the latest state without stale material.
- Workspace reorganized once: one router (`AGENTS.md`), one map (`00_System/Directory_Map.md`), four top folders (`00_System`, `01_Projects`, `02_Knowledge`, `03_Archive`). Why: the owner asked for one clean structure with no repeats or filler.
- Removed folders that held only READMEs (learning, content, automations, decisions) and the redirect stubs `DECISIONS.md` and `00_System/README.md`. Create a folder again only when real content exists.
- Verification-log blocks that were appended to live docs moved unchanged to `03_Archive/review-notes-2026-12-05.md`.
- Muse task queue and chat file moved to `03_Archive/A30_AI_Executive/muse/`.
- Point-in-time A30 reports and index pages with no inbound links moved to `03_Archive/A30_AI_Executive/docs-history/`.
- Repo history rewritten to remove sensitive data; the repository is public by owner decision.
