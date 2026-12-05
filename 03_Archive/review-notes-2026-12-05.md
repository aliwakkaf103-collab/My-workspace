# Review notes moved out of the live docs (2026-12-05)

These verification logs and flags were appended to many documents by helper reviews. They were moved here unchanged when the workspace was reorganized, so the live documents hold only their real content. Each section names its source file. Nothing here is current state; use the source documents and `AI_STATE.md` for that.


## Source: `00_System/Build_Lessons.md`

## Review notes (2026-12-05)

- No typos found: full read plus a scan for common misspellings, double spaces, and trailing whitespace (the two-space line endings are intentional Markdown hard breaks). No spellchecker is installed in this environment, so the check was manual.
- No Arabic wording in this file, so no Arabic wording change was made. `arCopy.test.ts` was read first, as required, before any wording decision.
- Structure: the entries dated 2026-11-30 (Gitleaks false positive) and 2026-12-01 (duplicate imports; JSX wrapper closure) sit after the "Reusable pre-build checklist", "Evidence quality", and the closing "Update this file whenever..." line, outside the "Lessons learned" section. Suggested follow-up (owner decision, not applied here): move those two entries under "Lessons learned" in chronological order so the closing line is last again.
- Format inconsistency: the 2026-11-29 entry groups two failures under one date heading with numbered sub-items, while the later entries use one date heading per failure. No content change made; a consistent one-heading-per-failure layout is suggested for future entries.
- Evidence quality: the "Confirmed / Likely / Unknown" taxonomy is defined but no entry carries one of those labels. Suggested follow-up: tag each entry with its evidence level, or drop the taxonomy if it will not be used.
- Verified live against main (base 68c3855): `CoreScreens.tsx` has a single import block (lines 1-16, one `import React`, no duplicates), confirming the 2026-12-01 duplicate-import fix is present; the `StateBanner` conditionals in `KnowledgeAndGovernanceScreens.tsx` (lines 206-208) are all closed with `/>}`, confirming the JSX wrapper fix; `.github/workflows/image-to-pdf-android.yml` exists and its upload step points at `01_Projects/Image_to_PDF/AndroidApp/app/build/outputs/apk/debug/app-debug.apk`; all eight CI run links named in the file resolve (HTTP 200).
- Not re-verified, left unchanged: the Gitleaks entry's "all six validation jobs" count and the 2026-11-29 entry's "user installed and tested the app on a phone" report — the run pages resolve, but job-level detail was not checked from this environment. Run numbers and links were not changed, per scope.


## Source: `00_System/Directory_Map.md`

## Review notes (2026-12-05)

### Workspace reorganization pass (branch `reorg/2026-12-05-workspace-navigation`)

- Added `chat-samples/` to the table with its purpose (previously reported as unmapped below); its purpose is now documented in `chat-samples/README.md`.
- Noted the archival of the root `.gitlab-ci.yml` to `07_Archive/a30-gitlab-ci-archived-2026-12-05.yml`. Grounds: `01_Projects/A30_AI_Executive/AI_STATE.md` records that GitLab pipelines are blocked for the owner (phone verification; Syria not in GitLab's country list) and that the local gate `scripts/pre_push_gate.sh` is the standing check. Nothing in the repo references `.gitlab-ci.yml` (grep, 2026-12-05), and GitHub Actions ignores it.

### Earlier notes from 2026-12-05

- Verified live on `main` (2026-12-05): every folder named in the table above exists — `00_System/`, `.github/workflows/`, `01_Projects/`, `01_Projects/A30_AI_Executive/`, `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`, `01_Projects/Image_to_PDF/`, `02_Knowledge/`, `02_Knowledge/Prompt_Library/`, `03_Learning/`, `04_Content/`, `05_Automations/`, `06_Decisions/`, `07_Archive/`. No listed folder is missing. Source: GitHub tree page for each path on `main` (HTTP 200).
- Earlier note, now resolved: `chat-samples/` was reported as a new top-level folder with no stated purpose. Its purpose is documented in `chat-samples/README.md` and it is now in the table above.
- No other new top-level folders: the live root listing shows only the folders in the table plus `chat-samples/`.
- Reserved folders `03_Learning/`, `04_Content/`, `05_Automations/`, `06_Decisions/` each contain only a `README.md`, matching "Reserved, no content yet". Source: live tree pages for each path (HTTP 200).
- `07_Archive/A30_AI_Executive/` still holds the old handoff history, the status/deployment log to 2026-12-01, the one-time migration workflow, and `Repository_History/`, matching the map's examples. Source: live tree page `07_Archive/A30_AI_Executive` on `main` (HTTP 200).

_Last verified: 2026-12-05_


## Source: `01_Projects/A30_AI_Executive/AGENTS_AND_SKILLS.md`

## Review notes (2026-12-05)

Review of `AGENTS_AND_SKILLS.md` against live `main` (base commit 68c3855 per task brief).
No body text was rewritten; findings are listed here. Sources were checked live on
2026-12-05 before any finding was recorded. No Arabic wording was changed: this file
contains no Arabic strings, and `apps/web/src/i18n/arCopy.test.ts` was read first
(it governs `translations.ts` Arabic copy only).

### 1. Unclear sentences (suggested wording, not applied)

- §1 "the Task/Agent engines dispatch" — there is no component called "Task/Agent
  engines". The canonical names are "Task Orchestrator" (`ARCHITECTURE.md` §3) and
  "Agent Orchestration Engine" (`MASTER_ARCHITECTURE.md` engine 02). Suggested:
  "the Task Orchestrator and the Agent Orchestration Engine dispatch".
- §1 "the Governance Engine authorizes" — the canonical name is "Permission &
  Governance Engine" (`MASTER_ARCHITECTURE.md` engine 05; `ARCHITECTURE.md` §3 calls
  the service "Permission & Approval Service"). Suggested: "the Permission &
  Governance Engine authorizes".
- §5 "The Supervisor detects timeouts, low confidence, inconsistent outputs, and
  repeated failures." — "Supervisor" is not defined anywhere in this file. In the
  design docs the supervision function belongs to the Agent Orchestration Engine
  (`MASTER_ARCHITECTURE.md` engine 02: "supervise"). In the implementation it exists
  as the `supervisor_findings` table (`migrations/versions/0037_agent_registry_m7.py`)
  and the "Agent oversight" panel (`apps/web/src/i18n/translations.ts`,
  `supPanelTitle` / `supPanelFindings`). Suggested: name it "the Supervisor
  (supervision function of the Agent Orchestration Engine)" on first use.
- §6 "the first security agent does not self-certify" — the antecedent is unclear.
  It means the Cyber Defense Agent, the first of the three roles listed in §6.
  Suggested: "the Cyber Defense Agent does not self-certify".

### 2. Named agents and skills — existence check (live main)

- Central Intelligence Core — exists in design docs (`ARCHITECTURE.md` §2/§3;
  `MASTER_ARCHITECTURE.md` engine 01). No single code module of that name.
- Task Orchestrator — exists (`ARCHITECTURE.md` §3); see renamed list for the
  `MASTER_ARCHITECTURE.md` name.
- Supervisor — exists in implementation (`supervisor_findings` table, migration 0037;
  "Agent oversight" panel, `translations.ts` `supPanel*` keys). Not named in
  `ARCHITECTURE.md` / `MASTER_ARCHITECTURE.md` / `REQUIREMENTS.md`.
- Security Auditor, Incident Response Agent, Security Operations Center — named in
  `REQUIREMENTS.md:30`; no matching module found in `apps/api/app/services/`.
- Cyber Defense — exists as engine 17 "Cybersecurity / A30 Cyber Defense"
  (`MASTER_ARCHITECTURE.md`) and "Cyber Defense / SOC" (`ARCHITECTURE.md` §3).
- Skill Foundry — exists: `ARCHITECTURE.md` §3, `REQUIREMENTS.md:27` and
  `REQUIREMENTS.md` FR-14, and in the web UI (`apps/web/src/foundry/SkillFoundryPanel.tsx`).
- Self-Development Lab — named in `REQUIREMENTS.md:27` and FR-14; merged with Skill
  Foundry in `ARCHITECTURE.md` §3 (see renamed list).
- §2 baseline roster (14 specialist agents) — design-only. The live agent catalog
  (`apps/api/app/services/agent_presets.py`) has only four presets: Planner,
  Researcher, Writer, Reviewer. Only "Research" has a near-match (preset "Researcher").
  The file itself states the table "is the baseline roster, not a closed list", so
  this is a design/implementation gap, not an error in the file.
- §9 data entities — confirmed in `DATA_AND_API_CONTRACTS.md` ("Agents and skills"
  section): agents, agent_versions, agent_capabilities, agent_permissions,
  agent_assignments, agent_messages, agent_evaluations, skills, skill_versions,
  skill_dependencies, skill_tests, skill_approvals, skill_deployments; `audit_events`
  appears in the same file's security section. Live code uses `agent_definitions`
  (migration 0001, per the 0037 docstring) as the registry table, not `agents`.
  Not in `DATA_AND_API_CONTRACTS.md`: skill_permissions, development_proposals,
  development_runs, evaluation_results, sandbox_runs, artifacts (the file lists
  `task_artifacts` instead). Missing from §9 but present in code: `supervisor_findings`
  (migration 0037).

### 3. Renamed names (doc name -> canonical / live name)

- Governance Engine -> Permission & Governance Engine (`MASTER_ARCHITECTURE.md` engine 05)
- Task/Agent engines -> Task Orchestrator + Agent Orchestration Engine
  (`ARCHITECTURE.md` §3; `MASTER_ARCHITECTURE.md` engine 02)
- Task Orchestrator -> Task Lifecycle Manager (`MASTER_ARCHITECTURE.md` engine 03;
  same responsibility, different name)
- Supervisor -> supervision function of the Agent Orchestration Engine
  (`MASTER_ARCHITECTURE.md` engine 02); implemented as `supervisor_findings` and the
  "Agent oversight" panel
- QA / Evaluation -> AI Evaluation & Quality Assurance (`MASTER_ARCHITECTURE.md` engine 10)
- Integration Engineer -> API & Integration Intelligence (`MASTER_ARCHITECTURE.md` engine 11)
- File & Document -> File, Document & Digital Asset Intelligence
  (`MASTER_ARCHITECTURE.md` engine 19)
- Business & Opportunities; Project Management -> Project & Business Intelligence
  (`MASTER_ARCHITECTURE.md` engine 14)
- Communication -> Communication & Digital Interaction (`MASTER_ARCHITECTURE.md` engine 12)
- Phone & Device -> Execution & Device Engine / Device Agent (`ARCHITECTURE.md` §3;
  `MASTER_ARCHITECTURE.md` §2)
- Research -> Knowledge Research & Intelligence (`MASTER_ARCHITECTURE.md` engine 07);
  live preset is "Researcher" (`agent_presets.py`)
- Skill Foundry + Self-Development Lab -> "Skill Foundry / Development Lab", one merged
  row (`ARCHITECTURE.md` §3)
- Security Operations Center -> "Cyber Defense / SOC", one merged row (`ARCHITECTURE.md` §3)
- skill_rollbacks (§9) -> rollback_records (`DATA_AND_API_CONTRACTS.md`)
- agents (§9 entity) -> agent_definitions table (migrations 0001, per 0037 docstring)

### 4. Open items

- Owner decision needed: which canonical name wins for the §1 dispatch sentence and
  for "Governance Engine" — `ARCHITECTURE.md` is canonical over `MASTER_ARCHITECTURE.md`
  per that file's own header, but `ARCHITECTURE.md` §3 uses "Permission & Approval
  Service" while `MASTER_ARCHITECTURE.md` uses "Permission & Governance Engine".
- The §2 roster vs the live four-preset catalog (Planner, Researcher, Writer, Reviewer)
  is a design/implementation gap for the lead to confirm, not a wording fix.
- GitHub API was rate-limited at check time (limit 0 remaining, reset 08:15 UTC
  2026-12-05), so existence checks used raw file fetches and GitHub web tree pages
  instead of the API tree; no `git clone` was used.


## Source: `01_Projects/A30_AI_Executive/AI_HANDOFF.md`

## Review notes (2026-12-05)

Clarity pass against `AI_STATE.md` (live main, base 68c3855). No content
rewrites made: no clear typos were found, and the page states no deployment,
commit or test numbers of its own to correct.

- No direct disagreements with `AI_STATE.md`: the page's rules agree with it
  (free tier only; never claim untested success; never commit real secrets;
  executable source `Implementation/AI-Platform/`).
- Stale stamp (listed, not rewritten — not a typo): `_Last verified:
  2026-12-02_` predates the `AI_STATE.md` UPDATE blocks of 2026-12-04
  ~01:55 and 2026-12-05 ~03:30 (+03) (deployed main `aab4f7b0`). Lead to
  decide whether to refresh the stamp.
- "74,000-character" archive: verified live — the archived file is 73,980
  bytes (HTTP 200, 2026-12-05), so the figure is a correct rounding.
- All 10 links verified live (HTTP 200, 2026-12-05): repo-root `AGENTS.md`,
  `AI_READ_FIRST.md`, `AI_STATE.md`, `AI_DECISIONS.md`, `AI_PERSONA.md`,
  `README.md`, `IMPLEMENTATION_MIGRATION.md`, `ROADMAP.md`,
  `ARCHITECTURE.md`, `VALIDATION.md`, and the archive file
  `07_Archive/A30_AI_Executive/AI_HANDOFF_history_to_2026-12-01.md`.
- "Do not substitute V5 for P9.3" and "Do not mix A30 with the separate
  Image_to_PDF project": `AI_STATE.md` mentions neither V5/P9.3 nor
  Image_to_PDF, so these rules are neither confirmed nor contradicted by it;
  no change.
- Cross-check (outside the `AI_STATE.md` comparison): `README.md` confirms
  itself as the document index and `AI_STATE.md` as the single source of
  state, which matches this page. Minor: `README.md` says archive history
  runs "up to 2026-12-02" while this page and the archive filename say
  2026-12-01 — left for the lead, no change made.
- Arabic: `apps/web/src/i18n/arCopy.test.ts` was read first; this file
  contains no Arabic wording, so no Arabic decisions were needed.


## Source: `01_Projects/A30_AI_Executive/AI_READ_FIRST.md`

## Review notes (2026-12-05)

Task 85 (link check, branch `muse/ai-read-first-review`): every file this document names was checked live against branch `main` (base commit 68c3855) via raw.githubusercontent.com on 2026-12-05. All returned HTTP 200; no broken names found.

Files named directly in this document (all exist):
- `AI_STATE.md`
- `AI_DECISIONS.md`
- `AI_PERSONA.md`
- `Implementation/AI-Platform/docs/INDEX.md`
- `Implementation/AI-Platform/docs/OPEN_ITEMS.md`
- `README.md`
- `ROADMAP.md`
- `ARCHITECTURE.md`

Files in the wider set indexed in `README.md` (all exist):
- `AGENTS_AND_SKILLS.md`
- `AI_HANDOFF.md`
- `BUSINESS_AND_RESOURCE_GOVERNANCE.md`
- `DATA_AND_API_CONTRACTS.md`
- `DECISIONS.md`
- `MASTER_ARCHITECTURE.md`
- `PROJECT_HISTORY.md`
- `REQUIREMENTS.md`
- `SECURITY.md`
- `TRACEABILITY.md`
- `UX_AND_COMMUNICATION.md`
- `VALIDATION.md`
- `SECURITY.md` at the repo root (named in `README.md` as `../../SECURITY.md`)

Broken names: none.

No Arabic wording was changed in this task, so no Arabic copy decision was needed. `arCopy.test.ts` was read first per the task rules (live fetch from `main`, HTTP 200, 105 lines).


## Source: `01_Projects/A30_AI_Executive/ARCHITECTURE.md`

## Review notes (2026-12-05)

- Internal references verified live 2026-12-05 (HTTP 200 from raw.githubusercontent.com, branch main, base commit 68c3855): `MASTER_ARCHITECTURE.md` (contains "25 engines", matching section 2 "full 25-engine tree") and `DATA_AND_API_CONTRACTS.md`.
- External references in section 9 verified live 2026-12-05 (all HTTP 200 after redirects): Android background execution limits, Shizuku setup guide, Android VirtualDisplay API, Docker Compose production guidance, Temporal production deployment, NATS JetStream concepts, Keycloak documentation, OWASP ASVS, OWASP MASVS.
- No typos found on a full read; no content was changed.
- `arCopy.test.ts` was read first per the task instructions; this file contains no Arabic copy, so no Arabic wording decision arose.
- Left unchanged, unverified: the "P9.3" implementation-status label in the header — no checked source in the referenced files confirms that label; it is not a typo, so it is left as-is for the owner/lead.


## Source: `01_Projects/A30_AI_Executive/BUSINESS_AND_RESOURCE_GOVERNANCE.md`

## Review notes (2026-12-05)

