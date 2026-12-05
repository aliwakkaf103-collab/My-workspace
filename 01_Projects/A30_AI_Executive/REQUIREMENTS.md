# A30 AI Executive — Product Requirements

- **Status:** Consolidated design baseline
- **Date:** 2026-11-29
- **Requirement language:** MUST = mandatory; SHOULD = strong default; MAY = optional
- **Detailed traceability:** [TRACEABILITY.md](TRACEABILITY.md)

## 1. Product definition

A30 AI Executive is a persistent, model-agnostic executive agent system with one central intelligence core, specialist agents, durable tasks, memory/knowledge, authorized communication and integrations, multi-device execution, proactive operations, business/resource intelligence, and defensive security.

It is not unrestricted autonomous software. Autonomy operates within user-defined goals, policies, scoped permissions, approval requirements, and platform/legal constraints.

## 2. User-confirmed product requirements

- The system MUST preserve a persistent identity, memory, projects, and task state independent of model provider and physical device.
- The system MUST support a cloud-first hybrid architecture and offline-safe local operation.
- The initial Android target MUST be considered no-Root, Galaxy A30 / Android 11 / 4 GB RAM.
- The system MUST support background-first execution and preserve the foreground screen whenever a supported non-UI route exists.
- The system SHOULD support floating bubble, notification shortcut, voice, and wake-word invocation where platform and battery conditions allow.
- The system MUST use one executive core to coordinate specialist agents.
- The system MUST support high autonomy for authorized routine work, with approval for important, sensitive, destructive, external high-impact, production-changing, and financial actions.
- The system MUST support automatic, reviewable, editable, exportable, and deletable memory with provenance.
- The system MUST support persistent knowledge with sources, confidence, contradiction/freshness handling, and fact/inference distinction.
- The system MUST support multi-model routing without binding A30 identity to one provider.
- The system MUST support multi-device enrollment, capability discovery, migration, revocation, and safe task handoff.
- The system MUST support a Skill Foundry and isolated Self-Development Lab; new skills/capabilities require review and approval before activation.
- The system SHOULD proactively monitor authorized projects/tasks and surface useful opportunities/issues without notification spam.
- The system SHOULD support business/revenue analysis and resource self-sufficiency while retaining user control over finances and legal commitments.
- The system MUST include a defensive Cyber Defense capability, independent Security Auditor, Incident Response Agent, and Security Operations Center.
- The system MAY extend to authorized physical-world devices in future platform-specific phases.

## 3. Functional requirements

### FR-01 — Executive Command Center
The system MUST provide one authenticated control surface for requests, task status, approvals, projects, agents, memory, devices, integrations, business/finance, security, and operations.

### FR-02 — Executive Console
The system MUST support text and SHOULD support voice interaction. It MUST return a task acknowledgement, progress, final result, or a clear blocker.

### FR-03 — Durable task lifecycle
The system MUST persist tasks and support dependencies, scheduling, deadlines, pause/resume, cancellation, retries, recovery, and outcome reconciliation.

### FR-04 — Central intelligence
The system MUST separate intent understanding, reasoning, planning, decision support, context retrieval, learning, and goal management from authorization.

### FR-05 — Multi-agent orchestration
The system MUST register, assign, supervise, evaluate, isolate, suspend, and replace specialist agents with bounded manifests and scoped permissions.

### FR-06 — Model-agnostic routing
The system MUST route tasks across multiple allowed providers/models based on capability, quality, privacy, latency, availability, and budget. Fallback must obey the same policies.

### FR-07 — Memory and knowledge
The system MUST support six memory classes, source provenance, confidence, review/correction/export/deletion, freshness, conflict detection, and scope isolation.

### FR-08 — Governance and approval
The system MUST enforce RBAC/ABAC, risk classification, action-specific approvals, short-lived delegated grants, audit, and emergency stop. Approval must bind to exact action parameters and expire.

