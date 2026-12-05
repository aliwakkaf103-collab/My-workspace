# A30 AI Executive

## Current status

The live state of A30 (what works, what is broken, deployment locations, test results, with verification dates) is kept in **one** place: [AI_STATE.md](AI_STATE.md). This README deliberately holds no rolling status, because it goes stale within hours. The commit hashes, deploy IDs and CI run quoted in the evidence paragraph below are a frozen 2026-12-02 snapshot, not current state. Do not copy status into this file; update `AI_STATE.md` instead.

## Continuity entry point

Any AI or human starting work on A30 reads, in order: [AI_READ_FIRST.md](AI_READ_FIRST.md), [AI_STATE.md](AI_STATE.md), [AI_DECISIONS.md](AI_DECISIONS.md), [AI_PERSONA.md](AI_PERSONA.md). [AI_HANDOFF.md](AI_HANDOFF.md) is a short start page. Dated handoff and deployment history up to 2026-12-01 lives in `../../07_Archive/A30_AI_Executive/` (the dated logs there end 2026-12-01 per their filenames). Continue from the existing `Implementation/AI-Platform/` source tree ([Implementation guide](Implementation/README.md), [docs index](Implementation/AI-Platform/docs/INDEX.md)); do not recreate the project. Run the tests with `bash scripts/pre_push_gate.sh` from that folder. Release notes are indexed in [Implementation/AI-Platform/docs/release/README.md](Implementation/AI-Platform/docs/release/README.md).

## Canonical project documents

| Document | Purpose |
|---|---|
| [Project history](PROJECT_HISTORY.md) | Recovered conversation provenance, confirmed user decisions, and exact historical stopping point |
| [System architecture](ARCHITECTURE.md) | **Canonical** architecture: system boundaries, data flow, deployment baseline, and resilience |
| [Master architecture tree](MASTER_ARCHITECTURE.md) | Detail appendix to ARCHITECTURE.md: all 25 engines, shared control layers, and execution targets |
| [Requirements](REQUIREMENTS.md) | Product scope, mandatory behavior, and non-functional requirements |
| [Requirements coverage](REQUIREMENTS_COVERAGE.md) | The owner's stated requirements mapped to where this repo covers them, with gaps |
| [Requirements traceability](TRACEABILITY.md) | Ten-domain requirements mapped to owners, tests, and phases |
| [Agents and skills](AGENTS_AND_SKILLS.md) | Agent registry, security team, Skill Foundry, and Self-Development Lab |
| [Data and API contracts](DATA_AND_API_CONTRACTS.md) | Data domains, memory model, API groups, events, and idempotency |
| [UX and communication](UX_AND_COMMUNICATION.md) | Command Center, invocation, messaging policy, and interaction behavior |
| [Business and resource governance](BUSINESS_AND_RESOURCE_GOVERNANCE.md) | Self-sufficiency, business intelligence, costs, and financial controls |
| [Security](SECURITY.md) | A30 threat model, identity, permissions, defensive SOC scope, and controls (repo-wide policy: [root SECURITY.md](../../SECURITY.md)) |
| [Decisions](AI_DECISIONS.md) | Single decision register: user-confirmed decisions U-001..U-030, delegated ADRs, and the dated decision log (`DECISIONS.md` is now a pointer) |
| [Delivery roadmap](ROADMAP.md) | Phases, dependencies, deliverables, and implementation gates |
| [Validation plan](VALIDATION.md) | Test strategy, evidence levels, device matrix, and release criteria |

## Confirmed product decisions

- High autonomy within a protected governance boundary.
- Cloud-first hybrid operation; local/offline execution where supported.
- Persistent identity, memory, projects, and tasks independent of a model or device.
- Background-first execution that preserves the foreground screen whenever possible.
- All agreed invocation methods, subject to actual platform capability.
- Combined communication policy: direct send for clear ordinary commands, preview on request or for ambiguous/sensitive content, and per-contact trust settings.
- Automatic reviewable/editable/deletable memory and a source-backed knowledge core.
- Specialist agents, agent creation under governance, Skill Foundry, and an isolated Self-Development Lab.
- Multi-model routing and capability-based multi-device execution.
- Proactive intelligence, resource management, business/revenue capabilities, and a future physical-world interface.
- Continuous cloud-based defensive Cyber Defense with an independent Security Auditor and Incident Response Agent.
- Approval for sensitive, destructive, external high-impact, production-changing, and all financial commitments.

