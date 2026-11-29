# A30 AI Executive — Delivery Roadmap

- **Status:** Design baseline complete; delivery not started
- **Planning principle:** prove a safe vertical slice before expanding the system

## Phase 0 — Design and delivery readiness

**Status: Completed in this documentation change**

Deliverables:
- System architecture and component boundaries.
- Functional and non-functional requirements.
- Security/trust model and approval rules.
- Architecture decisions ADR-025 through ADR-036.
- Phased delivery plan and validation gates.

Exit criteria: design documents agree on authority boundaries, source-of-truth ownership, workflow semantics, device role, cost controls, and acceptance evidence.

## Phase 1 — Infrastructure foundation

Deliverables:
- Selected cloud region/provider and approved budget.
- Secure deployment environment, private networking, TLS, secret management.
- PostgreSQL, object storage, Temporal, NATS JetStream, identity provider.
- Central logs, metrics, traces, alerting, backup and restore automation.
- Infrastructure-as-code and repeatable deployment pipeline.

Exit criteria:
- Clean deployment from version-controlled configuration.
- Secrets are not stored in Git or images.
- Authentication, authorization, audit, monitoring, and restore drill pass.
- Hard financial controls are active before any paid model route is enabled.

## Phase 2 — Executive core vertical slice

Deliverables:
- Authenticated Command Center.
- API gateway and policy/approval service.
- Durable task orchestration with Temporal.
- One agent runtime and one model provider adapter (only after provider and budget approval).
- PostgreSQL-backed task records, audit trail, and cost accounting.
- One read-only integration or controlled test tool.

Exit criteria:
- A task can be created, authorized, executed, observed, cancelled, and recovered.
- Disallowed actions are denied server-side.
- Retry/restart does not duplicate side effects.
- Model usage is attributable and capped.

## Phase 3 — Memory and specialist agents

Deliverables:
- User/project memory with provenance, correction, export, deletion, and retention.
- Agent registry and manifests.
- Isolated agent workers and tool-scoped identities.
- Retrieval with classification and access filtering.
- Cross-agent handoff and structured result validation.

Exit criteria:
- Memory lifecycle tests pass.
- Agent isolation and prompt-injection tests pass.
- Agents cannot exceed declared tools, data scopes, or quotas.

## Phase 4 — Device execution and Android companion

Deliverables:
- Device enrollment, capability registry, secure messaging, revocation.
- Android companion baseline for Galaxy A30 / Android 11 / 4 GB.
- Task envelopes, acknowledgements, local execution, offline queue and reconciliation.
- Supported Android API-based capabilities.
- Optional Shizuku and VirtualDisplay adapters only after device-specific proof.

Exit criteria:
- Enrollment and revocation tests pass.
- App restart, network loss, reboot, expired task, and permission-denial cases behave safely.
- Unsupported tasks fail closed and explain why.
- No assumption of unrestricted background UI control.

## Phase 5 — Integrations, Skill Foundry, and proactive intelligence

Deliverables:
- Per-integration OAuth scopes and revocation.
- Skill packaging, scanning, sandbox, evaluation, approval, signing, and rollback.
- Proactive monitoring of explicitly authorized sources.
- Recommendation tiers, rate limits, quiet periods, and notification controls.

Exit criteria:
- Unapproved skills cannot run in production.
- External writes require the correct authorization.
- Proactive alerts are measured for relevance and false positives.
- New capabilities cannot self-authorize.

## Phase 6 — Cyber Defense / SOC

Deliverables:
- Explicit asset inventory and authorization records.
- Defensive telemetry ingestion, alert triage, evidence preservation.
- Isolated lab for safe validation and regression testing.
- Approval workflow for intrusive tests and production remediation.
- Continuous monitoring with documented coverage and blind spots.

Exit criteria:
- Out-of-scope assets are blocked.
- Findings are evidence-backed and traceable.
- Production changes and intrusive/external tests require approval.
- SOC agent cannot alter its own scope or permissions.

## Phase 7 — Hardening and controlled production

Deliverables:
- Independent security review and scoped penetration test.
- Load, chaos, disaster-recovery, and device-matrix validation.
- Operational runbooks, incident response, upgrade/rollback procedures.
- RPO/RTO, retention, SLOs, support, and cost envelope.
- Release checklist and user-facing limitations.

Exit criteria:
- All global acceptance gates in REQUIREMENTS.md pass.
- No unresolved critical/high security issue.
- Backup restoration and incident response are rehearsed.
- User has reviewed the production scope, provider choices, and financial limits.

## Critical path

Infrastructure/security foundation → executive core vertical slice → memory and agent isolation → device enrollment/Android companion → integrations and skills → SOC → production hardening.

The Android companion must not be built as the first or only control plane. It depends on the identity, policy, task, and device contracts established in the cloud core.

## Scope control

Do not implement every proposed agent or integration at once. Add capabilities only when they have a clear user outcome, owner, data classification, tool boundary, cost model, acceptance tests, and rollback path.
