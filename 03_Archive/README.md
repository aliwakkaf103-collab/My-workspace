# Archive

This section stores material that is no longer active but may still be useful for reference.

## What belongs here

- Completed or discontinued projects
- Superseded plans and documents worth retaining
- Outdated reference material that may explain past decisions
- Inactive workflows or experiments with historical value

## Archive guidelines

- Archive rather than delete when the material may be useful later.
- Keep the original context and date where possible.
- Add a short note explaining why an item was archived and, when relevant, where its current replacement lives.
- Do not treat archived material as current instructions or active plans.
- Remove duplicates only when the retained canonical copy is clear.
- Never store passwords, API keys, tokens, or other secrets here.

## Current contents

- `A30_AI_Executive/README.md`: index of the archived A30 material below.
- `A30_AI_Executive/AI_HANDOFF_history_to_2026-12-01.md`: the old 74k-character A30 handoff (deployment and PR checkpoints). Replaced by the short `01_Projects/A30_AI_Executive/AI_HANDOFF.md` and `AI_STATE.md`.
- `A30_AI_Executive/A30_README_status_and_deployment_log_to_2026-12-01.md`: dated status and deployment sections removed from the A30 README.
- `A30_AI_Executive/Repository_History/`: Git bundle of the old AI-Platform repository and PR patches (provenance).
- `A30_AI_Executive/muse/`: the task queue and chat file of the outside helper (Muse), stopped on 2026-12-06 by the owner's order. History only.
- `review-notes-2026-12-05.md`: verification logs and flags that helper reviews had appended to the live documents, moved here unchanged on 2026-12-06.
- `A30_AI_Executive/IMPLEMENTATION_MIGRATION.md`: the one-time record of copying the AI-Platform source into this workspace (2026-12-01), moved here on 2026-12-06. History only; its relative links are not maintained.
- `review-notes-ai-platform-docs-2026-12-06.md`: the same kind of review blocks taken out of 223 docs under `Implementation/AI-Platform/` (about 590 KB), moved unchanged with a source heading per block.
- `A30_AI_Executive/docs-history/` (2026-12-06 additions): 16 dated one-time records moved out of the live `Implementation/AI-Platform/docs/` tree - wave plans and probe reports (ops_plan, WAVE9_CANDIDATES, PROBE_wave5_8_2026-12-04, PG_SWEEP_WAVE15_2026-12-05, MATRIX companions), dated audits (AR_RTL_AUDIT_2026-12-04, LIVE_AUDIT_2026-12-05, FLAKY_TEST_AUDIT_B087, B064/B066 reviews, counts-reconciliation, rls-audit-7-tables, RLS_EMAIL_LOGIN_CODES_FINDING, CALENDAR_READONLY_SPIKE, GATE_E2E_SUBSET_B088, P9_VALIDATION_REPORT, P9.2_PRODUCTION_BLOCKERS_AND_PATCHES). Work recorded in them is complete or superseded; links inside them were re-pointed at the move.
- `A30_AI_Executive/docs-history/BOARD.md`: the stale lane tracker kept "until the owner decides"; the owner decided on 2026-12-06 (nothing stale in the repo).
- `A30_AI_Executive/complete-ai-platform-migration.yml`: the one-time migration workflow, no longer run.
- `a30-gitlab-ci-archived-2026-12-05.yml`: the root `.gitlab-ci.yml` (free-tier GitLab CI for A30). Archived 2026-12-05 because GitLab pipelines are blocked for the owner (phone verification; Syria is not in GitLab's country list — see `01_Projects/A30_AI_Executive/AI_STATE.md`); the local gate `scripts/pre_push_gate.sh` is the standing check. Restore to the repo root if GitLab access is ever unblocked.

All archived 2026-12-02 except where a newer date is noted.


_Last verified: 2026-12-06_
