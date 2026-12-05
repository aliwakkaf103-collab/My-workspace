# A30 AI Executive

## Current status

The live state of A30 (what works, what is broken, deployment locations, test results, with verification dates) is kept in **one** place: [AI_STATE.md](AI_STATE.md). This README deliberately holds no rolling status, because it goes stale within hours. The commit hashes, deploy IDs and CI run quoted in the evidence paragraph below are a frozen 2026-12-02 snapshot, not current state. Do not copy status into this file; update `AI_STATE.md` instead.

## Continuity entry point

Any AI or human starting work on A30 reads, in order: [AI_READ_FIRST.md](AI_READ_FIRST.md), [AI_STATE.md](AI_STATE.md), [AI_DECISIONS.md](AI_DECISIONS.md), [AI_PERSONA.md](AI_PERSONA.md). Dated handoff and deployment history up to 2026-12-01 lives in `../../03_Archive/A30_AI_Executive/` (the dated logs there end 2026-12-01 per their filenames). Continue from the existing `Implementation/AI-Platform/` source tree ([Implementation guide](Implementation/README.md), [docs index](Implementation/AI-Platform/docs/INDEX.md)); do not recreate the project. Run the tests with `bash scripts/pre_push_gate.sh` from that folder. Release notes are indexed in [Implementation/AI-Platform/docs/release/README.md](Implementation/AI-Platform/docs/release/README.md).

## Canonical project documents

| Document | Purpose |
|---|---|
| [Project history](PROJECT_HISTORY.md) | Recovered conversation provenance, confirmed user decisions, and exact historical stopping point |
| [System architecture](ARCHITECTURE.md) | **Canonical** architecture: system boundaries, data flow, deployment baseline, and resilience |
| [Master architecture tree](MASTER_ARCHITECTURE.md) | Detail appendix to ARCHITECTURE.md: all 25 engines, shared control layers, and execution targets |
| [Requirements](REQUIREMENTS.md) | Product scope, mandatory behavior, and non-functional requirements |
| [Long-term vision](LONG_TERM_VISION.md) | The owner dream, kept separate from the plan: not a promise, not currently buildable |
| [Requirements coverage](REQUIREMENTS_COVERAGE.md) | The owner's stated requirements mapped to where this repo covers them, with gaps |
| [Requirements traceability](TRACEABILITY.md) | Ten-domain requirements mapped to owners, tests, and phases |
| [Agents and skills](AGENTS_AND_SKILLS.md) | Agent registry, security team, Skill Foundry, and Self-Development Lab |
| [Data and API contracts](DATA_AND_API_CONTRACTS.md) | Data domains, memory model, API groups, events, and idempotency |
| [UX and communication](UX_AND_COMMUNICATION.md) | Command Center, invocation, messaging policy, and interaction behavior |
| [Business and resource governance](BUSINESS_AND_RESOURCE_GOVERNANCE.md) | Self-sufficiency, business intelligence, costs, and financial controls |
| [Security](SECURITY.md) | A30 threat model, identity, permissions, defensive SOC scope, and controls (repo-wide policy: [root SECURITY.md](../../SECURITY.md)) |
| [Decisions](AI_DECISIONS.md) | Single decision register: user-confirmed decisions U-001..U-030, delegated ADRs, and the dated decision log  |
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

**Existing implementation evidence:** The canonical source tree remains under `Implementation/AI-Platform/`. PR #31 fixed the isolated CI migration fixture; PR #32 added atomic primary-project creation during registration; PR #33 normalized the registration slug; PR #35 configured the Android debug APK for the live API; PRs #37–#38 refreshed the APK and deployment documentation. Render deployments of 2026-12-02 (since superseded; `AI_STATE.md` tracks the currently deployed commit): API `dep-dc70p6vavr4c73fc4t8g` on `0e4a9f18bbe8e66b9a088c52aa14bfb02262a93f`, Web `dep-dc70m6favr4c73fc14i0` on `79ce75a00a3b59b85b3b1c73e101cd6e532bf47b`. Cloudflare Pages deployment `eb5528a7-c6d0-408b-b077-680801ce05bd` is live from main commit `e838dc7d8d0d840357523c153bdd1daf97b94b0b`. Main CI run [46540436902](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46540436902) passed all six jobs and produced Android APK, R8 mapping, web dist, and Gitleaks SARIF artifacts. The debug APK is for device testing; the release APK is unsigned. Direct API and Pages proxy health checks succeeded. See [AI_STATE.md](AI_STATE.md) and [VALIDATION.md](VALIDATION.md) for evidence and limits.

**Remaining acceptance gaps:** SMTP provider credentials and end-to-end email-delivery acceptance (the secure reset API and UI are implemented, but no SMTP account is configured); first-project provisioning in the existing production tenant and end-to-end project workflow acceptance; real tenant knowledge/document retrieval and external research tools; durable event delivery with consumer acknowledgements/replay; an independent continuously available worker; production monitoring/alerting and measured RPO/RTO; Android release signing and physical Galaxy A30 / Android 11 acceptance; independent penetration/load testing; and production release approval. The existing approval/task lifecycle is now covered by the merged regression changes, but the entire product is not accepted end to end. Independent off-site encrypted backup and clean restore automation remain explicitly deferred by the owner until requested; do not start them. The original Render PostgreSQL Free source expires 2026-12-24; Render Key Value persistence is disabled. The pre-PR #32 account still has no primary project; no production backfill has been performed. My-workspace has been public since 2026-12-04 (the owner's choice). The `main` branch-protection status is unverified from here; the reason previously stated (Rulesets enforcement needing GitHub Team on a private repo) rested on the repo being private and no longer applies. Branch protection remains deferred until the final governance pass. Neon public connections remain enabled with an empty IP allowlist and need a planned network-access review.

## Deployment inputs still required

Cloud vendor/region, model provider accounts, actual budget amounts and quotas, identity hosting, data residency, backup destination/retention, RPO/RTO, initial integration inventory, device inventory, and the Cyber Defense asset allowlist remain deployment configuration. Unknown values must fail closed where they affect cost, privacy, authorization, or external side effects.

## Implementation entry gate

Treat the copied P9.3 + PR #10 source snapshot as the current advanced baseline and V5 as a historical handoff artifact; preserve existing code and do not rebuild from scratch. Close the remaining release blockers documented in [VALIDATION.md](VALIDATION.md), establish durable production infrastructure and backups, complete Android signing/device validation, and prove the full task lifecycle before expanding the system. Preserve the modular-monolith approach; do not build all 25 engines as separate microservices at once. Every phase must satisfy its mapped acceptance tests before expansion.


_Last verified: 2026-12-05_