### FR-09 — Device-independent execution
The system MUST enroll devices with unique identities and capability profiles, route only supported work, support revocation and migration, and reconcile offline tasks safely.

### FR-10 — Android companion
The system MUST support the initial Galaxy A30 profile without Root. Shizuku, VirtualDisplay, Accessibility, and wake-word listening remain optional, permission-bound capabilities.

### FR-11 — Integrations
The system MUST register connectors with scopes, credentials references, versions, tests, revocation, rate limits, and verified webhooks. External writes require authorization.

### FR-12 — Communication and digital identity
The system MUST apply the combined user-selected message policy: clear ordinary commands may send directly; preview is shown when requested or when ambiguous/sensitive; contact trust settings never override protected-action policy. A30 must disclose AI identity where required and must not impersonate a human.

### FR-13 — Proactive intelligence
The system SHOULD monitor authorized sources, identify issues/opportunities, track long-term goals, and recommend or execute safe delegated actions. Alerts must be tiered and rate-limited.

### FR-14 — Skill Foundry and self-development
The system MUST sandbox, scan, test, evaluate, version, and obtain approval before activating new skills or promoting production changes. Rollback is mandatory.

### FR-15 — Cyber Defense / SOC
The system MUST limit security activity to owned or explicitly authorized assets, preserve evidence, separate defense/audit/incident response roles, and require approval for intrusive tests and production-impacting changes.

### FR-16 — Financial and resource governance
The system MUST meter cost and enforce deny-by-default paid usage. No purchase, payment, subscription, transfer, or financial/legal commitment may occur without explicit approval.

### FR-17 — Business and revenue intelligence
The system SHOULD research opportunities, prepare business cases, manage approved projects, and report verified revenue/expenses separately from forecasts.

### FR-18 — File and document intelligence
The system SHOULD discover, parse, index, convert, organize, and version authorized files while preserving ownership and access controls.

### FR-19 — Monitoring and reliability
The system MUST monitor health, queues, agents, devices, integrations, costs, and security events; failures must be bounded, observable, and recoverable.

### FR-20 — Backup and recovery
The system MUST support encrypted, versioned backups, integrity checks, restore procedures, and periodic restore drills. RPO/RTO must be selected before production.

### FR-21 — Human control and transparency
The system MUST provide inspectable activity, approval history, per-task pause/cancel, emergency stop, permission revocation, and user memory controls.

### FR-22 — Performance
The system SHOULD minimize unnecessary UI operations and reasoning, route to the fastest compliant executor, parallelize independent work, and measure end-to-end and per-stage latency.

### FR-23 — Localization and accessibility
The interface SHOULD be Arabic-first, RTL-ready, responsive, accessible, and Unicode-safe.

### FR-24 — Platform and legal compliance
All device, browser, messaging, account, and physical-world actions MUST obey platform permissions, terms, applicable law, and the explicit asset/account scope.

## 4. Non-functional requirements

- Security: least privilege, zero-trust boundaries, isolation, secure secrets, encryption, auditable authorization.
- Privacy: minimization, purpose limitation, consent, retention, export/delete, provider-specific data policy.
- Reliability: durable task state, bounded retries, idempotent side effects, recovery, and reconciliation.
- Portability: provider-neutral model contracts, standard APIs, capability-based device adapters.
- Maintainability: versioned schemas, documented contracts, automated tests, reproducible builds.
- Observability: structured logs, metrics, traces, correlation IDs, security and cost events.
- Performance: measurable latency/throughput SLOs derived from pilot workloads, not invented guarantees.
- Resource efficiency: heavy reasoning and development workloads are cloud-first; A30 client degrades gracefully under 4 GB RAM and unstable connectivity.

## 5. Out of scope / prohibited assumptions

- No Root requirement or promise of unrestricted Android control.
- No guaranteed background UI control of every application.
- No bypassing OS permissions, MFA, CAPTCHA, platform protections, or third-party authorization.
- No offensive cyber activity against assets outside explicit authorization.
- No autonomous spending or financial commitments.
- No claim that a design document, successful build, or isolated unit test proves end-to-end readiness.
- No claim of production readiness before the global acceptance gates pass.

