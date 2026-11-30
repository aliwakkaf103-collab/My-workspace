# A30 AI Executive

## Current status

**Current deployment checkpoint (2026-11-30 UTC):** The A30 source is deployed from this My-workspace repository. Cloudflare Pages project `a30-ai-executive` is connected to `main`; the latest verified production deployment is `5ff362f7` (commit `fd52ea0c66cdb8d5893838ea93ce8bd78e9f47f3`) at https://a30-ai-executive.pages.dev. The Arabic login screen is served, and the same-origin Pages Function proxy successfully forwards `/api/v1/readyz`, `/api/v1/health/live`, `/api/v1/health/ready`, and `/api/v1/openapi.json` to the Render API. Render API deployment `dep-dc6vtr4bqupc73dhb0jg` succeeded; direct readiness and Pages-proxied readiness both returned `status=ready`. Database cutover to Neon is complete and verified: 33 public tables, Alembic revision `0009_tenant_membership_rls`, source marker `a30_ai_platform_db`, and exact aggregate row count 1 (the Alembic version record; application tables currently contain no records). A same-project Neon recovery branch clone was created and queried, and a separate manual Neon snapshot (`snap-shy-thunder-bbncmcdn`, `a30-prod-pre-hardening-2026-12-01`) was successfully created. Automatic snapshot scheduling is not enabled for this Neon project; neither recovery point is an independent off-site backup. These checks establish deployment, database cutover, and basic proxy/health behavior—not authenticated user journeys or full production acceptance.

The active application database is PostgreSQL 16 on Neon (project `proud-frog-96448138`, branch `br-proud-flower-bb58us5p`, database `a30_ai_platform_migrated`). The original Render PostgreSQL source remains available and untouched as a rollback source until its Free-plan expiry on 2026-12-24; its database IP allowlist is empty. A same-project Neon recovery branch clone `a30-production-backup-2026-11-30` (`br-restless-salad-bbltr12s`) is ready and query-verified. A separate manual Neon snapshot `a30-prod-pre-hardening-2026-12-01` (`snap-shy-thunder-bbncmcdn`, 43,778,048 bytes) was also created successfully. The Neon project reports no automatic snapshot schedule and rejects schedule creation as unavailable on this project. These are same-provider recovery points, not an independent off-site encrypted backup or a completed clean restore drill. Render Key Value persistence remains disabled; the worker remains co-hosted with the Free API, so durable queue/event delivery is not yet proven. The Android release remains unsigned and has not been validated on a physical Galaxy A30. The system is a deployed prototype, not production-ready.

A30 AI Executive is a persistent, model-independent personal executive system. It coordinates a central intelligence core, specialist agents, long-running workflows, memory and knowledge, authorized integrations, communication, business/resource intelligence, defensive security, and enrolled execution devices.

The first device profile is Samsung Galaxy A30 / Android 11 / 4 GB RAM / no Root. The architecture is not tied to that phone and supports future Android, iOS where permitted, Windows, Linux, macOS, cloud workers, and authorized physical-world adapters.

This My-workspace folder is the sole canonical design, project-record, and executable-source location. Continue from the P9.3 + PR #10 source tree under `Implementation/AI-Platform/`; do not recreate it from scratch. Render's API and web services now deploy from My-workspace `main`; the queue worker remains co-hosted inside the API rather than running as an independent continuously available service. Cloudflare Pages is deployed as the frontend/edge layer; Render continues to host the API, PostgreSQL, and Key Value service. No enrolled Android device or production acceptance is evidenced.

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

**Existing implementation evidence:** The canonical source tree remains under `Implementation/AI-Platform/`. PR #16 corrected production Outbox publishing so a production worker requires a reachable broker before marking events as published, added a regression test, and corrected the project and disaster-recovery documentation. Merge commit: `201778a181de442b3909f760c1ab5dfff1c24fcb`. GitHub Actions run [46411322644](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46411322644) passed all six jobs; the Python unit/contract/security suite reported 78 passing tests. Cloudflare Pages remains connected to My-workspace `main`, and the latest production deployment after this merge completed successfully. Render API deployment `dep-dc6m1emtlv9c73ak2ar0` went live; readiness returned HTTP 200 and worker startup was logged. See [AI_HANDOFF.md](AI_HANDOFF.md) and [VALIDATION.md](VALIDATION.md) for the current evidence and limitations.

**Not completed or not verified:** a durable replacement for the expiring Render PostgreSQL Free database; a live production database dump and successful restore drill; persistent event transport or a verified durable replacement; an independent always-on worker; scheduled production backups; operational monitoring/alerting and measured RPO/RTO; Android release signing and Galaxy A30 device validation; complete task/approval lifecycle acceptance; independent penetration/load testing; and production release approval. Cloudflare Pages is deployed, but deployment success is not full application acceptance. The Render PostgreSQL Free instance expires on 2026-12-24 and its IP allowlist is empty; Render Key Value persistence is disabled. No production database or Redis backup is included in the source archive.

## Deployment inputs still required

Cloud vendor/region, model provider accounts, actual budget amounts and quotas, identity hosting, data residency, backup destination/retention, RPO/RTO, initial integration inventory, device inventory, and the Cyber Defense asset allowlist remain deployment configuration. Unknown values must fail closed where they affect cost, privacy, authorization, or external side effects.

## Implementation entry gate

Treat the copied P9.3 + PR #10 source snapshot as the current advanced baseline and V5 as a historical handoff artifact; preserve existing code and do not rebuild from scratch. Close the remaining release blockers documented in [VALIDATION.md](VALIDATION.md), establish durable production infrastructure and backups, complete Android signing/device validation, and prove the full task lifecycle before expanding the system. Preserve the modular-monolith approach; do not build all 25 engines as separate microservices at once. Every phase must satisfy its mapped acceptance tests before expansion.