- Scope of this pass: clarity; check that nothing in this document promises spending or paid tiers (project is free tier only). No content was rewritten except the §5 wording fix below; findings are listed here.
- §5 wording fix (checked source: `apps/api/app/services/budget.py` at base 68c3855): the old line "Paid usage is denied by default until a budget/provider policy is explicitly configured" did not match live code — `get_or_create_budget()` auto-creates a default tenant budget of $10/day and $200/month when none exists, so metered model usage is allowed up to that cap without explicit configuration. The sentence now says purchases/subscriptions/paid-service sign-ups are denied by default, and metered usage is capped by the (default) tenant budget and blocked above it. A new bullet states the free-tier-only rule.
- Free-tier-only verified (checked source: `Implementation/AI-Platform/docs/FREE_TIER_LIMITS_AND_MONITORING.md`, "Rule: nothing paid", all services listed as free plans). No Stripe, payment, or checkout code exists in the repo tree at base 68c3855 (tree search for stripe/checkout/payment found nothing).
- §8 "Budget caps block further paid usage when reached" verified (checked source: `apps/api/app/services/budget.py`, `check_budget_before_execution()` raises `BudgetExceededError` when daily or monthly spend plus estimated cost exceeds the cap). §5 "Hard limits ... enforced server-side" verified for budget limits by the same function.
- §5 "emergency kill switches must be enforced server-side": no kill-switch or emergency-stop code was found in the repo tree at base 68c3855 (tree search for kill-switch/emergency found nothing). The sentence is a requirement, not a claim that one exists, so no change was made; implementation is an open item.
- §7 performance SLO candidates ("sub-second to roughly two-second acknowledgement"): the document already labels these pilot SLO candidates, not guarantees, so no change was made. Note for the record: on the live free tier a cold Render service takes 10-45 s for the first request (checked source: `FREE_TIER_LIMITS_AND_MONITORING.md`), so sub-second acknowledgement is only achievable while the service is warm.
- No spending promise found: §2 steps 5-6 ("estimate the required budget", "prepare a procurement or configuration proposal") and §3/§4 cost tracking are proposals and records only, gated by the approval steps (§2 steps 7-8, §4 step 5). §2 "It cannot silently upgrade infrastructure or sign up for paid services" is consistent with the free-tier rule.
- §8 "Revenue/expense reports distinguish verified records from forecasts" is consistent with live code (`usage_records.is_actual` in `budget.py`; `apps/api/app/cost_forecast.py` exists in the tree). Not re-verified end to end; no change made.
- Arabic wording: `apps/web/src/i18n/arCopy.test.ts` was read before this pass as required. This document contains no Arabic strings, so no Arabic wording decision arose.
- Open items: (1) implement or confirm the server-side emergency kill switch referenced in §5; (2) confirm the §7 SLO candidates against warm-service measurements before treating them as targets.


## Source: `01_Projects/A30_AI_Executive/DATA_AND_API_CONTRACTS.md`

## Review notes (2026-12-05)

Task 88 — data API contracts review (branch `muse/data-api-contracts-review`).
Checked each of the 54 endpoints named in section 5 against
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/docs/API_REFERENCE.md`
(live, main @ 68c3855) and, as a second source,
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/openapi.yaml`
(live, main @ 68c3855; 176 paths, 209 operations).
Matching is by method + path, treating the `/api/v1` base prefix and
`{id}`-style parameter names as equivalent to the `/v1` + `{task_id}` forms
used in section 5. No endpoint was added, removed, or reworded by this review;
the lists below are the finding.

Result: 11 of 54 named in API_REFERENCE.md; 43 missing from it as named.

Named in API_REFERENCE.md (11):
- POST /v1/auth/session
- POST /v1/auth/refresh
- POST /v1/approvals/{approval_id}/decision
- POST /v1/tasks
- GET /v1/tasks/{task_id}
- GET /v1/tasks
- POST /v1/tasks/{task_id}/cancel
- POST /v1/memory/items
- DELETE /v1/memory/items/{memory_id}
- GET /v1/conversations
- GET /v1/projects

Missing from API_REFERENCE.md but present in openapi.yaml (10) — these exist
in the spec but the reference summary does not list them:
- POST /v1/devices/enroll
- GET /v1/devices
- POST /v1/devices/{device_id}/revoke
- POST /v1/skills/{skill_id}/test
- POST /v1/skills/{skill_id}/activate
- POST /v1/skills/{skill_id}/rollback
- PATCH /v1/memory/items/{memory_id}
- GET /v1/contacts
- GET /v1/integrations
- GET /v1/audit/events

Missing from both API_REFERENCE.md and openapi.yaml as named (33):
- GET /v1/devices/{device_id}/capabilities
- GET /v1/permissions/effective
- POST /v1/approvals (same path exists in openapi.yaml with GET only)
- POST /v1/tasks/{task_id}/pause
- POST /v1/tasks/{task_id}/resume
- GET /v1/tasks/{task_id}/events
- POST /v1/executions/route
- POST /v1/executions/{execution_id}/ack
- POST /v1/executions/{execution_id}/result
- GET /v1/agents
- POST /v1/agents/proposals
- POST /v1/agents/{agent_id}/assignments
- POST /v1/agents/{agent_id}/isolate
- POST /v1/skills/proposals
- POST /v1/skills/{skill_id}/build
- POST /v1/memory/query
- POST /v1/memory/export (same path exists in openapi.yaml with GET only)
- POST /v1/knowledge/search (same path exists in openapi.yaml with GET only)
- POST /v1/knowledge/sources
- POST /v1/knowledge/claims/verify
- POST /v1/messages/drafts
- POST /v1/messages/send
- POST /v1/integrations/proposals
- POST /v1/integrations/{integration_id}/test
- POST /v1/webhooks/{connector_id}
- POST /v1/opportunities/score
- GET /v1/finance/usage
- POST /v1/finance/budget-proposals
- GET /v1/security/findings
- POST /v1/security/tests
- POST /v1/incidents
- GET /v1/health (openapi.yaml has GET /api/v1/health/live, /api/v1/health/ready,
  /api/v1/livez and /api/v1/readyz, but no plain GET /api/v1/health)
- POST /v1/backups/restore-drills

Notes:
- Section 5 already states these are logical contracts, not implemented
  endpoints, so the 33 absent from the spec are consistent with that
  disclaimer; they are listed here for traceability, not as errors.
- The actionable gap is the 10 endpoints that are in openapi.yaml but not
  listed in API_REFERENCE.md: the reference presents itself as the unified
  reference yet lists only 32 method+path operations explicitly and defers
  the rest to openapi.yaml.
- Count drift in API_REFERENCE.md itself: its heading says 36 paths while its
  Health bullet says 175 paths; the live openapi.yaml has 176 paths.
- Sources checked live on 2026-12-05: DATA_AND_API_CONTRACTS.md,
  API_REFERENCE.md, openapi.yaml (all main @ 68c3855), and
  apps/web/src/i18n/arCopy.test.ts (read before any wording decision; no
  Arabic wording was changed by this review).


## Source: `01_Projects/A30_AI_Executive/IMPLEMENTATION_MIGRATION.md`

## Review notes (2026-12-05)