## 6. Acceptance and traceability

All requirements map to owners, contracts, policy rules, phases, and acceptance evidence in [TRACEABILITY.md](TRACEABILITY.md). A requirement is design-covered only when those links exist; it is implementation-verified only when test evidence is attached.

## Review notes (2026-12-05)

- **Source for build status:** `01_Projects/A30_AI_Executive/Implementation/AI-Platform/docs/TRACEABILITY_MATRIX.md` (50-domain matrix, live-fetched from `main` on 2026-12-05). Status mapping uses the matrix's own wording: مفقود / غير موجود = not built; منفّذ جزئيًا / أولي / نواة موجودة / تجريبي (Mock) = partly built. No requirement is marked built: the matrix lists no domain as fully implemented, and the design traceability doc (`01_Projects/A30_AI_Executive/TRACEABILITY.md`, 2026-11-29) states that the existing partial evidence "does not satisfy the full acceptance matrix".
- **Wording pass:** no wording changes made. This file is English-only; `apps/web/src/i18n/arCopy.test.ts` was read before this review and guards Arabic copy in `translations.ts`, which this file does not contain and which is out of scope for this task. The header link to `TRACEABILITY.md` was verified live (HTTP 200, real content) — no fix needed.
- **Section 6 wording note (not changed):** "All requirements map to owners, contracts, policy rules, phases, and acceptance evidence in TRACEABILITY.md" overstates what the matrix shows: the 50-domain matrix records domain, phase, initial status, and target path only — no per-requirement owner, contract, or acceptance evidence. Left unchanged; flag for the owner.

### Functional requirements (FR-01–FR-24)

- FR-01 Executive Command Center — partly built — domain 26 Web Dashboard: أولي (يحتاج إكمال).
- FR-02 Executive Console — partly built — text via domain 26 (أولي); voice via domain 11 Voice Agent: مفقود.
- FR-03 Durable task lifecycle — partly built — domain 04 Task Orchestrator: منفّذ جزئيًا; domain 22 Scheduler: مفقود.
- FR-04 Central intelligence — not built — domains 01 Executive Core, 02 Intent Parser, 03 Planner: مفقود.
- FR-05 Multi-agent orchestration — partly built — domain 05 Agent Registry: منفّذ جزئيًا.
- FR-06 Model-agnostic routing — partly built — domain 33 Model Router: مفقود; domain 34 Provider Abstraction: تجريبي (Mock).
- FR-07 Memory and knowledge — partly built — domain 13 Memory Engine: منفّذ جزئيًا; domain 14 Knowledge Base: مفقود.
- FR-08 Governance and approval — partly built — domain 17 Policy Engine: نواة موجودة; domain 18 Approval Center: منفّذ جزئيًا (ينقصه فحص `expires_at`); domain 37 Audit Ledger: منفّذ جزئيًا.
- FR-09 Device-independent execution — not built — domain 09 Device Agent: مفقود; domains 27 Android App, 28 Background Service: غير موجود.
- FR-10 Android companion — not built — domains 27, 28, 29 Shizuku Adapter: غير موجود.
- FR-11 Integrations — partly built — domain 19 Tool Gateway: تجريبي (Mock); domain 20 Integration Hub: مفقود.
- FR-12 Communication and digital identity — partly built — domain 12 Communication Agent: مفقود; domain 21 Identity Profiles: منفّذ جزئيًا.
- FR-13 Proactive intelligence — not built — domain 23 Notification Center: مفقود; no proactive-monitoring domain in the matrix.
- FR-14 Skill Foundry and self-development — not built — domains 15 Skill Registry, 16 Skill Builder: مفقود.
- FR-15 Cyber Defense / SOC — not built — domains 38 Security Center, 39 Defensive SOC Agent: مفقود.
- FR-16 Financial and resource governance — not built — domains 41 Usage & Cost Meter, 42 Billing/Quota: مفقود.
- FR-17 Business and revenue intelligence — not built — domain 06 Research Agent: مفقود; no business/revenue domain in the matrix.
- FR-18 File and document intelligence — not built — domain 24 File Manager: مفقود.
- FR-19 Monitoring and reliability — partly built — domains 35 Event Bus, 43 Observability, 44 Health Monitor: أولي.
- FR-20 Backup and recovery — not built — domain 45 Backup/Restore: مفقود.
- FR-21 Human control and transparency — partly built — domains 18, 37: منفّذ جزئيًا; domain 46 Policy/Compliance: أولي.
- FR-22 Performance — not built — no domain in the matrix evidences latency SLO measurement.
- FR-23 Localization and accessibility — partly built — domain 47 Localization: أولي (RTL).
- FR-24 Platform and legal compliance — partly built — domain 46 Policy/Compliance: أولي.

