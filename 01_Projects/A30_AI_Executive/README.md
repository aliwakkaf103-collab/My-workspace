# A30 AI Executive

## Current status

**Current deployment checkpoint (2026-12-01 UTC):** The canonical source is deployed from My-workspace `main`. Render API deployment `dep-dc70k5ajnfac7382qqa0` is live on commit `011fcee56248c2ceeb7db5c7df16244fc069ba4c`; the new instance completed startup, confirmed the completed migration marker, and passed `/api/v1/readyz`. Cloudflare Pages `https://a30-ai-executive.pages.dev` serves the Arabic A30 login UI; its same-origin proxy returns `status=ready` from `/api/v1/readyz`, `status=alive` from `/api/v1/health/live`, and the API's OpenAPI 3.1.0 document. Main CI run [46538871568](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46538871568) passed all six jobs. The API, web build, database migration/RLS checks, and basic proxy/health paths are verified. This does not yet establish a real user registration/login journey or full production acceptance.

The active application database is PostgreSQL 16 on Neon (project `proud-frog-96448138`, branch `br-proud-flower-bb58us5p`, database `a30_ai_platform_migrated`). The original Render PostgreSQL source remains available and untouched as a rollback source until its Free-plan expiry on 2026-12-24; its database IP allowlist is empty. The active application database is PostgreSQL 16 on Neon (project `proud-frog-96448138`, branch `br-proud-flower-bb58us5p`, database `a30_ai_platform_migrated`), with 33 public tables, Alembic revision `0009_tenant_membership_rls`, and no application records yet. The original Render PostgreSQL source remains available and untouched as a rollback source until its Free-plan expiry on 2026-12-24; its database IP allowlist is empty. A same-project Neon recovery branch clone `a30-production-backup-2026-11-30` (`br-restless-salad-bbltr12s`) is ready and query-verified. A separate manual Neon snapshot `a30-prod-pre-hardening-2026-12-01` (`snap-shy-thunder-bbncmcdn`, 43,778,048 bytes) was also created successfully. Automatic snapshot scheduling is unavailable on this project. Neither recovery point is an independent off-site encrypted backup or a completed clean restore drill. Render Key Value persistence remains disabled; the worker remains co-hosted with the Free API, so durable queue/event delivery is not yet proven. The Android release remains unsigned and has not been validated on a physical Galaxy A30. The system is a deployed prototype, not production-ready.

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

**Existing implementation evidence:** The canonical source tree remains under `Implementation/AI-Platform/`. PR #31 fixed the isolated CI migration fixture without weakening the production migration guard. PR #32 added atomic primary-project creation during registration. PR #33 normalized the workspace slug before registration. PR #35 made the Android debug build configurable for the live API and CI now produces a phone-testable APK. Gitleaks CI is upgraded to v3. Main API commit `011fcee56248c2ceeb7db5c7df16244fc069ba4c` is live on Render as deployment `dep-dc70k5ajnfac7382qqa0`; main commit `0e4a9f18bbe8e66b9a088c52aa14bfb02262a93f` includes the Android build improvement. Main CI run [46538871568](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46538871568) passed all six jobs, PR #35 validation [46539646160](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46539646160) passed all six jobs, and PostHog/uptime checks [46538871597](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46538871597) and [46538871649](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46538871649) passed. A debug APK built with the production API URL is available as a test artifact; the release APK remains unsigned. The Pages-to-Render proxy returns ready/alive and OpenAPI 3.1.0. See [AI_HANDOFF.md](AI_HANDOFF.md) and [VALIDATION.md](VALIDATION.md) for exact evidence and limitations.

**Not completed or not verified:** independent encrypted off-site database backup and clean restore drill; scheduled Neon snapshots (unavailable on this project); durable event transport/consumer acknowledgements and an independent worker; password-reset API and transactional email sender; full multi-project management UI; real tenant knowledge/document retrieval and external research tools; operational monitoring/alerting and measured RPO/RTO; Android release signing and physical Galaxy A30 validation; full authenticated user journey and task/approval lifecycle acceptance; independent penetration/load testing; and production release approval. The Render PostgreSQL Free source expires on 2026-12-24 and its IP allowlist is empty; Render Key Value persistence is disabled. The new default-project registration behavior is deployed and CI-tested, but no owner account or synthetic application data was created in production.

## Deployment inputs still required

Cloud vendor/region, model provider accounts, actual budget amounts and quotas, identity hosting, data residency, backup destination/retention, RPO/RTO, initial integration inventory, device inventory, and the Cyber Defense asset allowlist remain deployment configuration. Unknown values must fail closed where they affect cost, privacy, authorization, or external side effects.

## Implementation entry gate

Treat the copied P9.3 + PR #10 source snapshot as the current advanced baseline and V5 as a historical handoff artifact; preserve existing code and do not rebuild from scratch. Close the remaining release blockers documented in [VALIDATION.md](VALIDATION.md), establish durable production infrastructure and backups, complete Android signing/device validation, and prove the full task lifecycle before expanding the system. Preserve the modular-monolith approach; do not build all 25 engines as separate microservices at once. Every phase must satisfy its mapped acceptance tests before expansion.