## Current completion boundary

**Completed in the repository:** recovered project decision history, 25-engine master architecture, logical architecture, requirements and ten-domain traceability, agent/skill specification, data/API contracts, UX/communication specification, business/resource governance, security model, delegated ADR baseline, roadmap, and validation plan.

**Existing implementation evidence:** The canonical source tree remains under `Implementation/AI-Platform/`. PR #31 fixed the isolated CI migration fixture; PR #32 added atomic primary-project creation during registration; PR #33 normalized the registration slug; PR #35 configured the Android debug APK for the live API; PRs #37–#38 refreshed the APK and deployment documentation. Render deployments of 2026-12-02 (since superseded; `AI_STATE.md` tracks the currently deployed commit): API `dep-dc70p6vavr4c73fc4t8g` on `0e4a9f18bbe8e66b9a088c52aa14bfb02262a93f`, Web `dep-dc70m6favr4c73fc14i0` on `79ce75a00a3b59b85b3b1c73e101cd6e532bf47b`. Cloudflare Pages deployment `eb5528a7-c6d0-408b-b077-680801ce05bd` is live from main commit `e838dc7d8d0d840357523c153bdd1daf97b94b0b`. Main CI run [46540436902](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46540436902) passed all six jobs and produced Android APK, R8 mapping, web dist, and Gitleaks SARIF artifacts. The debug APK is for device testing; the release APK is unsigned. Direct API and Pages proxy health checks succeeded. See [AI_HANDOFF.md](AI_HANDOFF.md) and [VALIDATION.md](VALIDATION.md) for evidence and limits.

**Remaining acceptance gaps:** SMTP provider credentials and end-to-end email-delivery acceptance (the secure reset API and UI are implemented, but no SMTP account is configured); first-project provisioning in the existing production tenant and end-to-end project workflow acceptance; real tenant knowledge/document retrieval and external research tools; durable event delivery with consumer acknowledgements/replay; an independent continuously available worker; production monitoring/alerting and measured RPO/RTO; Android release signing and physical Galaxy A30 / Android 11 acceptance; independent penetration/load testing; and production release approval. The existing approval/task lifecycle is now covered by the merged regression changes, but the entire product is not accepted end to end. Independent off-site encrypted backup and clean restore automation remain explicitly deferred by the owner until requested; do not start them. The original Render PostgreSQL Free source expires 2026-12-24; Render Key Value persistence is disabled. The pre-PR #32 account still has no primary project; no production backfill has been performed. My-workspace has been public since 2026-12-04 (the owner's choice). The `main` branch-protection status is unverified from here; the reason previously stated (Rulesets enforcement needing GitHub Team on a private repo) rested on the repo being private and no longer applies. Branch protection remains deferred until the final governance pass. Neon public connections remain enabled with an empty IP allowlist and need a planned network-access review.

## Deployment inputs still required

Cloud vendor/region, model provider accounts, actual budget amounts and quotas, identity hosting, data residency, backup destination/retention, RPO/RTO, initial integration inventory, device inventory, and the Cyber Defense asset allowlist remain deployment configuration. Unknown values must fail closed where they affect cost, privacy, authorization, or external side effects.

## Implementation entry gate

Treat the copied P9.3 + PR #10 source snapshot as the current advanced baseline and V5 as a historical handoff artifact; preserve existing code and do not rebuild from scratch. Close the remaining release blockers documented in [VALIDATION.md](VALIDATION.md), establish durable production infrastructure and backups, complete Android signing/device validation, and prove the full task lifecycle before expanding the system. Preserve the modular-monolith approach; do not build all 25 engines as separate microservices at once. Every phase must satisfy its mapped acceptance tests before expansion.


_Last verified: 2026-12-05_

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
