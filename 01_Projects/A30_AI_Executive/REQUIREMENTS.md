# A30 AI Executive — Requirements and Acceptance Criteria

- **Status:** Design baseline
- **Requirement language:** MUST = mandatory; SHOULD = strong default; MAY = optional
- **Date:** 2026-11-29

## 1. Product scope

A30 AI Executive is a user-controlled executive orchestration system. It is not a general-purpose autonomous agent with unrestricted access. It coordinates models, specialist agents, knowledge, workflows, integrations, and enrolled devices under explicit policies.

### In scope

- Executive command center and task lifecycle.
- Multi-provider model routing.
- Durable workflow orchestration.
- Specialist agent runtime and registry.
- User-controlled memory and knowledge.
- Approval and policy enforcement.
- Integration and device execution routing.
- Android companion with future cross-platform device adapters.
- Skill Foundry with sandboxing and activation gates.
- Defensive Cyber Defense/SOC agent.
- Audit, observability, cost governance, backup, and recovery.

### Out of scope for initial release

- Unrestricted autonomous financial activity.
- Bypassing OS security or application access controls.
- General offensive cyber operations or testing third-party assets without authorization.
- Automatic public deployment or account connection without explicit authorization.
- A requirement that every logical module be a separately deployed microservice.
- Guaranteed background control of arbitrary Android applications.

## 2. Functional requirements

### FR-01 — Command center
The system MUST provide a single authenticated place to submit requests, inspect task state, view outputs, review pending approvals, manage devices, and inspect memory. It SHOULD support responsive web access before or alongside the Android companion.

**Acceptance:** a user can create a task, follow its state, inspect its result, and see any approval requirement without accessing internal databases.

### FR-02 — Task orchestration
The system MUST persist task state, support long-running workflows, deadlines, retries, cancellation, pause/resume, and recovery after worker restart.

**Acceptance:** a test workflow survives process restart and resumes without losing its durable state or duplicating a verified side effect.

### FR-03 — Multi-model gateway
The system MUST support multiple model providers through provider-neutral contracts and policy-controlled routing. It MUST record model/provider, latency, token usage where available, and cost.

**Acceptance:** a representative task can be routed to two configured providers without changing agent business logic; a disallowed provider is rejected by policy.

### FR-04 — Specialist agents
Each agent MUST have a manifest, bounded role, version, input/output schema, tool allowlist, quotas, and execution identity. Agents MUST NOT inherit unrestricted user or system credentials.

**Acceptance:** an agent cannot invoke a tool absent from its manifest or task grant; denied attempts are auditable.

### FR-05 — Memory and knowledge
The system MUST support review, correction, export, deletion, source provenance, scope separation, and retention. Retrieved external content MUST be marked untrusted and MUST NOT override system or user instructions.

**Acceptance:** users can find the source behind a stored fact, edit it, delete it, and verify that retrieval no longer returns the deleted record after the defined deletion window.

### FR-06 — Approval and policy
The system MUST classify actions by risk and enforce authorization immediately before side effects. Approvals MUST identify the exact action, target, parameters, scope, and expiry; a changed action requires a new approval.

**Acceptance:** an approved low-risk action executes within scope; an altered or expired action is blocked; a high-risk action remains pending until approved.

### FR-07 — Device registry and routing
Devices MUST enroll with unique identity and explicit capabilities. The system MUST support revocation, re-enrollment, capability updates, and task routing based on capability and policy.

**Acceptance:** a revoked device cannot receive new work or authenticate; an unsupported capability is not dispatched.

### FR-08 — Android companion
The initial Android companion SHOULD support secure enrollment, status reporting, approved task receipt, local execution of supported capabilities, acknowledgement, result return, and reconnect reconciliation. Shizuku and VirtualDisplay MUST remain optional capability modules.

**Acceptance:** supported work completes on a test device; unavailable permissions/capabilities fail closed with a clear reason; revoked or expired task envelopes are rejected.

### FR-09 — Integrations
External integrations MUST use per-connector scopes, revocable credentials, explicit data classification, and policy checks. External writes MUST use idempotency or reconciliation where supported.

**Acceptance:** connector scopes can be reviewed and revoked; an action outside the granted scope is denied.

### FR-10 — Proactive intelligence
The system SHOULD monitor only user-authorized sources and produce prioritized recommendations. Proactive behavior MUST be configurable, rate-limited, explainable, and non-destructive by default.

