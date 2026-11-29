# A30 AI Executive — Delivery Roadmap

- **Status:** Phase 0 design documentation consolidated; implementation not started
- **Planning principle:** prove a safe vertical slice before expanding the system
- **Date:** 2026-11-29

## Phase 0 — Engineering foundation and design consolidation

**Status: Documentation baseline complete**

Completed design deliverables in this repository:
- Recovered user-confirmed decisions and project chronology from A30 project conversations.
- Consolidated 25-engine master architecture and cross-cutting control layers.
- System architecture and deployment baseline.
- Functional/non-functional requirements and ten-domain traceability matrix.
- Agent registry, security team, Skill Foundry, and Self-Development Lab specification.
- Memory, data, API, and event contracts.
- Command Center, invocation, communication, and digital identity specification.
- Business/resource self-sufficiency and financial governance.
- Security/trust model, delegated ADR baseline, validation strategy, and phased delivery plan.

Phase 0 exit means the design package is coherent and traceable. It does **not** mean any software has been built or tested.

## Phase 1 — Infrastructure and security foundation

Deliverables:
- Select cloud vendor/region and approve a numeric budget.
- Provision private network, TLS, secret management, deployment pipeline, and monitoring.
- Deploy PostgreSQL, object storage, Temporal, NATS JetStream, and OIDC identity provider.
- Establish backup encryption, versioning, retention, and restore automation.
- Implement audit, cost guard, policy, and emergency stop before enabling paid model usage.

Exit criteria:
- Repeatable deployment from version-controlled configuration.
- No secrets in Git/images/logs.
- Identity, authorization, audit, monitoring, budget caps, and restore drill pass.

## Phase 2 — Executive core vertical slice

Deliverables:
- Authenticated Command Center and Executive Console.
- API gateway, identity integration, policy/approval service.
- Durable task orchestration and one agent runtime.
- One model provider adapter only after provider and budget approval.
- PostgreSQL task records, audit trail, and cost accounting.
- One read-only or controlled test integration.

Exit criteria:
- A task can be created, authorized, executed, observed, cancelled, and recovered.
- Disallowed actions are denied server-side.
- Retries/restarts do not duplicate side effects.
- Model usage is attributable and capped.

## Phase 3 — Memory, knowledge, and agent foundations

Deliverables:
- Six memory classes with provenance, correction, export, deletion, and retention.
- Knowledge research and source verification.
- Agent registry, manifests, isolated workers, and scoped identities.
- Retrieval with classification and access filtering.
- Evaluation and regression test framework.

Exit criteria:
- Memory lifecycle tests pass.
- Agent isolation and prompt-injection tests pass.
- Agents cannot exceed declared tools, data scopes, or quotas.

## Phase 4 — Device execution and Android companion

Deliverables:
- Device enrollment, capability registry, secure messaging, revocation, and migration.
- Android companion for Galaxy A30 / Android 11 / 4 GB.
- Task envelopes, acknowledgements, local execution, offline queue, and reconciliation.
- Supported Android API-based capabilities.
- Optional Shizuku and VirtualDisplay adapters only after device-specific proof.

Exit criteria:
- Enrollment/revocation tests pass.
- Process kill, reboot, network loss, expiry, and permission denial behave safely.
- Unsupported tasks fail closed and explain why.
- No claim of unrestricted background UI control.

## Phase 5 — Integrations, communication, Skill Foundry, and proactive intelligence

Deliverables:
- Per-integration OAuth scopes and revocation.
- Communication channels and combined user-selected message policy.
- Skill packaging, scanning, sandbox, evaluation, approval, signing, and rollback.
- Proactive monitoring of explicitly authorized sources.
- Recommendation tiers, rate limits, quiet periods, and notification controls.

Exit criteria:
- Unapproved skills cannot run in production.
- External writes require correct authorization.
- Proactive alerts are measured for relevance and false positives.
- AI identity disclosure and anti-spam/platform controls are enforced.

## Phase 6 — Business/resource intelligence and Cyber Defense / SOC

Deliverables:
- Resource needs discovery, cost attribution, budgets, and forecasts.
- Opportunity scoring and approved business project workflows.
- Explicit SOC asset inventory and authorization records.
- Defensive telemetry, alert triage, evidence preservation, isolated test lab.
- Independent Security Auditor and Incident Response workflows.
- Approval workflow for intrusive tests and production remediation.

Exit criteria:
- Paid actions are denied without exact approval and configured budget.
- Out-of-scope assets are blocked.
- Findings are evidence-backed and traceable.
- SOC cannot alter its own scope or permissions.

## Phase 7 — Hardening and controlled production

Deliverables:
- Independent security review and scoped penetration test.
- Load, chaos, disaster-recovery, and device-matrix validation.
- Operational runbooks, incident response, upgrade/rollback procedures.
- RPO/RTO, retention, SLOs, support, and cost envelope.
- Release checklist and user-facing limitations.

Exit criteria:
- All global acceptance gates in REQUIREMENTS.md and TRACEABILITY.md pass.
- No unresolved critical/high security issue.
- Backup restoration and incident response are rehearsed.
- Provider choices, data residency, production scope, and financial limits are configured.

## Critical path

Infrastructure/security foundation → executive core vertical slice → memory and agent isolation → device enrollment/Android companion → integrations/communication/skills → business and SOC → production hardening.

The Android companion must not be the only control plane. It depends on cloud identity, policy, task, memory, and device contracts.

## Scope control

Do not implement all 25 engines as separate services at once. Add capabilities only when they have a user outcome, owner, data classification, tool boundary, cost model, acceptance tests, and rollback path.