Summary: FR-01–FR-24: 0 built, 13 partly built, 11 not built.

### Section 2 — user-confirmed product requirements

- Persistent identity, memory, projects, task state — partly built — domains 13, 21: منفّذ جزئيًا.
- Cloud-first hybrid architecture and offline-safe local operation — partly built — domain 31 Cloud Runtime: أولي (Docker); domain 32 Local Runtime: غير موجود.
- Initial Android target, no-Root, Galaxy A30 / Android 11 / 4 GB RAM — not built — domain 27: غير موجود.
- Background-first execution, foreground screen preserved — not built — domain 28: غير موجود.
- Floating bubble, notification shortcut, voice, wake-word invocation — not built — domains 11, 23: مفقود; domain 28: غير موجود.
- One executive core coordinating specialist agents — not built — domain 01: مفقود.
- High autonomy for authorized routine work, with approval for sensitive actions — partly built — domain 17: نواة موجودة; domain 18: منفّذ جزئيًا.
- Automatic, reviewable, editable, exportable, deletable memory with provenance — partly built — domain 13: منفّذ جزئيًا; domain 46: أولي (retention/export/delete).
- Persistent knowledge with sources, confidence, contradiction/freshness handling — not built — domain 14: مفقود.
- Multi-model routing without binding identity to one provider — partly built — domain 34: تجريبي (Mock); domain 33: مفقود.
- Multi-device enrollment, capability discovery, migration, revocation, safe handoff — not built — domains 09, 27: مفقود / غير موجود.
- Skill Foundry and isolated Self-Development Lab — not built — domains 15, 16: مفقود.
- Proactive monitoring of authorized projects/tasks — not built — domain 23: مفقود.
- Business/revenue analysis and resource self-sufficiency — not built — domains 41, 42: مفقود.
- Defensive Cyber Defense, independent Security Auditor, Incident Response Agent, SOC — not built — domains 38, 39: مفقود.
- Authorized physical-world devices in future phases — not built — future phase; domain 30 Desktop Connector: غير موجود.

Summary: section 2: 0 built, 5 partly built, 11 not built.

### Section 4 — non-functional requirements

- Security — partly built — domain 38: مفقود; domain 40 Secrets Vault: أولي (`env://`); domain 46: أولي.
- Privacy — partly built — domain 46: أولي.
- Reliability — partly built — domain 36 Outbox/Inbox: منفّذ جزئيًا; domain 35 Event Bus: أولي.
- Portability — partly built — domain 34: تجريبي (Mock).
- Maintainability — not built — domain 49 Release Management: مفقود (Alembic, CI/CD, Feature Flags). Note: `TRACEABILITY.md` mentions CI evidence for selected checks, but it is not mapped per requirement, so the status stays not built per the named source.
- Observability — partly built — domain 43: أولي (`X-Request-ID`).
- Performance — not built — no domain evidences measurable latency/throughput SLOs.
- Resource efficiency — not built — domain 32: غير موجود.

Summary: section 4: 0 built, 5 partly built, 3 not built.