**Acceptance:** informational alerts can be generated without side effects; any consequential action follows the approval policy.

### FR-11 — Skill Foundry
New or modified skills MUST be versioned, scanned, sandbox-tested, evaluated against declared tests, signed or otherwise integrity-protected, and approved before production activation. Revocation MUST prevent future dispatch.

**Acceptance:** an unapproved skill cannot execute in production; a revoked skill is denied even if an agent requests it.

### FR-12 — Cyber Defense / SOC
The Cyber Defense agent MUST operate defensively, continuously where infrastructure allows, and only against an explicit allowlist of owned or authorized assets. It MUST separate observation from remediation. Production changes, intrusive tests, external scans, and disruptive actions require approval.

**Acceptance:** out-of-scope targets are rejected; all findings retain evidence and asset identity; production remediation is blocked until approved.

### FR-13 — Audit and observability
The system MUST record actor, action, target, authorization decision, approval reference, timestamps, correlation/task IDs, result, and relevant cost metadata for consequential operations. Audit records MUST be protected from agent modification.

**Acceptance:** a reviewer can reconstruct the sequence and authorization basis for a sample sensitive action.

### FR-14 — Financial governance
The system MUST enforce hard budgets, per-provider quotas, rate limits, alerts, and kill switches. No paid provider, subscription, purchase, or other financial commitment may be activated without explicit user approval.

**Acceptance:** reaching a configured cap blocks further paid requests; missing or unknown budget configuration defaults to deny paid usage.

### FR-15 — Backup and recovery
The system MUST support encrypted, versioned backups of critical data and documented restore procedures. Restore tests MUST be scheduled and recorded.

**Acceptance:** a clean environment can restore a defined backup and pass integrity checks within the target recovery objectives selected before production.

## 3. Non-functional requirements

- **Security:** least privilege, strong identity, secure secrets, encryption in transit/at rest, sandboxing, auditable authorization.
- **Privacy:** data minimization, retention controls, user export/delete, provider-specific data policies.
- **Reliability:** durable task state, bounded retries, idempotent side effects, recoverable queues.
- **Portability:** provider-neutral model contracts, standard APIs, capability-based device adapters, containerized services.
- **Maintainability:** versioned schemas, documented interfaces, automated tests, reproducible builds.
- **Observability:** structured logs, metrics, traces, correlation IDs, security and cost events.
- **Performance:** establish measurable latency and throughput SLOs from pilot workloads; do not invent targets before workload evidence exists.
- **Accessibility/localization:** RTL-ready UI and Arabic localization; preserve Unicode and locale-aware formatting.
- **Resource efficiency:** the A30 client must offload heavy reasoning and orchestration to cloud services and remain usable under constrained memory and connectivity.

## 4. Platform requirements

### Initial device profile
- Samsung Galaxy A30, Android 11, 4 GB RAM — initial compatibility target only.
- The client MUST degrade gracefully when background execution, battery optimization, permissions, or vendor restrictions limit capabilities.
- Use Android-supported scheduling and foreground execution patterns where applicable.
- Do not assume root, Shizuku, VirtualDisplay, unrestricted accessibility, or persistent background services.

### Future device profiles
- Android, iOS where permitted by platform policy, Windows, Linux, macOS, and cloud workers.
- Common enrollment, identity, task envelope, capability, acknowledgement, and revocation contracts.
- Platform-specific adapters declare capabilities rather than pretending every platform supports every action.

## 5. Global acceptance gates

A release cannot pass unless:
1. No critical authorization or cross-user data isolation failure is open.
2. Sensitive side effects are policy-checked immediately before execution.
3. Task restart/retry tests prove no duplicate irreversible side effects.
4. Secrets are absent from source, logs, prompts, and artifacts.
5. Cost caps and paid-usage deny-by-default behavior are verified.
6. Device revocation is effective.
7. Backup restore has been tested for the release scope.
8. Required platform, accessibility, privacy, and security checks pass.
9. All known limitations and unsupported device capabilities are documented.

## 6. Open deployment parameters

These are operational inputs, not missing architecture: cloud provider/region, production budget amounts, model-provider accounts, data residency requirements, exact retention and RPO/RTO values, initial integration inventory, and enrolled device inventory. The system must remain safe when any of these values is unset.
