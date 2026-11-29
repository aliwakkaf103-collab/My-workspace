# A30 AI Executive

## Current status

**Design consolidation complete.** Phase 0 documentation baseline is consolidated. **Implementation has not started.** The project conversations have been reviewed, historical user decisions recovered, the 25-engine master architecture documented, and the ten-domain requirements traceability matrix completed as a design artifact.

A30 AI Executive is a persistent, model-independent personal executive system. It coordinates a central intelligence core, specialist agents, long-running workflows, memory and knowledge, authorized integrations, communication, business/resource intelligence, defensive security, and enrolled execution devices.

The first device profile is Samsung Galaxy A30 / Android 11 / 4 GB RAM / no Root. The architecture is not tied to that phone and supports future Android, iOS where permitted, Windows, Linux, macOS, cloud workers, and authorized physical-world adapters.

This repository contains a design and developer handoff package. It is not an application, deployed cloud service, enrolled device, or proof of runtime readiness.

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

**Not completed:** application source code, cloud provisioning, account connections, secrets provisioning, provider selection/activation, Android build, device enrollment, integrations, runtime tests, penetration testing, backup restore drills, or production deployment.

## Deployment inputs still required

Cloud vendor/region, model provider accounts, actual budget amounts and quotas, identity hosting, data residency, backup destination/retention, RPO/RTO, initial integration inventory, device inventory, and the Cyber Defense asset allowlist remain deployment configuration. Unknown values must fail closed where they affect cost, privacy, authorization, or external side effects.

## Implementation entry gate

The first implementation must be a minimal safe vertical slice proving identity, policy enforcement, one durable workflow, model routing, audit, and one enrolled executor. Do not build all 25 engines as separate microservices at once. Every phase must satisfy its mapped acceptance tests before expansion.
