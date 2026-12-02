# A30 AI Executive

## Current status

**Latest workspace checkpoint (2026-12-02 05:36 UTC):** canonical `main` is `ad163866487746a18c64d3a16af6cb26b9974907`; its six-job CI run [46815100833](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46815100833) passed. PR [#49](https://github.com/aliwakkaf103-collab/My-workspace/pull/49) remains open/unmerged. Its implementation code head `7691ed13c335f2e5d769288818046741728c9789` passed all six jobs in [46816260749](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46816260749); the subsequent documentation-only checkpoint `b46119abe75150149f4dc369f4b6cbf0a2b676af` also passed all six jobs in [46817586642](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46817586642). At this checkpoint the PR branch is 126 commits ahead and 2 behind main, with no independent review. Cloudflare Pages production deployment `91df450c-414a-438a-9a5b-4e65c8ce3c29` is live from main; uptime run [46815100836](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46815100836) verified the Pages homepage, Render API readiness, and Pages API proxy with HTTP 200. PR #49 was not deployed. No production migration, data/schema change, NATS provisioning, email-provider activation, paid resource, or release signing occurred.

## Continuity entry point

For a new conversation or another AI model, use [AI_HANDOFF.md](AI_HANDOFF.md) as the latest execution checkpoint, then read [AGENTS.md](../../AGENTS.md), the required `00_System` operating files, and [IMPLEMENTATION_MIGRATION.md](IMPLEMENTATION_MIGRATION.md). Continue from the existing `Implementation/AI-Platform/` source tree; do not recreate the project.


Read-only Neon verification on 2026-12-02 confirms project `proud-frog-96448138`, branch `br-proud-flower-bb58us5p`, database `a30_ai_platform_migrated`, a completed migration marker for source `a30_ai_platform_db`, and Alembic `0011_user_token_version`. Aggregate counts are 5 users, 5 tenants, 5 memberships, 4 projects, 4 tasks, 0 notifications, and 8 outbox events (all 8 have `published_at` set). These are global counts; they do not establish whether the current user's tenant has a project. The production schema still has no `inbox_events` or `event_dead_letters`, and no `consumer_acknowledged_at`, `stream_message_id`, or `dead_lettered_at` columns on `outbox_events`; PR #49 migrations `0012`–`0014` are not applied. No production data or schema was changed in this run. The Neon recovery branch/manual snapshot are same-provider recovery points, not an independent off-site backup. The off-site encrypted backup/restore remains owner-deferred. The recorded Render PostgreSQL Free source expiry is 2026-12-24; Render admin state was not rechecked because no workspace was selected.

A30 AI Executive is a persistent, model-independent personal executive system. It coordinates a central intelligence core, specialist agents, long-running workflows, memory and knowledge, authorized integrations, communication, business/resource intelligence, defensive security, and enrolled execution devices.

The first device profile is Samsung Galaxy A30 / Android 11 / 4 GB RAM / no Root. The architecture is not tied to that phone and supports future Android, iOS where permitted, Windows, Linux, macOS, cloud workers, and authorized physical-world adapters.

This My-workspace folder remains the sole canonical design, project-record, and executable-source location. Continue from the existing `Implementation/AI-Platform/` tree; do not rebuild it. Cloudflare Pages is connected to My-workspace `main`; its latest production deployment is from `ad163866...`. The public uptime monitor verified the Pages homepage, direct Render API readiness, and the Pages-to-API proxy; the first direct API request timed out during cold start and a retry returned HTTP 200. Render service settings/logs were not inspected in this run because the Render workspace has not been selected. Existing records identify the API and worker as co-hosted on a Free web service, not an independent always-on worker. The PR #49 Render manifest currently selects `EMAIL_PROVIDER=smtp`; Render Free blocks outbound SMTP ports 25/465/587. The HTTPS Resend adapter is implemented but not selected, configured, or approved; do not switch providers without explicit owner approval. Main's current `render_entrypoint.py` still requires the Render `MIGRATION_DATABASE_URL` even when Neon is configured; PR #49 contains a post-migration-marker fix to remove that source-URL dependency, but it is not merged or deployed. The recorded Render PostgreSQL Free source expiry is 2026-12-24. No physical Galaxy A30 / Android 11 acceptance or production release acceptance is evidenced.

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

**Existing implementation evidence:** The canonical source remains under `Implementation/AI-Platform/`. PR #49 carries forward PR #47 scoped retrieval and PR #48 JetStream delivery, then adds transactional notification effects and tests for duplicate task delivery, approval privacy, agent/memory ownership, and PostgreSQL notification RLS/idempotency. The current branch adds a deployment runbook, Synadia Personal staging-only evaluation, event-payload minimization, Arabic/English notification labels, and optional owner-controlled Android release signing. Earlier consolidated CI heads passed all six jobs; the latest head is under a fresh CI run. Cloudflare Pages production remains on `main`, not the review branch. Render was rechecked: the API is a Free one-instance web service on main with auto-deploy after checks pass; the separate Render static site is stale, while Cloudflare Pages is the canonical frontend. The worker is a child process co-hosted with the API on Render Free; it is not continuously available because Render Free web services spin down after 15 minutes without inbound traffic. Separate background workers and persistent disks are not available on Free. Merging PR #49 would trigger a Render production deployment, so it remains unmerged until NATS and release gates are satisfied. The debug APK is for device testing; release remains unsigned unless owner-controlled signing secrets are configured. See [AI_HANDOFF.md](AI_HANDOFF.md) for current evidence and limits.

**Remaining acceptance gaps:** production NATS provisioning and live broker-to-database-to-notification acceptance (Synadia Personal is only a staging candidate; free-plan data-protection limits prevent production approval); privileged dead-letter review/recovery workflow; Resend/HTTPS email provider account, verified sender domain, data-processing approval, and end-to-end delivery (Render Free blocks SMTP ports 25/465/587); first-project workflow acceptance for the active tenant (the global project count is 4 across 5 tenants, so tenant ownership must be checked before concluding the active tenant is provisioned); live tenant knowledge/document retrieval acceptance and external research-tool integrations; an independent continuously available worker; production monitoring/alerting and measured RPO/RTO; owner-controlled Android signing key plus physical Galaxy A30 / Android 11 acceptance; independent penetration/load testing; GitHub main-branch protection (private-repository plan limitation); and production release approval. The application is not accepted end to end. Independent off-site encrypted backup and clean restore automation remain explicitly deferred by the owner. The original Render PostgreSQL Free source has a recorded expiry of 2026-12-24; Render Key Value persistence was previously recorded as disabled. No production backfill has been performed; do not infer the active tenant's project state from global counts. My-workspace is private, but `main` remains unprotected because GitHub Rulesets enforcement for this private repository requires GitHub Team.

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
