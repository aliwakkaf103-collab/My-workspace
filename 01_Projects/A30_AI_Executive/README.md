# A30 AI Executive

## Current status

**Latest workspace checkpoint (2026-12-01 15:17 UTC):** Canonical private repository `aliwakkaf103-collab/My-workspace`, branch `main`, head `90271c14cbd1bb642d9377fe056a95719552ba74`; main validation [46667549382](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46667549382) passed. PRs [#47](https://github.com/aliwakkaf103-collab/My-workspace/pull/47) and [#48](https://github.com/aliwakkaf103-collab/My-workspace/pull/48) remain open, unmerged, and not deployed. PR #47 head `bbb12f9c7cc779cae33c186703b4c81292662083` has all six checks passing. PR #48 head `9b18769573cfab8a56a46b44eef863ee95805ad8` adds JetStream outbox/inbox receipt, terminal-failure dead letters, durable stream validation, and fail-closed TLS/authentication; latest run [46676794215](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46676794215) has Python (100 unit/contract tests plus 3 NATS integration tests), PostgreSQL migration/RLS, Web/Playwright, and dependency/secret/container checks passing, while Android Gradle/APK build was still running. PR #47 and #48 both change worker code and must be reconciled before merge. Cloudflare Pages production deployment `f3b7d65e-0746-4fa8-a22d-21f54367602b` remains successful from main; PR previews are disabled. Neon remains at Alembic `0011_user_token_version` with 30 tenant tables under RLS/FORCE RLS; production does not yet contain `inbox_events` or `event_dead_letters`. Render service/deployment metadata is not verified because no workspace is selected. No production migration, data change, or deployment was made. The app remains a deployed prototype, not production-ready. Remaining gates include production NATS provisioning/credentials and event-path acceptance, domain-specific event handlers and privileged dead-letter review access, SMTP activation, authenticated first-project creation, Android signing/device tests, monitoring/security/load acceptance, branch protection, and the recorded Render Free PostgreSQL expiry before 2026-12-24. Independent off-site encrypted backup/restore remains owner-deferred. See [AI_HANDOFF.md](AI_HANDOFF.md) for evidence and exact blockers.

## Continuity entry point

For a new conversation or another AI model, use [AI_HANDOFF.md](AI_HANDOFF.md) as the latest execution checkpoint, then read [AGENTS.md](../../AGENTS.md), the required `00_System` operating files, and [IMPLEMENTATION_MIGRATION.md](IMPLEMENTATION_MIGRATION.md). Continue from the existing `Implementation/AI-Platform/` source tree; do not recreate the project.


The active application database is PostgreSQL 16 on Neon (project `proud-frog-96448138`, branch `br-proud-flower-bb58us5p`, database `a30_ai_platform_migrated`). Read-only inspection confirms Alembic `0011_user_token_version`; with tenant/user RLS context, counts are 1 user, 1 tenant, 1 membership, and 0 projects, tasks, and outbox events. Thirty tenant-scoped tables have RLS enabled and forced. PR #48's migration is not applied to production. The Neon recovery branch and manual snapshot remain same-provider recovery points, not an independent off-site backup; the owner-deferred off-site encrypted backup/restore work must remain deferred. The recorded Render PostgreSQL Free-plan expiry is 2026-12-24 and must be rechecked through the authorized Render workspace before action. No production data was changed in the latest continuation pass.

A30 AI Executive is a persistent, model-independent personal executive system. It coordinates a central intelligence core, specialist agents, long-running workflows, memory and knowledge, authorized integrations, communication, business/resource intelligence, defensive security, and enrolled execution devices.

The first device profile is Samsung Galaxy A30 / Android 11 / 4 GB RAM / no Root. The architecture is not tied to that phone and supports future Android, iOS where permitted, Windows, Linux, macOS, cloud workers, and authorized physical-world adapters.

This My-workspace folder is the sole canonical design, project-record, and executable-source location. Continue from the P9.3 + PR #10 source tree under `Implementation/AI-Platform/`; do not recreate it from scratch. Render's API and web services were previously recorded as deploying from My-workspace `main`; current Render service/deployment metadata was not rechecked in this pass because no Render workspace is selected. The queue worker remains recorded as co-hosted inside the API rather than running as an independent continuously available service. Cloudflare Pages is deployed as the frontend/edge layer; Render continues to host the API, PostgreSQL, and Key Value service. No enrolled Android device or production acceptance is evidenced.

## Canonical project documents

| Document | Purpose |
|---|---|
| [Project history](PROJECT_HISTORY.md) | Recovered conversation provenance, confirmed user decisions, and exact historical stopping point |
| [System architecture](ARCHITECTURE.md) | System boundaries, data flow, deployment baseline, and resilience |
| [Master architecture tree](MASTER_ARCHITECTURE.md) | All 25 engines, shared control layers, and execution targets |
| [Requirements](REQUIREMENTS.md) | Product scope, mandatory behavior, and non-functional requirements |
| [Requirements traceability](TRACEABILITY.md) | Ten-domain requirements mapped to owners, tests, and phases |
| [Agents and skills](AGENTS_AND_SKILLS.md) | Agent registry, security team, Skill Foundry, and Self-Development Lab |
| [Data and API contracts](DATA_AND_API_CONTRACTS.md) | Data domains, memory model, API groups, events, and idempotency |
| [UX and communication](UX_AND_COMMUNICATION.md) | Command Center, invocation, messaging policy, and interaction behavior |
| [Business and resource governance](BUSINESS_AND_RESOURCE_GOVERNANCE.md) | Self-sufficiency, business intelligence, costs, and financial controls |
| [Security](SECURITY.md) | Threat model, identity, permissions, defensive SOC scope, and controls |
| [Architecture decisions](DECISIONS.md) | User-confirmed decisions and delegated engineering ADRs |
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

**Existing implementation evidence:** The canonical source remains under `Implementation/AI-Platform/`. PR #47 adds tenant/project-scoped knowledge and document tools and passed all six CI jobs. PR #48 adds the durable outbox acknowledgement/replay foundation and passed all six jobs, including PostgreSQL integration and SQLite compatibility tests. Both PRs remain open and unmerged; neither is deployed. Cloudflare Pages production is still serving the main commit, not either PR. Render deployment metadata was not re-read because the Render connector has no selected workspace. The debug APK is for device testing; the release APK is unsigned. See [AI_HANDOFF.md](AI_HANDOFF.md) for current evidence and limits.

**Remaining acceptance gaps:** actual idempotent event consumer/consumer-group integration and durable broker acceptance (PR #48 is only the database outbox acknowledgement/replay foundation); SMTP provider credentials and end-to-end email delivery; first-project creation in the existing production tenant and end-to-end project workflow acceptance; real tenant knowledge/document retrieval acceptance and external research tools; an independent continuously available worker; production monitoring/alerting and measured RPO/RTO; Android release signing and physical Galaxy A30 / Android 11 acceptance; independent penetration/load testing; and production release approval. The existing approval/task lifecycle is covered by merged regression changes, but the entire product is not accepted end to end. Independent off-site encrypted backup and clean restore automation remain explicitly deferred by the owner. The original Render PostgreSQL Free source has a recorded expiry of 2026-12-24; Render Key Value persistence was previously recorded as disabled. The pre-PR #32 account still has no primary project; no production backfill has been performed. My-workspace is private, but `main` remains unprotected because GitHub Rulesets enforcement for this private repository requires GitHub Team.

## Deployment inputs still required

Cloud vendor/region, model provider accounts, actual budget amounts and quotas, identity hosting, data residency, backup destination/retention, RPO/RTO, initial integration inventory, device inventory, and the Cyber Defense asset allowlist remain deployment configuration. Unknown values must fail closed where they affect cost, privacy, authorization, or external side effects.

## Implementation entry gate

Treat the copied P9.3 + PR #10 source snapshot as the current advanced baseline and V5 as a historical handoff artifact; preserve existing code and do not rebuild from scratch. Close the remaining release blockers documented in [VALIDATION.md](VALIDATION.md), establish durable production infrastructure and backups, complete Android signing/device validation, and prove the full task lifecycle before expanding the system. Preserve the modular-monolith approach; do not build all 25 engines as separate microservices at once. Every phase must satisfy its mapped acceptance tests before expansion.


## Password recovery deployment — 2026-12-01 UTC

PR [#42](https://github.com/aliwakkaf103-collab/My-workspace/pull/42) is merged as `c159b085d4e7aa7f316dc10953259f61f7a20ad4`. Main CI [46628937638](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46628937638) passed all six jobs. Cloudflare Pages production deployment `4aef9f5b` and Render API deployment `dep-dc7a94ajnfac739lvi20` are live from that commit. Fresh direct API and Pages-proxy readiness checks both returned HTTP 200; deployed OpenAPI contains both password-reset endpoints. Neon confirms Alembic `0010_password_reset_tokens` and the token table exist. **Email delivery is not enabled:** SMTP host, verified sender, and credentials are not configured, so the reset-request endpoint fails closed with 503 until configured. PR [#43](https://github.com/aliwakkaf103-collab/My-workspace/pull/43) adds immediate access-token revocation through `token_version`; it is pending CI/merge/deploy.


## Multi-project UI deployment — 2026-12-01 UTC

PR [#44](https://github.com/aliwakkaf103-collab/My-workspace/pull/44) is merged as `e417de80e1266474f26e9f7c17d840509c2c2400`. Main CI [46632645855](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46632645855) passed all six jobs. Cloudflare Pages deployment `06f55d8b-e3b5-421f-bc50-7dbcdd9becb7` is live; the production homepage and same-origin API readiness proxy both returned HTTP 200. The new bilingual Projects screen supports create/rename and active-project selection. Tasks, conversations, agents, memory, documents, and project-linked approvals are scoped to the active project. Archived projects cannot be selected, and no destructive deletion control was added. No production project record was created; the existing account still needs its first project created through the new Projects screen.


## Latest authentication hardening deployment — 2026-12-01 UTC

PR [#43](https://github.com/aliwakkaf103-collab/My-workspace/pull/43) is merged as `6b48cdd8052fa66605c6d49adf478fd16eaa0d1d`. Main CI [46630231255](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46630231255), uptime, and PostHog verification passed. Render API deployment `dep-dc7acvks728c73bh3ka0` and Cloudflare Pages deployment `5c8bdc4a-ae1f-4834-9737-67de897094cb` are live. Neon confirms Alembic `0011_user_token_version` and `users.token_version`. Direct API and Pages proxy readiness returned HTTP 200. PostgreSQL integration now verifies authenticated `/api/v1/me` under FORCE RLS; access JWT version checks are deployed. SMTP credentials remain unconfigured, so real password-reset email delivery remains disabled.


## Latest workspace release — 2026-12-01 UTC

- PR #42 added secure password-reset request/confirmation APIs and UI; PR #43 added immediate access-token revocation and fixed authenticated membership discovery under FORCE RLS; PR #44 delivered the multi-project UI. All three are merged.
- Main CI for the current commit passed all six jobs, including Python (89 tests in the latest PR run), PostgreSQL RLS/migrations, Web/Playwright, Android APK assembly, dependency/secret/container scanning, and workspace source validation.
- Android debug APK bundle: [GitHub Actions run 46632645855](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46632645855), artifact `a30-workspace-android-apks` (expires 2027-03-01). Physical Galaxy A30 testing and release signing remain pending.
- SMTP credentials and verified sender remain unconfigured; password reset intentionally fails closed with 503 until delivery is configured. The existing production account has no project record; create its first project through the Projects screen. No production project or password was changed in this release.


**CI refresh (2026-12-01 UTC):** Latest main source-validation run [46645545597](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46645545597) passed all six jobs on `55a0b45f962babb92efdaf078fe33d7b9d81f38d`. Latest-head production deployment and smoke checks still require verification; see [AI_HANDOFF.md](AI_HANDOFF.md).