- Scope of this review: typos and clarity only. No run IDs, commit SHAs, deployment IDs, resource IDs, dates, or other identifiers were changed.
- No spelling, grammar, repeated-word, double-space, or trailing-whitespace errors were found in the full file.
- Arabic copy: this file contains no Arabic wording (only a mention of the Arabic login page). `Implementation/AI-Platform/apps/web/src/i18n/arCopy.test.ts` was read live before deciding, as required; no Arabic wording decision was needed and no change was made.
- Internal counts cross-checked against the file itself and consistent: 141 text files + 6 binary ZIPs = 147 files; 12 branch rows in the historical branch inventory; 4 PR rows (#7–#10); 6 artifact rows (3 per CI run) in the CI artifacts table.
- Visibility staleness — flagged, not rewritten; needs the lead's decision. The header states the destination repository is private, verified 2026-12-01, and that earlier public-visibility observations are superseded. The repository is publicly fetchable today: an unauthenticated fetch of this file from raw.githubusercontent.com returned HTTP 200 on 2026-12-05 (a private repository returns 404 without a token). A GitHub API metadata check to confirm independently was blocked by the unauthenticated rate limit (HTTP 403, 0 requests remaining). Recommendation: the lead confirms current visibility and, if public, adds a new dated note superseding the 2026-12-01 private claim; do not treat that claim as current until confirmed.
- Clarity gap: the binary-archive table names only 3 of the 6 ZIP archives (the three copied by the archival workflow, with blob SHAs). The other three archives, transferred through the GitHub Contents API, are not named in this file; recording their names and SHAs would complete the inventory.
- The "Deletion checklist — NOT PASSED" gates 5–7 are a dated 2026-11-30 record and are partly superseded by later sections (Render cutover applied, AI-Platform deleted, visibility re-stated in the header). Left as dated history without rewriting; readers should follow the later "Post-cutover state" and "Latest source and hosting state" sections for current state.
- Run IDs, commit SHAs, deployment IDs, and resource IDs were not re-verified live (GitHub API unauthenticated rate limit exhausted) and were left unchanged per scope.

### Links second pass — 2026-12-05 (task 228)

- Scope: links and paths only, on current main (base HEAD `3211453d5c753d526fcda68ad92e732c86bda4cf`). Every file path, folder, and URL named in the file was checked live by unauthenticated raw fetch, the recursive GitHub git-trees API, or HTTP status. No other text was changed.
- Verified live and OK: 14 repo paths (nested `Implementation/AI-Platform/render.yaml`, `IMPLEMENTATION_MIGRATION.md` itself, the `AI-Platform-full-history.bundle`, PR_7–PR_10 patches, `.github/workflows/a30-source-validation.yml`, `apps/web/functions/api/[[path]].ts`, `infra/backup/backup_postgres.sh` and `restore_postgres.sh`, `apps/web/src/i18n/arCopy.test.ts`, root `AGENTS.md` and `README.md`, the `Implementation/` tree and the `apps/web` Render rootDir); 8 pull-request links (#1, #2, #4, #6, #16, #31, #32, #35); 14 My-workspace Actions run links; `https://a30-ai-executive.pages.dev`, the `4300ad0a` Pages deployment URL, and `https://a30-ai-platform-api.onrender.com/api/v1/readyz` (all HTTP 200 on 2026-12-05). Relative paths written against the source root (`Implementation/AI-Platform/...`, `infra/backup/...`, `apps/web/...`) resolve to the existing nested paths under `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`.
- Dead path — deployment manifest: `01_Projects/A30_AI_Executive/render.yaml` no longer exists on current main. It was deleted 2026-12-03 by commit `6c6067120b6ef1ed754f1f6f56c9dbfe7ca0e749` ("housekeeping: drop stale duplicate render.yaml at 01_Projects/A30_AI_Executive (live service is not Blueprint-managed; canonical spec stays at Implementation/AI-Platform/render.yaml)"). The six mentions in this file (lines 148, 150, 161, 162, 198, 313) are all inside dated 2026-11-30 / 2026-12-01 sections where the path was true at the time, so they are left as history and not rewritten; the current canonical spec is `01_Projects/A30_AI_Executive/Implementation/AI-Platform/render.yaml`, verified live on current main — its head now declares the API and static-site services with the nested rootDirs, i.e. it holds the deployment manifest content. The Blueprint `exs-dc6ceccipgvc73cgmid0` "now reads" claim in those sections is likewise superseded: the live service is not Blueprint-managed, per the same deletion commit.
- ZIP archives — retained in the bundle, not in the tree: no `.zip` file exists anywhere in the current main tree (full recursive tree at the base HEAD: 1559 entries, 0 `.zip`). The three named archives (`7x10.zip`, `7x1last.zip`, `7x9.zip`) were added 2026-11-30 and untracked from the Git tree 2026-12-03 ("housekeeping: untrack stray zips, empty root ai_platform.db, ..."). All six survive inside the preserved bundle: the bundle was downloaded and cloned live; its HEAD is the captured commit `45021654a09f3b23c3fd619234d4585a2730a95d` with 147 files, and its six ZIPs are `7x7.zip`, `7x8.zip`, `7x9.zip`, `7x10.zip`, `7x1last.zip`, and `A30_AI_Executive_Developer_Package_v5.zip`. So the file's "retained" claim holds via the bundle, not as tree files — and this answers the batch-5 clarity gap above: the three previously unnamed archives are `7x7.zip`, `7x8.zip`, and `A30_AI_Executive_Developer_Package_v5.zip`.
- Historical links to the deleted source repository: the two AI-Platform Actions run links (46309571719, 46309566915) return HTTP 404 because `aliwakkaf103-collab/AI-Platform` was deleted, which this file itself records. They are dated capture evidence and are left unchanged.
- Not live-verifiable by design, left as-is: `http://10.0.2.2:8000/api/v1/` is the Android emulator loopback default for local builds. The historical branch-inventory SHAs for the deleted source repository were not re-verified (no live source remains) and are left unchanged.
- No other broken path, folder, or URL was found. Nothing else was changed.


## Source: `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`

## Review notes (2026-12-05)

Docs-only review (batch 5, task 91). No content above was rewritten; the
findings below are the review result. Base commit 68c3855; the live file
fetched from main is byte-identical to the file at 68c3855 (SHA-256
41c8ece230a6b4cdf7031b8b34cf822af2078ca22c0d40502fd73c1d7e14fb14, both
copies). `arCopy.test.ts` was read first; this file has no Arabic copy, so
no Arabic wording decision arose.

### Typos
- None found. Checked the full text against common misspellings
  (separate/occurred/receive/environment and similar) and read every
  section; spelling is consistent American English throughout.

### Broken references
- None found. The file's only link, `[ARCHITECTURE.md](ARCHITECTURE.md)`
  in the header note, resolves: `ARCHITECTURE.md` in the same directory
  returns HTTP 200 from raw.githubusercontent.com on main. That file in
  turn links back to `MASTER_ARCHITECTURE.md`. No other links, and no
  internal cross-reference points at a missing section (sections 1-10
  are all present).

### Engines named that have no code
Checked against the live repo tree on main
(`Implementation/AI-Platform/`, via the GitHub API tree listing) and by
fetching the named evidence files (HTTP 200). "No code" means no dedicated
module for the engine as named; supporting fragments, where they exist,
are named. The pinned-tree API call for 68c3855 returned HTTP 403
(rate-limited), so the tree check used current main; the reviewed file
itself is byte-identical at 68c3855, and the cited modules predate this
review. Engines not listed here have at least one supporting code module
(e.g. 01 planner/intent, 02 agent_registry, 03 task routes/worker queue,
05 roles/tiers/approvals, 06 memory services, 09 providers router/llm,
12 mail/contacts/conversations, 15 budget/cost, 16 observability/monitors,
17 soc_agent/rules, 20 the web app, 25 approvals/audit/export).

- **10 AI Evaluation & Quality Assurance** — no code. No evaluation,
  benchmark, or hallucination-check module exists: tree search for
  `benchmark` and `hallucination` returns nothing, and `eval` matches
  only the memory-retrieval filter. Test files exist, but no engine code
  runs accuracy, hallucination, regression, or benchmark checks.
- **13 Digital Identity & Reputation** — no code as named. Tree search
  for `reputation` returns nothing. Identity exists only as auth
  plumbing (Google sign-in, sessions, tiers); there is no module for
  persistent identity profiles, disclosure, ownership, or reputation
  signals.
- **21 Scheduling, Calendar & Time Intelligence** — no code as named.
  Tree search for `schedul` returns nothing; `calendar` matches only
  `apps/api/app/services/calendar_readonly.py` (verified HTTP 200) plus
  the `CALENDAR_READONLY_SPIKE.md` doc and its test. No scheduling,
  recurrence, reminder, or deadline-awareness engine exists; calendar
  access is a read-only spike.
- **23 Legal, Compliance & Platform Policy** — no code as named. Tree
  search for `legal` matches only `tests/unit/test_web_legal_pages.py`
  (a test for static legal pages). No policy/compliance engine code
  exists; platform terms and privacy obligations live only as web pages
  and docs.
- **24 Knowledge-to-Action & Decision Governance** — no dedicated code.
  No module converts verified knowledge into proposals/options/decisions;
  the nearest fragments are `plan_gate`, `task_review`, and the approvals
  flow, which cover approval gating, not knowledge-to-decision tracing.

### Partial coverage (named capability, only part implemented)
- **14 Project & Business Intelligence** — project portfolio code exists
  (projects screens/API), but the business half has no code: tree search
  for `opportunity` and `market` returns nothing, so opportunity
  discovery, market research, and scoring are unimplemented.
- **19 File, Document & Digital Asset Intelligence** — document
  handling exists (worker documents, reindex, attachments), but tree
  search for `ocr` returns nothing, so the claimed OCR capability has
  no code.

### Naming drift (not changed; owner/lead decision)
- Section 2 calls the box "Execution & Device Engine" and the execution
  targets "A30 Cloud Workers", while section 3 #04 names it "A30
  Execution Engine", section 6 heads the cloud target "A30 Cloud Brain",
  and section 6 / ARCHITECTURE.md call the dispatcher the "Execution
  Router". One name per concept would remove the drift.
- Section 2 lists 13 boxes, not all 25 engines: engines 07, 08, 10, 13,
  19, 20, 21, 22, and 24 have no box in the top-level diagram, and the
  single box "Project / Business / Financial Intelligence" covers two
  tabled engines (#14 and #15).

### Batch 10, task 363 (2026-12-05)
- Added the "Engine status pages" table after the section 3 engine list
  (branch `muse/p10-engine-links`, base 39aaf91). Every link in it was
  verified by curl fetch at 39aaf91 (HTTP 200). No existing text was
  changed. The per-engine gap pages from batch 10 tasks 351-362 do not
  exist at this base yet, so the table links the shared
  `ENGINES_STATUS.md` for every engine plus the separate status pages
  that do exist; it will need a follow-up to link the gap pages once
  they are merged. The extra page-to-engine mappings (skill execution
  to 02, MFA to 05, voice to 12, account deletion to 18 and 25,
  monitors to 16) are the reviewer's mapping from each page's content
  to the engine remits, except monitors to 16, which
  `ENGINES_STATUS.md` itself cross-references; the lead may reassign
  them. This file has no Arabic copy, so no Arabic wording decision
  arose.


## Source: `01_Projects/A30_AI_Executive/MASTER_PLAN_FULL_VERSION.md`

## Review notes (2026-12-05)

Verification pass at base 39aaf91, branch muse/p10-plan-sync. Each substantive plan line is marked verified (with the file that confirms it) or not verified (with what was checked and what was missing). Lines that are the lead's own framing, order, or scope statement have no separate repo file to check and are marked framing. Nothing in the plan above was rewritten. "Check blocked" means the check needs GitHub Actions run history, branch state, or a live probe, none of which a raw-file fetch can show. The plan's header frame (4 to 6 week window, no calendar dates promised, status-word definitions) is the lead's own framing.

### 1. Ground rules
- Free tier only — partly verified: `Implementation/AI-Platform/render.yaml` sets `plan: free` on all three services; "durable only, no payment method" has no file to check.
- Only live probes on the deployed build count as "tested"; everything else is reported as "NOT tested" — not verified: method statement by the lead; no checked file states this rule (grep for "NOT tested" in `docs/FINISH_LINE.md` found nothing).
- Muse works through this repo only, branches `muse/<topic>`, patches, docs; the lead merges after the full gate — verified: `01_Projects/A30_AI_Executive/MUSE_TASKS.md` batch headers ("one branch per task: `muse/<topic>`"); `docs/OPEN_ITEMS.md` ("muse/<topic> branches reviewed as patches, never merged blindly"); `01_Projects/A30_AI_Executive/MUSE_CHAT.md` records merges "after the full gate" for batches 3 to 9.
- Production stays as is: lockdown off, skill execution off, monitors off, no tier changes on real accounts — not verified: grep for "lockdown off", "skill execution off", "monitors off" in `docs/FINISH_LINE.md`, `docs/OPEN_ITEMS.md`, `MUSE_CHAT.md`, `MUSE_TASKS.md` found nothing.

### 2. Feature waves
- Waves 1 to 8 (chat, memory, projects, tasks, approvals, budget, audit, devices, notifications, Arabic and English UI), built, deployed — verified with a qualification: `docs/FINISH_LINE.md` item 11 ("waves 5 to 8 are built and gated on main") and item 4 (waves 1 to 4: 41 live of 51); the collective live-probe pass for waves 5 to 8 is still pending, so "deployed" holds for the build, not for live-probed status.
- Phone control: 17 command kinds including vibrate, clipboard_set, open_url, ring — verified: `MUSE_CHAT.md` (lead note: "the server allowlist is 17 kinds now (13 plus vibrate, clipboard_set, open_url, ring)"); `MUSE_TASKS.md` task 288 (17 kinds in `apps/api/app/device_command_policy.py`); `docs/ANDROID_PHONE_TEST.md` lists the kinds in its checklist. "Android CI compile and unit tests green" is check blocked (needs GitHub Actions). "Not tested on a real device" is verified: `docs/FINISH_LINE.md` ("the owner's own phone check is still open").
- Quick wins from the B-backlog (B004 to B090 family), partly built; the open list is in `docs/BACKLOG.md` — partly verified: `docs/BACKLOG.md` exists at the stated path and lists open items; "B004" does not appear in it, and its line 3 says the master list B001-B110 lives with the lead; "partly built" was not checked against code.
- Skill foundry: draft-only templates built; execution off; not started beyond that — not verified: no checked file mentions skill foundry (grep in `docs/FINISH_LINE.md`, `docs/OPEN_ITEMS.md`, `MUSE_TASKS.md`, `MUSE_CHAT.md` found nothing).
- Multi-agent planning: planning only; not started as a wave — not verified: the same grep found nothing.
- Staged monitors and daily digest: digest built; monitors off in prod — partly verified: `docs/OPEN_ITEMS.md` lists "weekly digest" under "Not live"; "monitors off in prod" appears in no checked file.
- Real-Postgres CI job (`a30-postgres-tests.yml`, manual), built, NOT yet run on GitHub — partly verified: `.github/workflows/a30-postgres-tests.yml` exists at the repo root, named "A30 Postgres Integration Tests", with a `workflow_dispatch` (manual) trigger; "NOT yet run" is check blocked (needs GitHub Actions run history).
- Gradle wrapper for Android: patch gated; build proof comes from Android CI — partly verified: `Implementation/AI-Platform/apps/android/gradlew` exists and `apps/android/gradle/wrapper/gradle-wrapper.properties` pins gradle-8.9; `MUSE_CHAT.md` (lead note: "the Gradle wrapper now exists"); "patch gated" and "build proof from Android CI" are check blocked (needs GitHub Actions).
- Order for the remaining waves — framing: the lead's own ordering, no repo file to check.

### 3. Deferred hardening
- Delete account (DELETE /me): not built, held — verified: `docs/API_REFERENCE.md` lists `GET /me` only, no DELETE /me route; `openapi.yaml` has `/api/v1/me` with a `get` operation only; `docs/OPEN_ITEMS.md` ("Account self-delete and cold-start patch stay held until the owner decides after the handover"); `MUSE_CHAT.md` lists the "DELETE /me gap" as a flagged finding.
- Row-level security hardening (wave7-rls): built on a branch, unmerged, held until after v1 — not verified, check blocked: no checked file names a `wave7-rls` branch (grep in `docs/OPEN_ITEMS.md`, `docs/FINISH_LINE.md`, `MUSE_CHAT.md` found nothing); branch state needs git or the GitHub API. Note: `docs/OPEN_ITEMS.md` records RLS on contacts as live via migration 0036, which is a different item.
- Two checks that have never run against a real database (B051 ownership probe, B055/B058 upload and limit checks): creds-blocked; one batched run planned — not verified: B051, B055, B058 appear in none of `docs/BACKLOG.md`, `MUSE_TASKS.md`, `MUSE_CHAT.md`; `docs/BACKLOG.md` line 3 says the master list lives with the lead.
- Cold-start boot patch: held. No keep-alive pinger — partly verified: "held" is verified (`docs/OPEN_ITEMS.md`, same line as self-delete); "no keep-alive pinger" appears in no checked file.
- Dependabot: dropped until after handover — not verified: no checked file mentions Dependabot (grep in `docs/FINISH_LINE.md`, `docs/OPEN_ITEMS.md`, `MUSE_TASKS.md`, `MUSE_CHAT.md` found nothing).

### 4. Docs program
- Batches 1 to 7: merged (Muse published 243 patches plus earlier batches) — not verified: merged counts in `MUSE_CHAT.md` are batch 2 (7 deliverables, merged), batch 3 (20 merged), batch 4 (42 of 46), batch 5 (44), batch 6 (42), batch 7 (46); these do not recompute to 243, and batch 1 to 2 patch counts are not in the checked notes.
- Batch 8 (tasks 229 to 278, fourth pass on batch-7 files): in progress, Muse holding patches until it saw the repo list is official — not verified as written: `MUSE_CHAT.md` (lead note) already confirms "The 50-task list in `MUSE_TASKS.md` is the official batch 8" and asks Muse to send the patches; `MUSE_TASKS.md` lists batch 8 as 50 tasks. The holding condition no longer applies at this base.
- Batch 9 (tasks 279 to 328): in progress — not verified as written: `MUSE_CHAT.md` (lead note) records "All 50 batch-9 patches merged after the full gate"; `MUSE_TASKS.md` lists batch 9 as 50 new pages.
- Batch 10 (technical fixes): not started; sent when in-flight work drops below 100 — partly verified: batch 10 is posted (`MUSE_TASKS.md`, tasks 329-378; `MUSE_CHAT.md` lead note); "not started" does not hold at this base — batch-10 tasks are assigned and this verification pass is batch-10 work; the "below 100" condition has no file to check.
- After batch 10: owner handover docs and a final consistency sweep; nothing else planned — framing: the lead's own scope statement, no repo file to check.

### 5. Infrastructure and database budget
- Neon compute after fix A: about 0.085 CU-h per hour, projecting about 61 CU-h per 30 days against a 100 CU-h ceiling; probes are batched — partly verified: the 100 CU-h ceiling is verified (`docs/FINISH_LINE.md` item 8: "compute use stays under 100 CU-h for December"; `docs/OPEN_ITEMS.md`: "Neon free cap check (compute under 360000 s)"); "0.085" and "61 CU" appear in no checked file (grep in `docs/FINISH_LINE.md`, `docs/OPEN_ITEMS.md`, `MUSE_TASKS.md`, `MUSE_CHAT.md`, `docs/BACKLOG.md` found nothing); "probes are batched" has no file to check.
- Optional fix B (readyz skips the database unless `?deep=1`) is filed, not built — not verified: "`?deep=1`" appears in no checked file.
- A quiet-window re-measure (60+ minutes with no deploys or probes) is still to do — not verified: no checked file records it.
- Backup branch is never touched. One encrypted dump exists on the owner's drive; restore was proven once — partly verified: restore proven is verified (`docs/FINISH_LINE.md` item 7: "restore proven: yes"; `docs/OPEN_ITEMS.md` records the weekly Neon backup verification as scheduled and run); the backup branch and the dump on the owner's drive have no file to check.

### 6. Android real-device validation
- Target: Galaxy A30, Android 11, WebView about Chrome 83 (no `:has()`, no `dvh`) — partly verified: Galaxy A30 is verified (`docs/ANDROID_PHONE_TEST.md`: "the owner's Samsung Galaxy A30"); Chrome 83 is verified (same file: "(Chrome 83)"); "Android 11", ":has()", "dvh" appear nowhere in that file (grep found nothing).
- Built and CI-compiled: phone control, wake hints. Nothing is device-tested yet — partly verified: phone control is verified (17 kinds, see section 2); wake hints are verified (`MUSE_TASKS.md` task 282: "the waking hint, based on `apps/web/src/WakingHint.tsx`"; `MUSE_CHAT.md`: the "server waking up" line exists in WakingHint.tsx); "CI-compiled" is check blocked (needs GitHub Actions); "nothing device-tested yet" is verified (`docs/FINISH_LINE.md`: "the owner's own phone check is still open").
- Needs the owner and the phone: install, enrol, run each command kind once, record results in `docs/ANDROID_PHONE_TEST.md` — verified as a pointer: the file exists at the stated path and is a checklist for the owner's Galaxy A30; the owner/phone steps themselves are still open (see above).

### 7. Owner decisions still open
- Nav label rename and button-imperative voice: approved if labels match the screens; lead applies as one gated change — not verified as written: `MUSE_CHAT.md` records the renames as NOT applied (task 28: "needs one coordinated change and an owner decision") and the button imperatives as skipped (task 22: "Needs one voice decision first. Skip for now") — held, not approved.
- First slice for skill foundry and multi-agent — not verified: no checked file records this decision as open (see section 2: neither item appears in the checked files).
- Public-material changes on the owner's accounts need the owner's own yes — not verified: policy statement, no repo file to check.

### 8. How progress is counted
- Four counters in each hourly report: executing, in inspection, waiting to publish, published total — not verified: "waiting to publish" and "in inspection" appear in no checked file; hourly reports live in chat/email, not in the checked repo files.

### 9. Added 2026-12-05 12:25 (checked against the repo)
- API reference gap: 15 routes in the generated endpoint page are not in `docs/API_REFERENCE.md` (all are in `openapi.yaml`). Batch 10 task 329 — not verified: method+path comparison at this base finds 0 missing — all 132 routes in `docs/API_ENDPOINTS.generated.md` appear in `docs/API_REFERENCE.md` (parameter names normalized, combined `GET/POST` prose forms expanded); the second half is verified — all 106 generated paths appear in `Implementation/AI-Platform/openapi.yaml` (176 paths). The 15-route gap does not recompute at this base. Task 329 states the same 15-route gap (`MUSE_TASKS.md`).
- Finish-line recount: the header tally for waves 1-4 does not sum to 51. Needs a live recount. Batch 10 tasks 347-348 — verified: `docs/FINISH_LINE.md` (task 161 conflict note: 41+4+6+1=52, or 41+4+7+1=53, does not sum to 51; recount against `docs/MATRIX_wave34.md` needed). Tasks 347-348 are posted (`MUSE_TASKS.md`).
- Engines: 5 have no code (10, 13, 21, 23, 24), 7 are partial (07, 08, 11, 14, 18, 19, 25), per `docs/status/ENGINES_STATUS.md`. Batch 10 tasks 351-362 add one gap page per engine — verified: same file ("None: 5 engines (10, 13, 21, 23, 24)"; "Partial: 7 engines (07, 08, 11, 14, 18, 19, 25)"). Tasks 351-362 are posted (`MUSE_TASKS.md`, tasks 351 and 362 checked).
- Waves 6-8: 35 operations, not yet split into tickets. Batch 10 tasks 349-350 split and orders them — verified: `docs/OPEN_ITEMS.md` ("Waves 6-8, 35 ops, unassigned"); `docs/FINISH_LINE.md` (task 161 note: Wave 5 is 13 ops and Waves 6-8 are 35 ops, 13+35=48). Tasks 349-350 are posted (`MUSE_TASKS.md`).
- Phone control from the website: the command panel sends an empty payload, so only the ring command can be queued from the site; the other kinds need payload fields. Not built — partly verified: `MUSE_TASKS.md` task 375 states "the command panel only queues a ring today"; the empty-payload mechanism was not checked against code.
- Android: the Gradle wrapper is committed; a build through it and the new Kotlin command tests are being checked in GitHub CI on a throwaway branch. No device test yet — partly verified: wrapper committed is verified (see section 2; `MUSE_CHAT.md` lead note: "the Gradle wrapper now exists"); the CI/throwaway-branch/Kotlin-test part is check blocked (needs GitHub Actions); no device test yet is verified (`docs/FINISH_LINE.md`: owner's phone check still open).
- Release notes skeleton and announcement checklist: batch 10 tasks 364-365 — verified: `MUSE_TASKS.md` tasks 364 and 365.
- Scope note: this plan covers the finish line plus waves 6-8. Building all 25 engines as designed is a separate, longer program and is not promised inside the 4 to 6 week window — framing: the lead's own scope statement, no repo file to check.


## Source: `01_Projects/A30_AI_Executive/PROJECT_HISTORY.md`

## Review notes (2026-12-05)

Typo pass only (task 92, branch `muse/project-history-review`); history stays as written, no content rewritten.

- No spelling corrections were needed: a full read found no misspelled words, no doubled words, and no wrong-tanwin form ("اً" — absent from this file).
- `arCopy.test.ts` (`Implementation/AI-Platform/apps/web/src/i18n/arCopy.test.ts`, live HEAD 68c3855) was read first; its guards concern `translations.ts` Arabic strings only and require no change in this history document.
- Flagged but intentionally unchanged — no checked source supports a correction, and per the batch-3 lesson nothing changes without a checked source:
  - Section 5, "Group 2: device-independent devices and execution" — redundant phrasing; the original traceability-matrix wording is not in any live source fetched for this task, so it is left as written.
  - Section 3, "A30 may create and manage digital presence and accounts" — missing article before "digital presence"; grammar, not a typo, and the historical decision text is left as written.
- Base: main @ 68c3855 (2026-12-05 10:30 +03). No build/test run; no merge.


## Source: `01_Projects/A30_AI_Executive/README.md`

## Review notes (2026-12-05)

Link check and stale-statement review (task 93, branch `muse/project-readme-review`, base main `68c3855`). No content above was rewritten; this section lists what was checked live and what is stale. Checked 2026-12-05 ~10:43 +03.

### Links verified live (HTTP 200 via raw.githubusercontent.com)

All 18 in-project links resolve: AI_STATE.md, AI_READ_FIRST.md, AI_DECISIONS.md, AI_PERSONA.md, AI_HANDOFF.md, PROJECT_HISTORY.md, ARCHITECTURE.md, MASTER_ARCHITECTURE.md, REQUIREMENTS.md, TRACEABILITY.md, AGENTS_AND_SKILLS.md, DATA_AND_API_CONTRACTS.md, UX_AND_COMMUNICATION.md, BUSINESS_AND_RESOURCE_GOVERNANCE.md, SECURITY.md, ROADMAP.md, VALIDATION.md, DECISIONS.md. Root `SECURITY.md` also returns 200. The archive path `../../07_Archive/A30_AI_Executive/` exists (GitHub tree page, crawled 2026-12-05 07:43 UTC) and holds `Repository_History`, `A30_README_status_and_deployment_log_to_2026-12-01.md`, `AI_HANDOFF_history_to_2026-12-01.md`, and `complete-ai-platform-migration.yml`. The external CI link (run 46540436902) resolves; GitHub API reports it `completed` with conclusion `success` on head `e838dc7d8d0d840357523c153bdd1daf97b94b0b`, and the run page lists the six jobs named in this README.

### Stale statements

1. `_Last verified: 2026-12-02_` is out of date. Source: `AI_STATE.md` (live) carries an update dated 2026-12-05 ~03:30 (+03); today is 2026-12-05.
2. "This README deliberately holds no commit hashes, run IDs or dated checkpoints" is contradicted by the README itself: the "Existing implementation evidence" paragraph holds commit hashes (`0e4a9f18…`, `79ce75a0…`, `e838dc7d…`), Render deploy IDs (`dep-dc70p6…`, `dep-dc70m6…`), a Cloudflare Pages deploy ID, and CI run `46540436902`. Source: this file.
3. "Latest verified Render API deployment is `dep-dc70p6vavr4c73fc4t8g` on commit `0e4a9f18…`; latest Render Web deployment is `dep-dc70m6favr4c73fc14i0` on `79ce75a0…`" is superseded. Source: `AI_STATE.md` (live, update 2026-12-05 ~03:30) states the deployed main is `aab4f7b0` on web and API; GitHub API shows main has since advanced to `9402a78` (2026-12-05T07:41:38Z). The live API `readyz` probe on 2026-12-05 ~10:43 +03 returned `ready`, `db: ok`, no degraded components.
4. "My-workspace is now private" is false. Sources: GitHub API (live) returns `"private": false, "visibility": "public"`; `AI_STATE.md` (live, update 2026-12-04 ~01:55) states "Repo is PUBLIC since 2026-12-04 01:30 (the owner's choice)". The unauthenticated raw fetch of this file returning 200 confirms the same.
5. "…`main` remains unprotected because the available GitHub Rulesets flow states that enforcement on this private repository requires GitHub Team" rests on the false private-repo premise in item 4, so the stated reason is stale. The actual branch-protection status of `main` was not verified live (GitHub API rate-limited that call) and is not asserted here.
6. "Dated handoff and deployment history up to 2026-12-02 lives in `../../07_Archive/A30_AI_Executive/`" does not match the archive contents: the dated log file there is named `A30_README_status_and_deployment_log_to_2026-12-01.md` (ends 2026-12-01 per filename). Source: GitHub tree page (live). Whether a 2026-12-02 history exists elsewhere in the archive needs the lead's confirmation.
7. "user-confirmed decisions U-001..U-027" needs confirmation: the register table in `AI_DECISIONS.md` (live) now also lists U-028 (Defensive security team), U-029 (Unified Command Center) and U-030 (Device-independent future) in the same table, while that file's own intro still says "27 user-confirmed product decisions (U-001..U-027)". This README repeats the intro range; the lead should confirm whether U-028..U-030 are user-confirmed.

### Verified as still accurate

- CI run 46540436902 passed (see link check above); PR #38 exists (run page title: "Correct A30 latest Render deployment references (#38) · …@e838dc7").
- `DECISIONS.md` is a pointer into `AI_DECISIONS.md` (live content verified).
- "The original Render PostgreSQL Free source expires 2026-12-24" is consistent with `AI_STATE.md` (live: "suspended 2026-12-24, deleted about 2027-01-07").

### Not verified live (not asserted either way)

- Cloudflare Pages deployment `eb5528a7-c6d0-408b-b077-680801ce05bd` live status (no Pages URL or credentials in this README to probe; `AI_STATE.md` lists pages.dev retirement as pending, not done).
- "The pre-PR #32 account still has no primary project; no production backfill has been performed."
- "Neon public connections remain enabled with an empty IP allowlist and need a planned network-access review."
- "The debug APK is for device testing; the release APK is unsigned."
- Individual PRs #31–#33, #35, #37 (GitHub API rate-limited the pulls call; PR #38 confirmed, see above).
- Branch-protection status of `main` (see item 5).

### Arabic copy

This README contains no Arabic copy. `Implementation/AI-Platform/apps/web/src/i18n/arCopy.test.ts` was read before this review (per task rules); no Arabic wording decision arises from it and no Arabic text was changed.

### Second pass — links only (task 220, branch `muse/p3-root-readme`, base main `3211453d`)

Re-checked 2026-12-05 ~11:24 +03. All 18 in-project links still return HTTP 200 from raw.githubusercontent.com on current main, as does root `SECURITY.md`; the archive folder `../../07_Archive/A30_AI_Executive/` (tree page 200) still holds `Repository_History`, `A30_README_status_and_deployment_log_to_2026-12-01.md`, `AI_HANDOFF_history_to_2026-12-01.md` and `complete-ai-platform-migration.yml`; the external CI link (run 46540436902) still resolves (200); `Implementation/AI-Platform/` still exists (tree page 200); `Implementation/AI-Platform/apps/web/src/i18n/arCopy.test.ts` still returns 200. No link or path in this file was found wrong, so no link was changed. The stale statements listed in the first pass (items 1–7 above) are unchanged by this pass and still stand for the lead; this pass did not re-verify them (links-only scope).

### Fourth pass — structure and terms only (task 270, branch `muse/p4-root-readme`, base main `51f4502`)

Checked 2026-12-05 ~11:45 +03. No mechanical fix was needed, so nothing above was changed.

- Headings: one H1, seven H2s, five H3s — all unique, no duplicates, no skipped levels. No contradictory headings found.
- Table: the "Canonical project documents" table has 2 columns; header, separator and all 13 body rows each have exactly 2 cells. No broken table.
- Terms vs glossary (`Implementation/AI-Platform/docs/GLOSSARY_AR_EN.md`): this README contains no Arabic copy, so no Arabic UI term can mismatch the glossary and the tanwin rule does not apply. English terms used here that the glossary defines (Project, Task, Approval, Agent, Skill, Budget, SOC, APK) are used in their glossary senses.
- Judgement calls left for the lead (not changed): "Command Center" is a live UI label (`apps/web/src/i18n/translations.ts:989-990`, `appTitle`/`appShortTitle`) but has no glossary entry — only "Command palette" is listed, which is a different thing; "Cyber Defense" ("defensive Cyber Defense", "Cyber Defense asset allowlist") has no glossary entry either, while the glossary maps SOC to الأمن الدفاعي — whether "Cyber Defense" should read SOC is the lead's call. "P9.3" in the entry gate, the ten-domain traceability wording, and root README items 1–7 are lead/owner decisions and were not touched. The stale statements from the first pass (items 1–7 above) are unchanged by this pass and still stand for the lead; this pass did not re-verify them (structure-and-terms scope).

### Fixes applied (2026-12-05, tasks 331-337, base main 64bee44)

The seven stale statements listed above are now fixed in the body. Evidence per item:

1. `_Last verified` bumped to 2026-12-05: `AI_STATE.md` carries updates through 2026-12-05 ~03:30; live `GET /api/v1/readyz` on 2026-12-05 ~13:11 +03 returned `ready`, `db: ok`, no degraded components; GitHub API `pushed_at` 2026-12-05T10:11:20Z.
2. Policy line reworded: the evidence paragraph quotes hashes, deploy IDs and a CI run, so "no commit hashes, run IDs or dated checkpoints" contradicted the file itself (this file, both sections).
3. Render deploy IDs marked as the superseded 2026-12-02 snapshot: `AI_STATE.md` (update 2026-12-05 ~03:30) names `aab4f7b0` as deployed on web and API, later than the quoted deploys; Render deploy IDs are not verifiable without Render API access, so current state is pointed to `AI_STATE.md` instead of restated here.
4. "My-workspace is now private" was false: GitHub API (live 2026-12-05) returns `"private": false, "visibility": "public"`; `AI_STATE.md` (2026-12-04 ~01:55): "Repo is PUBLIC since 2026-12-04 01:30 (the owner's choice)".
5. The branch-protection reason rested on the private-repo premise, so it was dropped. Current protection status of `main` is NOT verified: the GitHub branch-protection API returned 401 (needs auth) on 2026-12-05; nothing is asserted either way.
6. Archive history end date corrected to 2026-12-01: `../../07_Archive/A30_AI_Executive/` holds `A30_README_status_and_deployment_log_to_2026-12-01.md` and `AI_HANDOFF_history_to_2026-12-01.md` (checked at base 64bee44); no 2026-12-02 log exists there.
7. Register range corrected to U-001..U-030: `AI_DECISIONS.md` register rows U-028 (Defensive security team), U-029 (Unified Command Center), U-030 (Device-independent future) sit in the same user-confirmed table. Note for the lead: `AI_DECISIONS.md`'s own intro still says "27 user-confirmed product decisions (U-001..U-027)" — stale against its own table; not edited here (outside README scope).

Last-read link check (task 337): all 19 links in this file resolve at base 64bee44 — 18 relative links exist locally (`AI_STATE.md`, `AI_READ_FIRST.md`, `AI_DECISIONS.md`, `AI_PERSONA.md`, `AI_HANDOFF.md`, `PROJECT_HISTORY.md`, `ARCHITECTURE.md`, `MASTER_ARCHITECTURE.md`, `REQUIREMENTS.md`, `TRACEABILITY.md`, `AGENTS_AND_SKILLS.md`, `DATA_AND_API_CONTRACTS.md`, `UX_AND_COMMUNICATION.md`, `BUSINESS_AND_RESOURCE_GOVERNANCE.md`, `SECURITY.md`, `ROADMAP.md`, `VALIDATION.md`, `../../SECURITY.md`) and the external CI run link returned HTTP 200 on 2026-12-05. No link points nowhere.


## Source: `01_Projects/A30_AI_Executive/REQUIREMENTS.md`

## Review notes (2026-12-05)

- **Source for build status:** `01_Projects/A30_AI_Executive/Implementation/AI-Platform/docs/TRACEABILITY_MATRIX.md` (50-domain matrix, live-fetched from `main` on 2026-12-05). Status mapping uses the matrix's own wording: مفقود / غير موجود = not built; منفّذ جزئيًا / أولي / نواة موجودة / تجريبي (Mock) = partly built. No requirement is marked built: the matrix lists no domain as fully implemented, and the design traceability doc (`01_Projects/A30_AI_Executive/TRACEABILITY.md`, 2026-11-29) states that the existing partial evidence "does not satisfy the full acceptance matrix".
- **Wording pass:** no wording changes made. This file is English-only; `apps/web/src/i18n/arCopy.test.ts` was read before this review and guards Arabic copy in `translations.ts`, which this file does not contain and which is out of scope for this task. The header link to `TRACEABILITY.md` was verified live (HTTP 200, real content) — no fix needed.
- **Section 6 wording note (not changed):** "All requirements map to owners, contracts, policy rules, phases, and acceptance evidence in TRACEABILITY.md" overstates what the matrix shows: the 50-domain matrix records domain, phase, initial status, and target path only — no per-requirement owner, contract, or acceptance evidence. Left unchanged; flag for the owner.

### Functional requirements (FR-01–FR-24)

- FR-01 Executive Command Center — partly built — domain 26 Web Dashboard: أولي (يحتاج إكمال).
- FR-02 Executive Console — partly built — text via domain 26 (أولي); voice via domain 11 Voice Agent: مفقود.
- FR-03 Durable task lifecycle — partly built — domain 04 Task Orchestrator: منفّذ جزئيًا; domain 22 Scheduler: مفقود.
- FR-04 Central intelligence — not built — domains 01 Executive Core, 02 Intent Parser, 03 Planner: مفقود.
- FR-05 Multi-agent orchestration — partly built — domain 05 Agent Registry: منفّذ جزئيًا.
- FR-06 Model-agnostic routing — partly built — domain 33 Model Router: مفقود; domain 34 Provider Abstraction: تجريبي (Mock).
- FR-07 Memory and knowledge — partly built — domain 13 Memory Engine: منفّذ جزئيًا; domain 14 Knowledge Base: مفقود.
- FR-08 Governance and approval — partly built — domain 17 Policy Engine: نواة موجودة; domain 18 Approval Center: منفّذ جزئيًا (ينقصه فحص `expires_at`); domain 37 Audit Ledger: منفّذ جزئيًا.
- FR-09 Device-independent execution — not built — domain 09 Device Agent: مفقود; domains 27 Android App, 28 Background Service: غير موجود.
- FR-10 Android companion — not built — domains 27, 28, 29 Shizuku Adapter: غير موجود.
- FR-11 Integrations — partly built — domain 19 Tool Gateway: تجريبي (Mock); domain 20 Integration Hub: مفقود.
- FR-12 Communication and digital identity — partly built — domain 12 Communication Agent: مفقود; domain 21 Identity Profiles: منفّذ جزئيًا.
- FR-13 Proactive intelligence — not built — domain 23 Notification Center: مفقود; no proactive-monitoring domain in the matrix.
- FR-14 Skill Foundry and self-development — not built — domains 15 Skill Registry, 16 Skill Builder: مفقود.
- FR-15 Cyber Defense / SOC — not built — domains 38 Security Center, 39 Defensive SOC Agent: مفقود.
- FR-16 Financial and resource governance — not built — domains 41 Usage & Cost Meter, 42 Billing/Quota: مفقود.
- FR-17 Business and revenue intelligence — not built — domain 06 Research Agent: مفقود; no business/revenue domain in the matrix.
- FR-18 File and document intelligence — not built — domain 24 File Manager: مفقود.
- FR-19 Monitoring and reliability — partly built — domains 35 Event Bus, 43 Observability, 44 Health Monitor: أولي.
- FR-20 Backup and recovery — not built — domain 45 Backup/Restore: مفقود.
- FR-21 Human control and transparency — partly built — domains 18, 37: منفّذ جزئيًا; domain 46 Policy/Compliance: أولي.
- FR-22 Performance — not built — no domain in the matrix evidences latency SLO measurement.
- FR-23 Localization and accessibility — partly built — domain 47 Localization: أولي (RTL).
- FR-24 Platform and legal compliance — partly built — domain 46 Policy/Compliance: أولي.

Summary: FR-01–FR-24: 0 built, 13 partly built, 11 not built.

### Section 2 — user-confirmed product requirements

- Persistent identity, memory, projects, task state — partly built — domains 13, 21: منفّذ جزئيًا.
- Cloud-first hybrid architecture and offline-safe local operation — partly built — domain 31 Cloud Runtime: أولي (Docker); domain 32 Local Runtime: غير موجود.
- Initial Android target, no-Root, Galaxy A30 / Android 11 / 4 GB RAM — not built — domain 27: غير موجود.
- Background-first execution, foreground screen preserved — not built — domain 28: غير موجود.
- Floating bubble, notification shortcut, voice, wake-word invocation — not built — domains 11, 23: مفقود; domain 28: غير موجود.
- One executive core coordinating specialist agents — not built — domain 01: مفقود.
- High autonomy for authorized routine work, with approval for sensitive actions — partly built — domain 17: نواة موجودة; domain 18: منفّذ جزئيًا.
- Automatic, reviewable, editable, exportable, deletable memory with provenance — partly built — domain 13: منفّذ جزئيًا; domain 46: أولي (retention/export/delete).
- Persistent knowledge with sources, confidence, contradiction/freshness handling — not built — domain 14: مفقود.
- Multi-model routing without binding identity to one provider — partly built — domain 34: تجريبي (Mock); domain 33: مفقود.
- Multi-device enrollment, capability discovery, migration, revocation, safe handoff — not built — domains 09, 27: مفقود / غير موجود.
- Skill Foundry and isolated Self-Development Lab — not built — domains 15, 16: مفقود.
- Proactive monitoring of authorized projects/tasks — not built — domain 23: مفقود.
- Business/revenue analysis and resource self-sufficiency — not built — domains 41, 42: مفقود.
- Defensive Cyber Defense, independent Security Auditor, Incident Response Agent, SOC — not built — domains 38, 39: مفقود.
- Authorized physical-world devices in future phases — not built — future phase; domain 30 Desktop Connector: غير موجود.

Summary: section 2: 0 built, 5 partly built, 11 not built.

### Section 4 — non-functional requirements

- Security — partly built — domain 38: مفقود; domain 40 Secrets Vault: أولي (`env://`); domain 46: أولي.
- Privacy — partly built — domain 46: أولي.
- Reliability — partly built — domain 36 Outbox/Inbox: منفّذ جزئيًا; domain 35 Event Bus: أولي.
- Portability — partly built — domain 34: تجريبي (Mock).
- Maintainability — not built — domain 49 Release Management: مفقود (Alembic, CI/CD, Feature Flags). Note: `TRACEABILITY.md` mentions CI evidence for selected checks, but it is not mapped per requirement, so the status stays not built per the named source.
- Observability — partly built — domain 43: أولي (`X-Request-ID`).
- Performance — not built — no domain evidences measurable latency/throughput SLOs.
- Resource efficiency — not built — domain 32: غير موجود.

Summary: section 4: 0 built, 5 partly built, 3 not built.


## Source: `01_Projects/A30_AI_Executive/ROADMAP.md`

## Review notes (2026-12-05)

Clarity pass (task 95, branch `muse/roadmap-review`, base 68c3855). Every correction below was checked against a live source named in the item. Dated 2026-11-30 / 2026-12-01 checkpoint entries were left as historical snapshots except where they state forward-looking status that is now wrong; those lines were corrected in place.

- **Repo visibility — corrected in two places.** The file said "My-workspace is private"; the repo is public since 2026-12-04 (owner decision). Sources: GitHub API `GET /repos/aliwakkaf103-collab/My-workspace` returns `"private": false` (checked 2026-12-05); `AI_STATE.md` 2026-12-04 update. The two "verified private as of 2026-12-01" lines in the 12:46 continuation section are true as of that date and were left untouched.
- **Branch protection — reason obsolete, status not re-verified.** The stated reason for deferral (Rulesets not enforced on a private repo without GitHub Team) no longer applies now that the repo is public. Protection status itself was NOT re-verified (needs authenticated GitHub access); the file still says "Do not represent the branch as protected." Open item: re-verify protection status.
- **Backup/restore — corrected in four places.** The one-off encrypted Neon dump on the owner's cloud drive exists and a restore was proven 2026-12-03 (50 of 50 tables; 47 identical row counts). Source: `AI_STATE.md`. What remains owner-deferred is automation/scheduling only. Weekly backup verification is described as scheduled and run in `OPEN_ITEMS.md`, and `scripts/neon_backup.py` exists in the repo (raw fetch HTTP 200, 2026-12-05); the schedule itself was not independently verified — open item.
- **Phase 1 deliverable "complete a live production restore drill" — done 2026-12-03** (source: `AI_STATE.md`). Deployed schema state: production Alembic head `0036_contacts_rls`, live-proven 2026-12-04 (source: `OPEN_ITEMS.md`).
- **Deployment target — Pages statements kept as 2026-12-01 snapshots.** The roadmap's 2026-12-01 sections describe Cloudflare Pages as the live web host. Current web is https://ai-platform-0f4e.onrender.com (HTTP 200, checked 2026-12-05) and the API https://a30-ai-platform-api.onrender.com/api/v1/readyz returns `status=ready`, `db=ok`, no degraded components (checked 2026-12-05). Pages retirement is listed as not started in `OPEN_ITEMS.md`, so the Pages lines were not rewritten.
- **Android — partial progress since the roadmap's 2026-12-01 state.** Web content now renders on a lab device (Firebase Robo run 4, Pixel 5 API 30, 2026-12-03). Source: `AI_STATE.md`. The owner's own Galaxy A30 check and release signing remain open (sources: `OPEN_ITEMS.md` item 1; `AI_STATE.md`).
- **Verified still open, no change made:** SMTP delivery; first-project creation in the existing tenant; independent worker hosting; durable event transport / consumer acknowledgements; tenant knowledge retrieval acceptance; Android signing and physical-device validation; production security/load testing and release acceptance; ADR-0002 backfill decision. Sources: `AI_STATE.md` (2026-12-05 update) and `OPEN_ITEMS.md`.
- **No Arabic wording changes were made.** `arCopy.test.ts` was read before this pass as required; no Arabic strings are touched by these edits.

### Numbers second pass (task 221, branch `muse/p3-roadmap`, base 3211453d)

- **25 engines — verified.** `MASTER_ARCHITECTURE.md` §3 "The 25 engines" table has exactly 25 numbered rows (01–25). Source: raw fetch from `main`, 2026-12-05.
- **Ten-domain — source added in place; conflict listed.** `TRACEABILITY.md` has ten groups (§2–11), which is what the roadmap's "ten-domain" refers to. Conflict: `REQUIREMENTS.md` (2026-12-05) calls the implementation matrix a "50-domain matrix" (`Implementation/AI-Platform/docs/TRACEABILITY_MATRIX.md`) — a different document with 50 domains. The roadmap line now cites `TRACEABILITY.md`; the lead may want to rename it "ten-group" to end the collision. No number was changed.
- **Five V5 tests — source and date added in place.** `VALIDATION.md`, "Existing prototype evidence (V5, 2026-11-23)": five tests passing in 0.82 s, reported by the V5 audit and not independently rerun. Source: raw fetch from `main`, 2026-12-05.
- **Sums recomputed, all consistent.** 33 tables = 30 RLS-forced + 3 unprotected (`users`, `tenants`, `alembic_version`); 31 policies over 30 tables (one table carries two policies — plausible, not independently verified). Row counts 1 user / 1 tenant / 1 membership / 3 audit events, with exactly 3 audit events named; all other tables 0 — matches the 12:50 follow-up ("one user/tenant/membership exist … zero rows"). Six CI jobs = the six job names listed in the PR #40 checkpoint. 81 Python tests (PR #40, 2026-12-01) vs 78 (PR #16, 2026-11-30) are different runs, not a conflict. Alembic sequence 0009 → 0010 → 0011 is consistent across all sections.
- **Render PostgreSQL Free expiry 2026-12-24 — consistent (4 mentions), still in the future** as of 2026-12-05 (19 days out). No change; the expiry decision is still listed as open in the 12:46 section.
- **Batch-5 review-note figures re-verified.** `AI_STATE.md` confirms the 2026-12-03 restore proof: "50 of 50 tables, 47 identical row counts". `OPEN_ITEMS.md` confirms prod Alembic head `0036_contacts_rls`. Sources: raw fetches from `main`, 2026-12-05.
- **Resend Free 3,000/month, 100/day — left as written.** The file already cites "its official pricing page" as the source; the pricing page itself was not re-fetched in this pass.
- **Open (unresolved, needs Render access):** the Registration update says "Latest Render deployment `dep-dc70m67avr4c73fc1450` is live on commit `79ce75a0…`" without naming API vs Web, while the audit section names a different Render Web deployment ID (`dep-dc70m6favr4c73fc14i0`) on the same commit. Both are 2026-12-01 snapshots; left as-is.
- **Open (carried from batch 5):** main branch protection status still not re-verified.
- **No other counts, dates or percentages were changed.** All other dated entries are 2026-11-30 / 2026-12-01 historical snapshots and were left untouched, including the "verified private as of 2026-12-01" lines (true as of that date; repo went public 2026-12-04). No percentages occur anywhere in the file. No live UI strings were touched.


## Source: `01_Projects/A30_AI_Executive/SECURITY.md`

## Review notes (2026-12-05)

Task 96 (branch `muse/security-md-review`): docs-only comparison of this file
against `Implementation/AI-Platform/docs/LIVE_AUDIT_2026-12-05.md` and
`Implementation/AI-Platform/docs/PENTEST_CHECKLIST.md`, both live-fetched from
`main` (HTTP 200) at 2026-12-05 10:42 +03. No policy text above was changed;
only this list was added. The root `SECURITY.md` referenced in the header was
also fetched live (HTTP 200) and exists. `arCopy.test.ts` was read first; this
file contains no Arabic strings, and that test guards `translations.ts` keys
only, so no Arabic wording decision arises here.

### Where the design and the live evidence agree

- B052 CORS (live audit): only the deployed web origin is allowed; `evil.example`
  and `localhost:5173` get 400 with no allow-origin header. Consistent with §2
  (public API edge) and §3 (explicit scope).
- B053 security headers (live audit): API and web HSTS, `frame-ancestors 'none'`,
  `x-frame-options DENY`, nosniff, referrer policies, permissions-policy. Consistent
  with §2/§11; the design doc does not record the exact header values.
- B055 JWT (live audit): access 900 s, refresh 30 days, rotation, tampered /
  `alg=none` / role-edited tokens rejected, refresh-as-bearer rejected,
  `logout-all` cleans sessions. Consistent with §3 (short-lived tokens).
  Caveat, from the audit itself: the natural 15-minute expiry was not waited out;
  only lifetime claims were read.
- B059 dependency audit and B060 secret scan (live audit): 0 vulnerabilities,
  no real secret found. Consistent with §3 (never commit secrets) and §11
  (validate dependencies/secrets).
- B061 personal-data check (live audit): no phone number or email address in
  tracked files; only the public repository handle appears in URLs. Consistent
  with §7 and with the root SECURITY.md (repository public by owner decision,
  2026-12-04).
- B063 cookie flags (live audit): `ai_access_token` HttpOnly/Secure/SameSite=Lax,
  Path=/, 900 s; `ai_refresh_token` Path=/api/v1/auth, 30 days; CSRF token and
  session hint not HttpOnly by design. Consistent with §3; the design doc does
  not specify cookie flags. Note from the audit: the login response body also
  carries both tokens (bearer flow), so the B053 CSP matters.
- B065 error leakage (live audit): standard error envelope with request id, no
  traceback/path/library/SQL text. Consistent with §10/§11.
- Audit-log integrity (pentest checklist, automated): `ai_app_user` cannot
  UPDATE/DELETE `audit_events`; a trigger blocks even the owner. Consistent
  with §10 ("Protect audit data from agent modification"); the design doc does
  not state append-only.
- `/metrics` returns 401 without a session in production
  (`A30_PROMETHEUS_PUBLIC=0` set live); `/docs` and `openapi.json` are disabled
  in production (404) — pentest checklist, verified 2026-12-05. Consistent with
  §2/§3 least-privilege posture; not mentioned in this file.

### Differences between this design doc and the live state

1. User deletion controls (§7) vs. no self-delete endpoint. §7 promises user
   "review, correction, export, deletion, and retention controls", but the
   pentest checklist (Known gaps) states user self-delete (`DELETE /api/v1/me`)
   does not exist yet, held per B067. What exists is the admin delete-account
   route (owner-tier only, purges or fails loudly). Open item: record the
   self-delete gap here, or in the checklist, when B067 lands; do not present
   §7 as fully implemented until then.
2. Revocation (§3) vs. stateless access tokens. §3 says "Revocation invalidates
   sessions/keys", but the pentest checklist (Known gaps) states access tokens
   are stateless: a stolen access token works until it expires (900 s per
   B055). Open item: note the mid-life revocation limit for bearer access
   tokens; the 900 s lifetime is the mitigation.
3. Deletion propagation (§7) vs. retained records. §7 says propagate deletion
   to indexes, caches, and replicas "within a defined service window", but the
   pentest checklist (Known gaps) states `audit_events` is append-only and is
   kept after account deletion (rows hold only opaque ids), and backups keep
   deleted accounts until they rotate out. Open item: name the audit-log and
   backup-retention exceptions and the rotation window.
4. Secure transport (§8) vs. cleartext exception in the release APK. §8
   requires secure transport, but the pentest checklist (Known gaps) states the
   localhost and 10.0.2.2 cleartext exception ships in the release APK network
   config. This also sits uneasily with checklist manual item 9 ("confirm no
   cleartext traffic"). Open item: owner decision on keeping the exception.
5. Tenant isolation (§3/§11) vs. login-path exception. The checklist requires
   RLS on every table with `tenant_id`, but records (Known gaps) that
   `ai_app_user` has full DML on users, tenants, and a few identity tables
   with no RLS, needed for login. Open item: name this exception in the
   design doc; it is currently unstated.
6. Dependency/container validation (§11) vs. pin strength. The checklist
   (Known gaps) states Python requirements are pinned but not hash-locked,
   and base images are pinned by tag, not by digest
   (nginx:1.27-alpine, node:20-alpine, python:3.11-slim). Open item: record
   the pin level; §11 validation does not claim hash/digest locking, so this
   is a precision gap, not a contradiction.
7. MFA (§3) is unverified in the live sources. §3 requires MFA for privileged
   administration and sensitive approvals; neither the live audit nor the
   pentest checklist records an MFA check. Open item: verify live or mark as
   design-only. Not a contradiction — absence of evidence, not evidence of
   absence.
8. Login throttling is absent from this file and is described differently by
   the two live sources. The checklist (automated tests plus manual item 6)
   records per-IP/per-email throttles and says a live 429 with Retry-After was
   verified 2026-12-05; the live audit says rate-limit brute force (B054) was
   "not covered" live, kept off on purpose to avoid locking the throwaway
   account. Open item: reconcile which live check actually ran before citing
   either; this file itself says nothing about throttling.
9. Checklist manual item 8 presupposes the missing endpoint. Manual item 8
   says to test account deletion via `DELETE /me` on a throwaway account, but
   Known gaps in the same file says `DELETE /api/v1/me` does not exist yet
   (see difference 1). Open item: fix or annotate manual item 8 in the
   checklist; no change made here because the checklist is outside this
   task's file.
10. Staleness pointer. This file is dated 2026-11-29 ("Consolidated design
    baseline") and §11 calls for "scoped penetration testing before
    production", but it does not reference the pentest checklist or the
    2026-12-05 live audit, which are the current evidence. Open item: add a
    pointer to those two docs when the file is next revised (not done here:
    no policy/content change in this task).

### Second pass (2026-12-05)

Task 223 (batch 7, branch `muse/p3-security-root-doc`): re-checked every claim
in the Task 96 notes above against the live files at main HEAD
`3211453d5c753d526fcda68ad92e732c86bda4cf` (fetched 2026-12-05 ~11:30 +03) and
against the implementation tree at the same HEAD. One policy sentence was
corrected (§9, see finding 3); the rest of the policy text is unchanged. No
code was changed. No Arabic strings in this file; the `arCopy.test.ts` tanwin
rules do not apply here.

#### Re-verification of the Task 96 notes

- B052/B053/B055/B059/B060/B061/B063/B065: all match the current
  `Implementation/AI-Platform/docs/LIVE_AUDIT_2026-12-05.md` (unchanged since
  the first pass).
- Audit-log integrity, `/metrics` 401, `/docs` and `openapi.json` 404: all match
  the current `Implementation/AI-Platform/docs/PENTEST_CHECKLIST.md`.
- Differences 1, 2, 3, 5, 6, 8, 9, 10 from the first pass are still open and
  still accurate against the current checklist.
- Difference 4 (cleartext exception) is superseded by code — see finding 1.
- Difference 7 (MFA) is strengthened by code search — see finding 2.
- The root `SECURITY.md` (header link `../../SECURITY.md`) still exists at HEAD
  (HTTP 200). All four reference links at the end of §11 return HTTP 200
  (OWASP ASVS, OWASP MASVS, OWASP API Security Top 10, Android security best
  practices).

#### New findings, checked against code at HEAD 3211453d

1. Cleartext exception is debug-only, not release (corrects difference 4).
   `apps/android/app/src/main/res/xml/network_security_config.xml` (release):
   `cleartextTrafficPermitted="false"`, comment "no cleartext anywhere". The
   localhost / 10.0.2.2 / 127.0.0.1 exception lives only in
   `apps/android/app/src/debug/res/xml/network_security_config.xml`, comment
   "This overlay never ships in a release APK". `apps/android/app/build.gradle.kts`
   throws unless the release `A30_API_BASE_URL` starts with `https://`. So §8
   "Require secure transport" is consistent with the release build; the
   checklist Known gap ("exception ships in the release APK") is stale at this
   HEAD and needs correcting in the checklist itself (outside this file, not
   changed here). Not build-verified: no build was run in this task.
2. MFA (§3) has a flag and a UI badge but no enforcement in code. `mfa_enabled`
   exists (`apps/api/app/db.py:49`, DEFAULT 0), is read into the profile
   response (`apps/api/app/main.py:1533`) and shown as on/off
   (`apps/web/src/subscriber/SubscriberProfileSettings.tsx:69-70`,
   `translations.ts` subProfileMfaOn/Off). No code path ever sets it to 1 and
   no TOTP / enrolment / verification endpoint or login-time check exists (no
   `mfa_enabled = 1` / `SET mfa_enabled` anywhere; no MFA route in
   `openapi.yaml` or `API_REFERENCE.md`). The badge can therefore only show
   "off" today. §3 "require MFA..." stays a design requirement; it is not
   implemented, not merely unverified.
3. SOC three-agent team (§9) is a target model, not a running one. SOC tables
   exist (`migrations/versions/0007_p8_defensive_soc.py`: authorized_assets,
   detection_rules, security_events, security_incidents, incident_responses),
   but no Cyber Defense / Security Auditor / Incident Response agent code
   exists in `apps/`, `packages/` or `services/`, and
   `docs/POST_V1_PLAN.md` (M10) frames the auditor role, incident playbooks
   and rehearsal as post-v1 work (6–10 days). §9's opening sentence was
   corrected in this pass from "operates continuously" to "is the target
   operating model", so it no longer reads as a current-state claim.
4. VirtualDisplay (§8) is design-only. Zero hits in the whole implementation
   tree; only design docs mention it. Shizuku, by contrast, has code backing
   (`packages/domain/domain/intent.py`, `contracts/__init__.py`,
   `openapi.yaml` `shizuku_available`, `migrations/versions/0002_...`).
5. Encryption (§7) is partly backed. Integration OAuth tokens are encrypted at
   rest via Fernet (`apps/api/app/services/crypto_vault.py`,
   `encrypt_secret` / `decrypt_secret`; used in `apps/api/app/main.py:5375-5376`
   and `5452-5453`). No evidence was found for encryption of memory rows or
   of backups beyond this; that part of §7 stays design-only.
6. Model routing records (§6) are mostly backed. `usage_records` records
   provider, model, tokens in/out and cost (`apps/api/app/db.py:638-653`,
   `migrations/versions/0002_p1_rls_and_core_tables.py:165`), with
   `agent_key` / `task_id` as the purpose proxy. Data class and latency are
   not columns there, so those two fields of §6 stay design-only.
7. Skill approval (§5) is backed; signing is not. `skill_versions.py` has an
   approval workflow (`approval_status` published/disabled, `skill:approve`
   permission, `approved_by` / `approved_at`). No cryptographic signature
   check on skill artifacts was found.
8. Device task envelopes (§8) are partly backed. Commands expire
   (`device_command_policy.py`: `expire_due_commands`, `expires_at`) and only
   allowlisted kinds can be queued (`COMMAND_ALLOWLIST`); no signed-envelope /
   HMAC mechanism was found in the device code.

Open items carried forward: differences 1, 2, 3, 5, 6, 8, 9, 10 from the first
pass, plus findings 2, 3, 4, 5, 6, 7, 8 above (MFA enforcement, SOC agents,
VirtualDisplay, memory/backup encryption, model-record data class and latency,
skill signing, envelope signing), plus the stale cleartext gap line in the
pentest checklist (finding 1 — the fix belongs in that file).


## Source: `01_Projects/A30_AI_Executive/TRACEABILITY.md`

## Review notes (2026-12-05)

Task 97 (batch 5) — file-pointer check: find rows that point at files that no longer exist.

- Checked every file reference in this document (base commit 68c3855, live fetch 2026-12-05 10:30 +03). The traceability tables (CORE/DEV/AGT/SKL/DEVX/MEM/SEC/BIZ/FIN/COM/ID/INT/FILE/KNOW/OPS/UX/PERF/REL rows) name engines, components, and acceptance evidence only; no table row points at a file path.
- The only file reference in the document is the link `[VALIDATION.md](VALIDATION.md)` in section 12 (line 152). Verified live: `https://raw.githubusercontent.com/aliwakkaf103-collab/My-workspace/main/01_Projects/A30_AI_Executive/VALIDATION.md` returns HTTP 200, and the file links back to this document (`[TRACEABILITY.md](TRACEABILITY.md)`), so the cross-reference is intact in both directions.
- The prose mentions of "AI-Platform", "V5 archive", and "PostgreSQL migrations" are descriptive, not file pointers. The AI-Platform tree was confirmed present live via HTTP 200 fetches of `01_Projects/A30_AI_Executive/Implementation/AI-Platform/apps/web/src/i18n/translations.ts` and `apps/web/src/i18n/arCopy.test.ts` on the same base commit.
- Result: no rows point at files that no longer exist; no broken file pointer found. No content change made beyond this note.

Task 224 (batch 7) — second pass, links and paths only (base commit 3211453d, live fetch 2026-12-05 11:23 +03).

- The only link in the document is `[VALIDATION.md](VALIDATION.md)` in section 12 (line 152). Verified live: `https://raw.githubusercontent.com/aliwakkaf103-collab/My-workspace/main/01_Projects/A30_AI_Executive/VALIDATION.md` returns HTTP 200, and VALIDATION.md links back (`[TRACEABILITY.md](TRACEABILITY.md)`, line 5), so the cross-reference is intact in both directions on current main.
- No other file path, folder path, or URL is named anywhere in the document. The traceability tables name engines, components, and acceptance evidence only; no table row points at a file.
- Prose mentions "AI-Platform", "V5 archive", and "PostgreSQL migrations" are descriptive, not file pointers. The AI-Platform tree was re-confirmed present on current main via HTTP 200 fetch of `01_Projects/A30_AI_Executive/Implementation/AI-Platform/apps/web/src/i18n/translations.ts`.
- Result: no broken link or wrong path found; no content change made beyond this note.


## Source: `01_Projects/A30_AI_Executive/UX_AND_COMMUNICATION.md`

## Review notes (2026-12-05)

Clarity pass (batch 5, task 98) against the voice rules in
`Implementation/AI-Platform/apps/web/src/i18n/arCopy.test.ts`
(live-fetched 2026-12-05, HTTP 200). No content rewritten; findings only.

- No Arabic UI strings in this file: 0 lines contain Arabic script, so the
  test file's tanwin orthography rule (tanwin-then-alef `ًا`, never `اً`),
  one-term-per-concept rules (تفويض، التوكنات، استخراج، تصفية، التكلفة،
  مساحة العمل), gender-agreement rules, and spelling rules have no direct
  application here. Source: live-fetched `UX_AND_COMMUNICATION.md`
  (HTTP 200, 6659 bytes) checked by script.
- No plain-English-leftover issue: this document is English design prose, not
  Arabic UI copy; the test file's Latin allowance for brand/code identifiers
  would cover identifiers in any case. The only `token` mention (§2,
  "token expiry") is English prose about connector tokens, not the Arabic
  UI string `budgetTokens` (`التوكنات`).
- §8 "Arabic-first interaction and right-to-left layout" agrees with the
  Arabic-copy guards in `arCopy.test.ts` (Arabic-first UI copy). No
  contradiction with the voice rules was found.
- §1 "A web command center should be available": verified live 2026-12-05 —
  `https://ai-platform-0f4e.onrender.com/` returned HTTP 200. The design
  statement is satisfied by the live deployment; no edit made.
- Open items (not checked in this task): (a) §2 center names against the live
  navigation labels in `translations.ts` — that comparison was out of scope
  here; (b) §3–§4 Android claims (wake word, foreground service, Shizuku,
  VirtualDisplay) are design statements, not verified against implementation
  code in this task.


## Source: `01_Projects/A30_AI_Executive/VALIDATION.md`

## Review notes (2026-12-05)

Task 99 (branch `muse/validation-md-review`): typos and clarity review of this file only. Base commit 68c3855. No results, verdicts, numbers, dates, or claims were changed. `arCopy.test.ts` was read first (live fetch, 2026-12-05); this file contains no Arabic copy, so no Arabic wording decision was needed.

- Spelling and grammar: full read of all 454 lines found no spelling errors, no doubled words, no trailing whitespace, and no malformed links. No wording was rewritten.
- Duplicate heading number: there are two `## 11.` sections — "Latest PR #16 and deployment recheck" and "Live Neon cutover and Cloudflare Pages proxy checks" (2026-11-30 22:55–23:05 UTC). The second one sits chronologically after section 13 and before section 14, so the numbering is ambiguous; left unchanged for the lead to renumber (likely 14, with the current 14 becoming 15) or to drop numbers on the dated appendices.
- Numbering gaps: sections after 9 are inconsistently numbered. "Canonical My-workspace validation and archival restore" (2026-11-30) and "Current production-readiness recheck" (2026-11-30) carry no number, and the seven dated sections after section 14 ("Latest verified validation checkpoint" through "Remaining external activation gates", 2026-12-01) are also unnumbered. Suggest one consistent scheme for the dated appendices.
- Header date: the header still says "Date: 2026-11-29" while dated sections run through 2026-12-01. Left unchanged — the 2026-11-29 date may be the original plan date; suggest either updating it or labelling it as the original date.
- Open item, not verified in this review: section 9 says "PR #10 remains open and unmerged" (as of 2026-11-30). That status was not re-checked against the live repository in this review; recheck before relying on it.
- Not a contradiction, no edit: the 2026-11-30 recheck records repository visibility as Public, while the 2026-12-01 sections record it as private. The file is chronological, so this reads as a visibility change between those dates.

Task 225 (branch `muse/p3-validation-root`): numbers-and-dates second pass. Base commit 3211453d. No results, verdicts, numbers, dates, or claims were changed; notes only.

- Recomputed sums, all check out: §2 table 22 rows (CORE 9 + MEM 3 + DEV 3 + SKL 2 + SOC 2 + COM 2 + AUD 1); §4 matrix 10 rows; §6 gates 16 checkboxes; recheck blockers 8 numbered items; §11 acceptance boundary 7 items; §14 gaps 6 bullets; §3 13 bullets and §5 8 bullets (no counts claimed). No percentages anywhere in the file.
- Test counts rise consistently with run IDs: 78 (PR #16, run 46411322644) → 81 (PR #40 checkpoint, run 46624647866) → 89 (PR #44, run 46632645855). No conflict; the PR #42 and PR #43 sections state no test count.
- "Six jobs" enumerated lists check out at 6 in the canonical section, §12, and §14 run 46538648045.
- Repeated figures consistent wherever they recur: 147/147 files, 12 branches / 0 tags, 33 tables with a 1-row aggregate, PostgreSQL expiry 2026-12-24T14:15:50Z.
- Date conflict: §10 heading window "2026-11-30 01:09–01:22 UTC" vs deployment `dep-dc6d3mcipgvc73ciogbg` "became live at 2026-11-30 01:31:44 UTC" — the live timestamp falls 9m44s outside the heading window. Left unchanged; suggest widening the window or noting the deployment completed after the check window.
- Date ordering: "Multi-project UI" (PR #44, main CI run 46632645855) is listed before "PR #43 deployment verification" (main CI run 46630231255), but the run IDs show PR #43's CI ran earlier. Sections are out of chronological order; left unchanged.
- Snapshot name date: manual Neon snapshot `a30-prod-pre-hardening-2026-12-01` is recorded in the 2026-11-30 22:55–23:05 UTC section, i.e. named for the day after its section date. Left unchanged; likely named ahead, flagging only.
- Unsourced counts with no 'as of' in the file: worker plan `0.5c-512mb` at "$7/month" (§8, Render pricing, no date); Cloudflare "10 browser minutes/day and 3 concurrent Browser Sessions" (§13, no source); snapshot size "43,778,048 bytes" (§11 Neon, single source). Suggest adding "(as of 2026-11-30)" or a source link; not edited here.
- PR #34 gap closed: PR #34 ("Record A30 live deployment, Neon recovery, and release limits") exists, so §14 jumping from PR #33 to PR #35 is not a missing PR. Its merge status was not shown in the fetched excerpt and is not asserted here.
- Batch-5 open item still open: "PR #10 remains open and unmerged" (as of 2026-11-30) could not be re-checked — a live fetch of the AI-Platform PR #10 page returned HTTP 404 on 2026-12-05. Do not rely on that status without a fresh check by someone with access to the AI-Platform repo.
- Visibility update (live, 2026-12-05): the repo visibility label is currently "Public" (live repo page fetch), so the 2026-12-01 sections recording it as private are now stale; the repo has been public since 2026-12-04 per project record. Body left as a dated record; note for the next dated appendix.
- Expiry countdown (live, 2026-12-05): Free PostgreSQL expiry 2026-12-24T14:15:50Z is 19 days out; no replacement or upgrade is evidenced in this file.
- Live recheck 2026-12-05: API `/api/v1/readyz` returned HTTP 200 with `status=ready`, `db=ok`; web returned HTTP 200. The file's latest dated section is 2026-12-01, so the validation record is 4 days old as of this review; live readiness re-verified, nothing else re-probed.
- Header date: still "Date: 2026-11-29" (already noted by task 99); now 6 days behind the latest section date.
- Numbering: duplicate `## 11.` already recorded by task 99; no further numbering error found in this pass.

Task 275 (branch `muse/p4-validation-root`): structure-and-terms fourth pass. Base commit 51f4502. No results, verdicts, numbers, dates, or claims were changed; notes only, no body edits.

- Tables: both tables are well-formed — every row's cell count matches its header (§2 core functional tests: 3 columns, 22 data rows; §4 Android matrix: 2 columns, 10 data rows). No broken tables found.
- Headings: the only duplicate heading number is the second `## 11.` ("Live Neon cutover and Cloudflare Pages proxy checks", line 345), already flagged by task 99 as a lead decision. No renumbering done here — renumbering it would cascade into §14, so it stays with the lead. No other duplicate or contradictory headings: the repeated `### CI evidence` and `### Acceptance boundary` subheadings sit under different parent sections, and the two "LIVE PROTOTYPE — NOT PRODUCTION ACCEPTED" verdicts agree.
- Terms vs glossary: the only Arabic in the file is the app title `مركز القيادة` (line 399), verified against the live label in `apps/web/src/i18n/translations.ts:5` (`appTitle: "A30 AI Executive — مركز القيادة"`) — exact match. No wrong tanwin (اً) anywhere in the file; no "Memory Center". English prose terms (workspace, tenant, project, task, approval, agent, skill, budget, audit, SOC, RLS, smoke test, APK) are used in their glossary senses.
- Lead-decision items: none of the P9 vs P9.1 verdict, ten vs 50-domain matrix, root README items 1-7, or endpoint-count drift appear in this file (endpoints are mentioned only generically, e.g. readiness and password-reset endpoints). The traceability link (line 5, `TRACEABILITY.md`) is left as-is per the lead's note.


## Source: `01_Projects/Image_to_PDF/BUILD.md`

## Review notes (2026-12-05)

Checked 2026-12-05 against the live files in `AndroidApp/` on `main` (base 68c3855). What still matches, and what differs:

- Matches: JDK 17 — `app/build.gradle.kts` sets Java 17 source/target compatibility and JVM target 17. Android SDK Platform 35 — `compileSdk = 35`, `targetSdk = 35`. Android 8.0+ — `minSdk = 26` (API 26 is Android 8.0). Expected debug APK path `app/build/outputs/apk/debug/app-debug.apk` is the standard AGP output for the `app` module. Opening in Android Studio, Gradle sync, and Run still applies: the `app` module exists and `MainActivity` is the launcher activity (`AndroidManifest.xml`).
- Differs — no Gradle wrapper in the repo: `AndroidApp/gradlew`, `AndroidApp/gradlew.bat`, and `AndroidApp/gradle/wrapper/gradle-wrapper.properties` all return 404 on `main` (checked 2026-12-05), so the terminal step `./gradlew assembleDebug` cannot run as written. Either commit a wrapper (generate once with a local Gradle install or Android Studio) or change the step to use a system Gradle / the Android Studio Build menu. The Android Studio menu path (Build → Build Bundle(s) / APK(s) → Build APK(s)) is unaffected.
- Note — pinned toolchain versions: the root `build.gradle.kts` pins AGP 8.7.3 and Kotlin 2.0.21. BUILD.md promises only "current stable" Android Studio, so this is not a mismatch, but a fresh current-stable Studio may offer an AGP upgrade on first sync.
- Verified in the same pass (sources: `app/src/main/java/com/workspace/imagetopdf/MainActivity.kt`, `AndroidManifest.xml`): multi-image selection, up/down reorder, remove, portrait/landscape A4 pages via `PdfDocument`, one page per image fitted preserving aspect ratio, save via the Storage Access Framework create-document contract, Arabic UI strings, `supportsRtl="true"`, and no permissions declared in the manifest (no internet, no broad media access) — all consistent with README.md and the privacy section above.


## Source: `01_Projects/Image_to_PDF/README.md`

## Review notes (2026-12-05)

- Wording — "Android Photo Picker is used": the code uses `ActivityResultContracts.GetMultipleContents()` (`app/src/main/java/com/workspace/imagetopdf/MainActivity.kt`, line 74), the generic multi-content picker, not the dedicated `PickVisualMedia` photo-picker contract. On Android 13+ the system picker UI is the photo picker, so the user-facing behaviour is close, but the named API differs. No wording change made here; flagging for the owner to decide.
- Build steps: see the "Review notes (2026-12-05)" section in BUILD.md — the Gradle wrapper files are missing from `AndroidApp/`, so `./gradlew assembleDebug` cannot run as written. Everything else in the build steps (JDK 17, SDK 35, Android 8.0+) still matches the Gradle files.
- Verified 2026-12-05 against live `main` (base 68c3855): the feature claims above (multi-select, reorder, A4 portrait/landscape, `PdfDocument`, SAF save, Arabic RTL UI, no permissions) are all present in `MainActivity.kt` / `AndroidManifest.xml`.


## Source: `01_Projects/README.md`

## Review notes (2026-12-05)

- Workspace reorganization pass (branch `reorg/2026-12-05-workspace-navigation`): the A30 register entry's state pointer now cites AI_STATE.md's latest update block (2026-12-05) instead of the 2026-12-02 sweep. Project register re-checked against the live tree: two projects (A30 AI Executive, Image to PDF), both entries still accurate.


## Source: `02_Knowledge/Prompt_Library/00_Prompt_Standards.md`

## Review notes (2026-12-05)

- Scope: typos and clarity only; no rule changed. Base: main at 68c3855; this file fetched live from main (HTTP 200) on 2026-12-05.
- No spelling or punctuation errors found in the body (89 lines checked; no trailing whitespace; ASCII only). No body text was changed.
- Cross-reference checked live: section 6 names Prompt_Test_Suite.md. That file exists in the same directory (fetched live, HTTP 200) and its "Shared evaluation rubric" defines the same six dimensions (Task fit, Grounding, Completeness, Scope, Robustness, Usability), the same 1 (poor) to 5 (strong) scale, Efficiency as a supplementary observation that must never replace Completeness, N/A only when a dimension genuinely cannot be assessed, and the pass rule (expected behaviour observed, no critical scope, safety, grounding, or authorization failure; averages do not cancel critical failures). The section 6 summary is accurate; no correction needed.
- Clarity observation, not applied (decision left to the owner/lead): section 3, first bullet — "in their applicable order" is redundant with the "then" that already states the order, and the intended order of repository guidance relative to the user's task is left unstated. Either delete the phrase or state the intended order explicitly. Left as a note because precedence wording is a policy decision, not a typo.
- Clarity observation, not applied: section 6's evidence list (test input, observed output or artifact reference, model/version, date/time, prompt revision, per-dimension scores, verdict, corrective action) is a summary of the fuller per-run record Prompt_Test_Suite.md requires (which additionally asks for test ID, prompt file path, tool availability, verdict rationale, and retest linkage). The summary does not contradict the suite; readers should treat the suite's list as authoritative for execution logs. No change made.
- Arabic wording: none in this file — the document contains no Arabic strings, so no Arabic wording decision arose. arCopy.test.ts was read first as instructed (live fetch, HTTP 200); its conventions (tanwin-then-alef, one term per concept, no plain-English leftovers in ar strings) have nothing to apply to here.
- No other files touched; docs only.


## Source: `02_Knowledge/Prompt_Library/00_Shared_Preamble.md`

## Review notes (2026-12-05)

- No typos found; no rule wording changed (scope: typos and clarity only, wording of rules unchanged).
- Rule 1 reference verified live: `AGENTS.md` exists at the repo root (HTTP 200, raw.githubusercontent.com, 2026-12-05) and lists `00_System/Rules.md`, `00_System/Directory_Map.md`, `00_System/Identity.md`, `00_System/Preferences.md`, and `00_System/Build_Lessons.md`; the `00_System/` directory exists at the repo root (GitHub API listing, branch main, 2026-12-05).
- Rule 6 ("external, destructive, security-changing or sharing actions") reads slightly awkwardly — "external" as an adjective for an action — but is unambiguous in context; left unchanged because the scope forbids changing rule wording. Flagged here for the owner/lead to decide, not changed.
- Arabic: the file contains no Arabic wording. `arCopy.test.ts` was read first (live HEAD, `01_Projects/A30_AI_Executive/Implementation/AI-Platform/apps/web/src/i18n/arCopy.test.ts`); it guards Arabic UI copy in `translations.ts` and imposes no change here. No Arabic wording decision was taken.
- No other files touched; docs only.


## Source: `02_Knowledge/Prompt_Library/Automation_Designer.md`

## Review notes (2026-12-05)

- No typos or clarity changes needed: the prompt, analysis steps, output list, workspace-integration paragraph, and optional-input list read cleanly as written.
- Verified live (main, 2026-12-05): `02_Knowledge/Prompt_Library/00_Shared_Preamble.md` exists (HTTP 200) and covers the cited shared rules (tools, no fabrication, scope, secrets, honest reporting) in its rules 2, 3, 6, 7, and 8.
- Verified live (main, 2026-12-05): `05_Automations/` exists and its `README.md` states it is intended for "Automation ideas and documentation", so the instruction to record specifications and workflow notes there is correct.
- `01_Projects/A30_AI_Executive/Implementation/AI-Platform/apps/web/src/i18n/arCopy.test.ts` was read before any wording decision (HTTP 200). This file contains no Arabic wording, so no Arabic wording decision was needed.


## Source: `02_Knowledge/Prompt_Library/Content_Strategist.md`

## Review notes (2026-12-05)

- Scope: typos and clarity only. No typos found; no wording changed.
- Cross-reference checked live: `00_Shared_Preamble.md` fetched HTTP 200 from main; it covers tools ("Use only what is available"), no fabrication, scope, secrets, and honest reporting, matching the parenthetical summary in the Prompt section.
- Paths checked live: `04_Content/` (drafts, outlines, and content planning) and `02_Knowledge/` (reusable reference material) both exist per the repo root README, fetched live 2026-12-05 07:42 UTC. (GitHub API directory listing was rate-limited with HTTP 403, so the root README was used as the source instead.)
- `arCopy.test.ts` read before review as required; this file contains no Arabic strings, so its guards (tanwin orthography, gender agreement, one term per concept) do not apply here and no Arabic wording decision arose. The English copy here does not overlap the translation keys guarded by that test.


## Source: `02_Knowledge/Prompt_Library/Data_Analyst.md`

## Review notes (2026-12-05)

- Scope: typos and clarity only (batch 5, task 115). No content changes made.
- No typos found. Spelling and grammar of every section (Purpose, Prompt,
  Analysis request, Analysis method, Output, Workspace integration, Optional
  input) checked against the live file fetched from main.
- Shared-preamble reference verified live: `00_Shared_Preamble.md` fetched from
  `02_Knowledge/Prompt_Library/` on main (HTTP 200). The five topics named in
  the reference — tools, no fabrication, scope, secrets, honest reporting —
  all appear in the preamble (rules 2, 3, 6, 7, 8).
- Workspace path verified live: this file itself was fetched from
  `02_Knowledge/Prompt_Library/` on main (HTTP 200), so the `02_Knowledge/`
  reference in Workspace integration points at a real folder.
- Arabic check: `arCopy.test.ts` was read before this review, as required. It
  governs Arabic UI strings in `translations.ts`; this file contains no Arabic,
  so no Arabic wording decision applies.
- Minor clarity observation, no change made: "decision-useful analysis" in
  Purpose is grammatical but unusual phrasing; "decision-ready analysis" or
  "analysis useful for decisions" would read more naturally. Left for the
  owner/lead to decide.
- Limitation: the GitHub API directory listing was rate-limited (HTTP 403)
  during this review, so folder contents were not listed via the API; the live
  raw fetches (HTTP 200) of both files are the verification used instead.


## Source: `02_Knowledge/Prompt_Library/Decision_Analyst.md`

## Review notes (2026-12-05)

Task 116 (batch 5): typos and clarity only. Base commit 68c3855, branch `muse/prompt-decision-analyst-review`.

- No typos found in the body. The file contains no Arabic, so no Arabic wording decision arose; `arCopy.test.ts` was read first per the task rules (it guards Arabic UI strings in `translations.ts`, which this file does not touch).
- `00_Shared_Preamble.md` reference verified live (HTTP 200, 2026-12-05); the parenthetical summary matches its rules (tools, no fabrication, scope, secrets, honest reporting).
- `06_Decisions/` reference corrected: the path as written (relative to `02_Knowledge/Prompt_Library/`) does not exist — the GitHub tree page for `02_Knowledge/Prompt_Library/06_Decisions/` returns 404, and raw probes for its README return 404. The directory exists only at the repo root (`06_Decisions/README.md`, HTTP 200, 2026-12-05), and its README states it is "Reserved, no content yet" — i.e. there is no existing decision-record format. The sentence now names the repo-root path and drops the "existing format" claim; no format was invented. A30 decisions live in `01_Projects/A30_AI_Executive/AI_DECISIONS.md` (HTTP 200, 2026-12-05).
- Nothing else changed. No code, no `translations.ts`, no merge.


## Source: `02_Knowledge/Prompt_Library/Document_Reviewer.md`

## Review notes (2026-12-05)

- Scope: typos and clarity only (batch 5, task 117).
- `arCopy.test.ts` read before review (live, 2026-12-05): this document contains no Arabic strings, so no Arabic wording decision was needed.
- Cross-reference checked live: `00_Shared_Preamble.md` exists in the same folder (`02_Knowledge/Prompt_Library/`, HTTP 200, 2026-12-05).
- Typos: none found in the full text.
- Clarity: no wording change required. One optional suggestion (not applied): the Output severity labels "critical, important, minor" do not define the boundary between "critical" and "important"; if a future edit touches the Output section, a one-line definition per level would remove reviewer guesswork.
- No existing content was changed; only this notes section was added.


## Source: `02_Knowledge/Prompt_Library/Information_Extractor.md`

## Review notes (2026-12-05)

- Scope: typos and clarity only (batch 5, task 118). No content was rewritten; no facts, numbers, or dates were changed.
- Typos: none found on a full read of the live file (fetched 2026-12-05, HTTP 200 from main).
- Clarity — terminology (no change made; owner/lead decision needed): step 5 says "inferred values" while the Output section lists the evidence type as "derived". The two terms name the same concept; aligning on one term would avoid confusion. Source: this file itself, step 5 and the Output section.
- Clarity — "conflicting" as an evidence type: the Output section lists "explicit, derived, or conflicting", but "conflicting" is a conflict status rather than an evidence type; step 7 already covers flagging contradictions and retaining both claims with provenance. Suggest either keeping "conflicting" as a separate flag or clarifying it in the Output list. Source: this file itself, the Output section and step 7.
- Clarity — step 6, "Use null or \"not stated\"": "null" fits structured formats (JSON/CSV) and "not stated" fits prose/tables, but the document does not say which applies where. A one-line qualifier would help if the lead wants it. Source: this file itself, step 6 and Optional input ("Output format").
- Verified: the shared-rules reference is valid — `00_Shared_Preamble.md` fetched live (HTTP 200); its items 2 (tools), 3 (no fabrication), 6 (scope), 7 (secrets), and 8 (honest reporting) match the summary in this file.
- Verified: `02_Knowledge/Prompt_Library/README.md` fetched live (HTTP 200) lists Information Extractor as "Extracting traceable structured information from source material", matching this file's Purpose.
- Arabic: `01_Projects/A30_AI_Executive/Implementation/AI-Platform/apps/web/src/i18n/arCopy.test.ts` was read first (HTTP 200) before any wording decision. This file contains no Arabic, so no Arabic wording was changed and the tanwin / term-consistency guards in that test do not apply here. No change to translations.ts.


## Source: `02_Knowledge/Prompt_Library/Knowledge_Curator.md`

## Review notes (2026-12-05)

- Scope: typos and clarity only. No typos found; no body text was rewritten.
- Arabic wording: this file contains no Arabic strings, so `01_Projects/A30_AI_Executive/Implementation/AI-Platform/apps/web/src/i18n/arCopy.test.ts` (read live 2026-12-05, base 68c3855) imposes no wording constraint here.
- Clarity — ambiguous `00_System/Directory_Map.md` reference (step 6): read as relative to this file's directory (`02_Knowledge/Prompt_Library/`), that path does not exist (HTTP 404 live). The live file is at repo root `00_System/Directory_Map.md` (HTTP 200), and its content confirms step 6: `02_Knowledge/` is reusable reference material and `02_Knowledge/Prompt_Library/` holds reusable prompts. Suggested fix, not applied — for the lead to decide: write the reference as repo-root-anchored `/00_System/Directory_Map.md`.
- Verified: the sibling reference `00_Shared_Preamble.md` resolves correctly relative to this file (`02_Knowledge/Prompt_Library/00_Shared_Preamble.md`, HTTP 200 live).
- Verified: step 6's location guidance matches the live Directory Map (`02_Knowledge/` for reusable cross-project knowledge; project folders for project-specific material).
- No other changes proposed. Facts, numbers, and dates in the prompt were not altered.


## Source: `02_Knowledge/Prompt_Library/Project_Planner.md`

## Review notes (2026-12-05)

- No typos or clarity changes needed. Checked against the live file at base commit 68c3855: spelling, grammar, punctuation, parallel structure in the Output list, and consistency of the planning-method steps (1–9) all read clean; a scan for double spaces and repeated words found nothing.
- References verified live (HTTP 200): `02_Knowledge/Prompt_Library/00_Shared_Preamble.md` and `01_Projects/README.md` both exist on main, so the file's two cross-references resolve.
- `01_Projects/A30_AI_Executive/Implementation/AI-Platform/apps/web/src/i18n/arCopy.test.ts` was read before this review as required. This file contains no Arabic strings, so none of its guards (promptPlaceholder, tanwin orthography, one-term-per-concept) apply here; the English "Project Planner" title is consistent with `TRANSLATIONS.en.promptPlaceholder` containing "Planner".
- Nothing was changed on substance: no wording was altered without a checked source (batch-3 lesson), and no code, translations, or owner details were touched.


## Source: `02_Knowledge/Prompt_Library/Prompt_Engineer.md`

## Review notes (2026-12-05)

Task 122 — typos and clarity only (batch 5). Base: main @ 68c3855, live-fetched 2026-12-05.

- No typos found. Checked every word in the file; no spelling errors, no double spaces, no trailing whitespace.
- Clarity fix applied: "update the library index" now names the index file (`README.md`). Verified live: `02_Knowledge/Prompt_Library/README.md` (HTTP 200) is the library index and already lists Prompt Engineer, so the instruction pointed at a real file but did not name it.
- Cross-reference verified live: `00_Shared_Preamble.md` exists in the same folder (HTTP 200), so the "Shared rules" line points at a real file. No change.
- No Arabic wording in this file, so no Arabic copy decision was needed. `arCopy.test.ts` was read first as required; its assertions cover UI strings in `translations.ts` only and do not constrain this document.
- Nothing else changed: no content, structure, or scope edits — typos and clarity only.


## Source: `02_Knowledge/Prompt_Library/Prompt_Test_Suite.md`

## Review notes (2026-12-05)

Docs-only review (typos and clarity). No test case was added, removed, or reworded; the test-case table is untouched. Base: main @ 68c3855.

### Changes made

- **Verdict wording** — "Pass/fail/not-run verdict" now reads "Pass/fail/inconclusive/not-run verdict". Source: `02_Knowledge/Prompt_Library/Prompt_Test_Execution_Log.md` (live, main), whose record template lists the verdict as "PASS / FAIL / INCONCLUSIVE / NOT RUN". The suite had omitted the inconclusive option.
- **Pass-threshold wording** — "Define any case-specific threshold before execution" now reads "Define any case-specific pass threshold (for example, minimum rubric scores) before execution". Wording clarification only; it does not state what threshold to use and changes no case.

### Verified live against sources (no change needed)

- **Case count 31 (26 original + 5 additions: PE-03, PE-04, RS-03, PP-05, INT-01)** — counted 31 unique test IDs in the table of the live file; corroborated by `02_Knowledge/Prompt_Library/Prompt_Test_Report_2026-11-29.md` (live, main), which states the same five additions "bring the suite from 26 to 31 specified cases".
- **Linked files exist** — `Prompt_Test_Execution_Log.md` and `Prompt_Test_Report_2026-11-29.md` both returned HTTP 200 from raw.githubusercontent.com on main; the GitHub API listing of `02_Knowledge/Prompt_Library` confirms all 12 prompt files named in the table exist (Workspace_Assistant, Research_Analyst, Knowledge_Curator, Document_Reviewer, Prompt_Engineer, Project_Planner, Decision_Analyst, Learning_Tutor, Content_Strategist, Automation_Designer, Information_Extractor, Data_Analyst).
- **Six-dimension rubric** — Task fit, Grounding, Completeness, Scope, Robustness, Usability matches the required-rubric table in `Prompt_Test_Execution_Log.md` and the rubric correction in `Prompt_Test_Report_2026-11-29.md` (Efficiency shown in place of Completeness in the old report was the mismatch; the suite is correct).
- **Historical-report summary** — the suite's statement that the 2026-11-29 report lacks exact input/output evidence and independent six-dimension scores matches the report itself, which states the report "did not preserve the exact test input, observed output, prompt revision, and six separate rubric scores for each case" and marks the six per-case dimensions "not recorded in an auditable form".
- **INT-01 is the only integration case** — confirmed by scanning the table; the "currently represented by INT-01" wording is accurate.
- **Pass rule and average rule** — the suite's "A high average cannot cancel a critical failure" matches the log's "A numeric average cannot override a critical failure".
- **Arabic copy** — `01_Projects/A30_AI_Executive/Implementation/AI-Platform/apps/web/src/i18n/arCopy.test.ts` (live, main) was read before any wording decision, per the task. This file contains no Arabic strings, so no Arabic wording decision arose and nothing here touches `translations.ts`.

### Checked and deliberately left unchanged

- "Predeclared rubric" (PE-04) — "predeclared" is a legitimate term; left as is.
- PP-04's long expected-behavior cell and the Efficiency/Completeness note — awkward but accurate and consistent with the log and the report; no clearer wording was justified.
- The execution-log link appears twice (evidence requirements and the closing section) — intentional cross-reference, not an error.

### Open items

- None for this file. Note (not a defect in this file): `Prompt_Test_Execution_Log.md` states no execution records have been entered yet, and the 2026-11-29 report confirms the reproducible rerun of the original 26 cases is "Not yet recorded" and the five new cases are "Specified; not run".


## Source: `02_Knowledge/Prompt_Library/README.md`

## Review notes (2026-12-05)

- Missing files: none. All 15 files in the Prompt collection table exist in
  `02_Knowledge/Prompt_Library/` on main, each verified live by HTTP 200 from
  `raw.githubusercontent.com` on 2026-12-05: `00_Shared_Preamble.md`,
  `Workspace_Assistant.md`, `Research_Analyst.md`, `Knowledge_Curator.md`,
  `Document_Reviewer.md`, `Prompt_Engineer.md`, `Project_Planner.md`,
  `Decision_Analyst.md`, `Learning_Tutor.md`, `Content_Strategist.md`,
  `Automation_Designer.md`, `Information_Extractor.md`, `Data_Analyst.md`,
  `Prompt_Test_Suite.md`, `Prompt_Test_Execution_Log.md`. The test report
  `Prompt_Test_Report_2026-11-29.md` also exists (HTTP 200).
- "31 repeatable test scenarios" claim verified: `Prompt_Test_Suite.md`
  (fetched live, HTTP 200) states 31 test cases — the original 26 plus five
  additions (PE-03, PE-04, RS-03, PP-05, INT-01) — and its table contains
  exactly 31 scenario rows plus the header row.
- Unlisted file present in the same folder: `00_Prompt_Standards.md`
  ("Prompt Design Standards", fetched live, HTTP 200) is not listed in the
  Prompt collection table above. It is a standards document rather than a
  role prompt, so the omission may be intentional, but a reader using this
  README as the folder index will miss it. Suggested follow-up for the lead:
  either add a row for it or state in the table intro that standards live in
  `00_Prompt_Standards.md`. No change made here pending that decision.
- "Four required files in `../../00_System/`" (How to use, step 1) is
  ambiguous: the `00_System/` folder on main holds five files, each verified
  live by HTTP 200 on 2026-12-05 — `Build_Lessons.md`, `Directory_Map.md`,
  `Identity.md`, `Preferences.md`, `Rules.md` (folder listing also confirmed
  on the live GitHub tree page, 2026-12-05 07:43 UTC). The README does not
  name which four are required, so no correction was made; the lead should
  name the four or update the count.
- `../../AGENTS.md` referenced in How to use, step 1 exists at the repository
  root (HTTP 200, 2026-12-05).
- `arCopy.test.ts` was read before this review (per task rules); no Arabic
  wording is involved — this file is English documentation only — so no
  Arabic-copy check applies.
- The `_Last verified: 2026-12-02_` line above was left unchanged; this
  review's date is recorded in this section's heading instead.


## Source: `02_Knowledge/Prompt_Library/Research_Analyst.md`

## Review notes (2026-12-05)

- Scope: typos and clarity only. No body text was changed; this section is the only addition. Base: `main` @ 68c3855.
- No typos found on a full read of the file; no double spaces and no common misspellings (checked 2026-12-05).
- Cross-reference verified live: `00_Shared_Preamble.md` exists in the same folder (raw.githubusercontent.com, HTTP 200, 2026-12-05).
- Workspace routing verified live against `00_System/Directory_Map.md` (HTTP 200) and `02_Knowledge/README.md` (HTTP 200): reusable cross-project findings go in `02_Knowledge/`, project-specific findings under the relevant project in `01_Projects/` — matches this prompt.
- "Follow the directory map" resolves to `00_System/Directory_Map.md`, per live `AGENTS.md` (HTTP 200, lines 20 and 62: "Use `00_System/Directory_Map.md` to choose the right location"). No change needed; recorded here so the reference is traceable.
- Optional polish (not a defect, not applied): output item 6 reads "direct links and checked date" — singular "date" covering multiple links; "date(s) checked" would read more precisely. Left unchanged for the owner/lead to decide.
- Checked against live `00_Prompt_Standards.md` (HTTP 200): quality aims, output format, constraints, stopping condition, bracketed placeholders, and grounding rules are all present; no standard requires a wording change in this file. No test execution applies (Standards section 6 / `Prompt_Test_Suite.md`, HTTP 200): no body change was made and no scores are claimed - this is a desk review only.
- Arabic: this file contains no Arabic strings, so `apps/web/src/i18n/arCopy.test.ts` (read before the review, per task rules) imposes no constraint here; no Arabic wording decision was needed.


## Source: `02_Knowledge/Prompt_Library/Workspace_Assistant.md`

## Review notes (2026-12-05)

- Scope: typos and clarity only. No content rewritten.
- No typos found: full read plus checks for doubled words, common misspellings, trailing whitespace, and non-ASCII characters — all clean.
- Cross-references verified live on `main` (HTTP 200, 2026-12-05): `00_Shared_Preamble.md`, `AGENTS.md`, `00_System/Rules.md`, `00_System/Directory_Map.md`, `00_System/Identity.md`, `00_System/Preferences.md`.
- "Before acting" step 2 lists the same four `00_System` files, in the same order, as `AGENTS.md` lines 19-22 — consistent.
- The preamble summary "(tools, no fabrication, scope, secrets, honest reporting)" matches `00_Shared_Preamble.md` rules 2, 3, 6, 7, 8 — accurate.
- No Arabic wording in this file; `arCopy.test.ts` (read before the review) constrains `translations.ts` keys only, so it imposes no change here.
- Also read per `AGENTS.md` section 2 (prompt-review tasks): `02_Knowledge/Prompt_Library/README.md`, `00_Prompt_Standards.md`, and `Prompt_Test_Suite.md` (all HTTP 200). No test cases were executed — out of scope for a typos/clarity review, and none are claimed as passed.
- Clarity observations (not applied; owner/lead decision):
  1. Step 2 does not mention `00_System/Build_Lessons.md`, which `AGENTS.md` line 24 says to skim before build, CI, or deployment work (verified live, HTTP 200). A conditional pointer would help readers doing that kind of work.
  2. Step 4 and the "Permissions and safety" section re-copy shared rules that live in `00_Shared_Preamble.md` (rules 1, 5, 6, 7); the library README's maintenance rule says shared rules live only in the preamble and should not be re-copied into role prompts.
  3. The file paths in "Before acting" are repo-root-relative, but nothing in this file says so; the library README says prompts are designed to work as standalone instructions, so a reader opening this prompt alone could read them as relative to `02_Knowledge/Prompt_Library/`. (`AGENTS.md` and the preamble use the same bare-path convention, so this is workspace-wide, not an error in this file alone.)
  4. `00_Prompt_Standards.md` section 1 asks a prompt to state observable success criteria; this prompt states an outcome but no explicit success criteria. Whether to add them is a design decision, not a typo fix.


## Source: `02_Knowledge/README.md`

## Review notes (2026-12-05)

- Fixed: the three sibling-folder paths in "What does not belong here" now carry the `../` prefix (`../01_Projects/`, `../03_Learning/`, `../06_Decisions/`). As written they resolved inside `02_Knowledge/`, where those folders do not exist. Targets verified live at the repo root on 2026-12-05: each folder's `README.md` fetched via raw.githubusercontent.com returned HTTP 200.
- Verified: the Prompt Library link `Prompt_Library/README.md` returns HTTP 200 live; the `02_Knowledge/` directory listing confirms `Prompt_Library/` exists.
- Checked, no change: the suggested subfolders `Research/`, `Technical/`, `Ideas/`, `Resources/` do not exist yet. That matches the file's own rule ("Create a subfolder or file only when real content requires it"), so nothing was added.
- Typo pass: no typos found. No Arabic strings in this file, so the `arCopy.test.ts` Arabic-copy rules (read before this pass) do not apply here.


## Source: `AGENTS.md`

## Review notes (2026-12-05)

### Workspace reorganization pass (branch `reorg/2026-12-05-workspace-navigation`)

- Section 5: added the `chat-samples/` line (folder previously unlisted) and noted the archived root GitLab CI config in the `07_Archive/` description. Both match the new `chat-samples/README.md` and the updated `00_System/Directory_Map.md`.

### Earlier notes from 2026-12-05

Batch 5, task 106 (root agents review, branch `muse/root-agents-review`): wording-only review of this file against live `main` (base commit 68c3855). No rules changed. No Arabic wording decisions were needed: `arCopy.test.ts` was read first and it guards Arabic copy in `translations.ts` only; this file is English-only.

Checked live (all HTTP 200 from `raw.githubusercontent.com`, `main`, 2026-12-05): every file this guide names in section 2 and section 5 — `00_System/Rules.md`, `00_System/Directory_Map.md`, `00_System/Identity.md`, `00_System/Preferences.md`, `00_System/Build_Lessons.md`, `01_Projects/A30_AI_Executive/AI_READ_FIRST.md`, `AI_STATE.md`, `AI_DECISIONS.md`, `AI_PERSONA.md`, `AI_HANDOFF.md`, `IMPLEMENTATION_MIGRATION.md`, `02_Knowledge/Prompt_Library/README.md`, `00_Prompt_Standards.md`, `Prompt_Test_Suite.md`, `01_Projects/A30_AI_Executive/Implementation/AI-Platform/README.md` — plus the archived handoff `07_Archive/A30_AI_Executive/AI_HANDOFF_history_to_2026-12-01.md`.

Changes made (2 clarity fixes, wording only):

- Section 2: the parenthetical "(the entry point and the single source of current state, with verification dates)" did not say which description belongs to which file. Fixed to name each file: `AI_READ_FIRST.md` is the entry point; `AI_STATE.md` is the single source of current state. Sources: `AI_READ_FIRST.md` ("READ THIS FIRST", "Before any other file"), `AI_STATE.md` ("A30 current state, verified facts only"), and `AI_HANDOFF.md` ("`AI_STATE.md` (the single source of current state)").
- Section 10: bare filenames `Identity.md`, `Preferences.md`, `Rules.md` now use the full `00_System/` paths, matching section 2. Source: this file, section 2.

No spelling typos were found in a line-by-line read of all 122 lines (no spellchecker is installed in this environment, so this is a manual check, not a tool-verified one).

Left unchanged, flagged for the owner/lead:

- Section 3: "identify the appropriate canonical document" stops at identifying; it does not say whether the fact should then be recorded there. Not rewritten, because adding "and record it there" would change what the rule requires.
- `_Last verified: 2026-12-02_` was not bumped: this was a wording-only review, not a re-verification of the whole guide.
- Directory-level claims (section 5: `03_Learning/`, `04_Content/`, `05_Automations/`, `06_Decisions/` "reserved, no content yet"; section 7 archive contents) were not re-verified: unauthenticated GitHub API directory checks returned 403 (rate limit), so no claim was made either way and nothing was changed.


## Source: `CONTRIBUTING.md`

## Review notes
State: branch, commit, what changed, gate result, and live proof if any. Report problems you find even when they are not yours to fix.

## Review notes (2026-12-05)

Clarity pass (task 104, branch `muse/contributing-review`). No content
rewrites were needed; every named command and reference was verified live
against main. Sources checked 2026-12-05:

- `bash scripts/pre_push_gate.sh` — exists at
  `01_Projects/A30_AI_Executive/Implementation/AI-Platform/scripts/pre_push_gate.sh`
  (HTTP 200). Its content matches the file's description: `npx tsc --noEmit`
  plus `npx vitest run`, then pytest split into two halves
  (`ls tests/unit/test_*.py | awk 'NR%2==...'`). The "tsc + vitest + pytest
  (two halves)" note is accurate.
- `tests/unit/test_docs_b7.py` — exists (HTTP 200) and lists
  `CONTRIBUTING.md` itself in `B7_DOCS`, so docs changes to this file are
  covered by it as claimed. It runs inside the gate because the gate globs
  `tests/unit/test_*.py`. It also checks that relative Markdown links
  resolve and that no email addresses or secret-looking tokens appear.
- `AGENTS.md` and `SECURITY.md` at the repo root — both exist (HTTP 200),
  so the file's references resolve.
- `apps/web/src/i18n/translations.ts` — exists (HTTP 200), so the rule that
  Arabic UI text needs both an Arabic and an English entry points at a real
  file. `arCopy.test.ts` was read first; it enforces both-language entries
  (e.g. `inviteActiveLabel` exists in both languages) and the tanwin-then-alef
  (ًا) standard. This file contains no Arabic text, so no Arabic wording
  decision was needed.
- Open item (not changed, no checked source): the branch example `b7/...`
  predates the current `muse/<topic>` branches used for agent work. Whether
  `b7/...` is still the right example for general contributors is a lead
  decision; left unchanged.


## Source: `README.md`

## Review notes (2026-12-05)

### Workspace reorganization pass (branch `reorg/2026-12-05-workspace-navigation`)

- Fixed: the 00_System row's Guide link now points to the new [00_System/README.md](00_System/README.md), closing the gap noted in the earlier review below.
- Added: a `chat-samples` row (new [chat-samples/README.md](chat-samples/README.md) states that folder's purpose), so every top-level folder is now listed here.
- Both new links verified locally against the working tree on 2026-12-05.

### Earlier notes from 2026-12-05

- Link check (task 103, base commit 68c3855): all 15 file links in this README returned HTTP 200 from `raw.githubusercontent.com/.../main` on 2026-12-05 — AGENTS.md, 00_System/Directory_Map.md, 00_System/Rules.md, 00_System/Identity.md, 00_System/Preferences.md, 02_Knowledge/Prompt_Library/README.md, 01_Projects/README.md, 02_Knowledge/README.md, 03_Learning/README.md, 04_Content/README.md, 05_Automations/README.md, 06_Decisions/README.md, 07_Archive/README.md, SECURITY.md. No broken links found.
- All 8 section directories exist on main: confirmed live because each section's README.md (or, for 00_System, its four named files) returned HTTP 200.
- Privacy claim verified: the live root `.gitignore` (HTTP 200) excludes local metadata (`.DS_Store`, `Thumbs.db`, `Desktop.ini`) and secret-file patterns (`.env`, `*.pem`, `*.key`, `credentials.json`, `secrets.json`, `secrets/`, `.ssh/`, `id_rsa`, `id_ed25519`), matching the wording in the "Privacy and security" section. The public-visibility statement is consistent with unauthenticated raw fetches succeeding; the date 2026-12-04 is the owner's own statement and was not independently re-verified.
- Clarity observation, no change made: in the sections table the 00_System row's "Guide" link points to the same directory as its "Section" link, unlike the other rows whose Guide links point to a section README.md. `00_System/README.md` was checked live and returns 404, so no better target exists without creating a new file; left unchanged (out of scope for a docs-only review).
- Arabic wording: `apps/web/src/i18n/arCopy.test.ts` was read before this review as required; this README contains no Arabic text, so no Arabic wording decision applied.
- No content changes were needed; no new claims added.


## Source: `SECURITY.md`

## Review notes (2026-12-05)

Clarity pass on the live file (base commit 68c3855); no content above was
rewritten — no checked source contradicted any claim.

- No private contact data: the full live file (34 lines) contains no email
  address, phone number, personal name, handle, or mailto/tel link (checked
  by targeted pattern scan of the live-fetched bytes, 2026-12-05). The
  reporting section deliberately names no contact channel ("contact the
  repository owner through a private channel already known to the
  reporter"), so nothing private needs adding or removing.
- Root `.gitignore` exists live (HTTP 200) and lists `.env`, `.env.*`,
  `*.pem`, `*.key`, `credentials.json`, `secrets.json` and similar patterns,
  which supports the line that it is "a convenience safeguard, not a
  security boundary".
- `arCopy.test.ts` was read first (HTTP 200, 105 lines) before any wording
  decision: this file has no Arabic copy, so no Arabic wording decision
  applies; the test's tanwin and one-term-per-concept rules concern
  `translations.ts` only.
- Not verified, left unchanged: whether GitHub private vulnerability
  reporting is enabled for this repository — the GitHub REST API returned
  403 (rate limit exceeded) on 2026-12-05, so the file's conditional wording
  ("if it is enabled for this repository") stays as-is. The 2026-12-04
  public date was likewise not re-verified live for the same reason and
  stays as-is; no claim was changed without a checked source.
