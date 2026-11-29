# A30 AI Executive — Architecture Decision Records

- **Status:** Accepted design baseline under delegated project authority
- **Date:** 2026-11-29
- **Scope:** Reversible architecture decisions; deployment-specific values remain open where noted

These decisions establish a coherent implementation baseline. They do not authorize purchases, subscriptions, external account connections, or production deployment. Revisit a decision when evidence, scale, platform constraints, or costs materially change.

## ADR-025 — Start with Docker Compose; preserve a Kubernetes migration path

- **Status:** Accepted
- **Decision:** Use Docker Compose for the first controlled cloud deployment. Keep services containerized, configuration externalized, health-checked, and independently deployable. Move to Kubernetes only when measured scaling, availability, isolation, or operations requirements justify it.
- **Rationale:** Lower operational complexity for the initial system while preserving container portability.
- **Trade-offs:** Compose is not a multi-node orchestration replacement and requires deliberate backup, monitoring, restart, and host recovery practices.
- **Revisit when:** Multi-host scheduling, high availability, autoscaling, or organizational operations exceed the single-host model.

## ADR-026 — Use Temporal for durable long-running workflows

- **Status:** Accepted
- **Decision:** Use Temporal for workflows requiring durable state, timers, retries, pause/resume, and recovery. Keep workflow definitions deterministic and move side effects into activities with idempotency and reconciliation.
- **Rationale:** Durable orchestration is central to multi-step executive tasks and device-disconnected operation.
- **Trade-offs:** Adds a workflow service and operational learning curve. Do not use it for every trivial synchronous request.
- **Revisit when:** Pilot workflows show a materially simpler engine can meet recovery and audit requirements.

## ADR-027 — Use NATS JetStream for internal event distribution

- **Status:** Accepted
- **Decision:** Use NATS JetStream for durable internal event streams, replay, and service decoupling. Use transactional outbox/inbox patterns and idempotent consumers. Treat delivery as at-least-once unless a narrower guarantee is proven for a specific path.
- **Rationale:** Lightweight event transport with persistence and replay suitable for modular services.
- **Trade-offs:** Requires careful stream retention, consumer acknowledgements, deduplication, and monitoring. It is not the business database or workflow engine.
- **Revisit when:** Measured throughput, retention, multi-region, or ecosystem requirements favor another broker.

## ADR-028 — Standardize on OIDC; use Keycloak as the initial self-hosted candidate

- **Status:** Accepted with deployment selection deferred
- **Decision:** Application services use OIDC/OAuth-compatible interfaces. Keycloak is the reference self-hosted implementation for the initial design; a managed provider may replace it without changing application authorization contracts.
- **Rationale:** Avoid vendor-specific identity coupling and preserve portability.
- **Trade-offs:** Self-hosting adds patching, availability, backup, and key-management responsibilities. A managed provider adds vendor and cost dependencies.
- **Revisit when:** Cloud provider, region, operational ownership, MFA needs, and cost are selected.

## ADR-029 — PostgreSQL is the transactional source of truth; object storage holds encrypted blobs/backups

- **Status:** Accepted
- **Decision:** Use PostgreSQL for structured application state and indexes. Use encrypted, versioned S3-compatible object storage for attachments, exports, and backup artifacts. Keep vector search indexes derived and rebuildable.
- **Rationale:** Clear separation between transactional records and binary objects; portable storage interface.
- **Trade-offs:** Backup consistency across database and object references must be designed and restore-tested. Vendor, region, retention, and key custody remain deployment parameters.
- **Revisit when:** Data volume, residency, recovery objectives, or managed database features require a different storage topology.

## ADR-030 — Enforce deny-by-default paid usage and hard financial controls

- **Status:** Accepted
- **Decision:** Paid model usage, subscriptions, purchases, and financial commitments are blocked unless a user-approved budget and provider policy exist. Enforce hard caps, quotas, per-task estimates, alerts, and emergency kill switches.
- **Rationale:** Prevent surprise spending and uncontrolled agent cost escalation.
- **Trade-offs:** Tasks may pause when cost cannot be estimated or limits are reached; this is an intentional safe failure.
- **Revisit when:** The user explicitly configures provider accounts, budget amounts, billing limits, and approval rules.

## ADR-031 — Cloud is the durable control plane; devices are capability-based executors

- **Status:** Accepted
- **Decision:** Cloud services own task scheduling, durable state, policy, audit, and synchronized memory. Devices enroll with unique identities and capability profiles and execute only signed, scoped tasks.
- **Rationale:** Enables device replacement, cross-platform expansion, and execution while the initial phone is offline.
- **Trade-offs:** Requires secure connectivity and reconciliation; local actions are limited by OS policies and device availability.
- **Revisit when:** A platform's capabilities or data-residency requirements require a different execution boundary.

## ADR-032 — Shizuku and VirtualDisplay are optional Android capabilities

- **Status:** Accepted
- **Decision:** Neither Shizuku nor VirtualDisplay is a hard dependency. Use supported Android APIs and background scheduling first; expose optional capabilities only after explicit setup, runtime checks, and device/API validation.
- **Rationale:** Android background limits and OEM differences make universal unattended UI control unreliable.
- **Trade-offs:** Some UI automation tasks may be unavailable or require foreground user interaction.
- **Revisit when:** Device-matrix testing proves a reliable supported path for a specific Android/API/OEM profile.

## ADR-033 — Require approval for high-impact actions; separate planning from execution

- **Status:** Accepted
- **Decision:** Agents may autonomously research, plan, draft, and perform authorized low-risk tasks. External consequential actions, production changes, destructive operations, intrusive security tests, and all financial commitments require action-specific approval immediately before execution.
- **Rationale:** Preserves useful autonomy without giving models unrestricted authority.
- **Trade-offs:** Some workflows pause for approval and cannot be fully unattended.
- **Revisit when:** The user defines a narrowly scoped standing authorization for a specific low-risk operation; R3 financial and high-impact operations remain individually approved.

## ADR-034 — Use a modular monolith/compact service topology first

- **Status:** Accepted
- **Decision:** Preserve logical module boundaries but deploy a small number of processes initially: gateway/API, core application and policy, Temporal workers, agent workers, device gateway, and data infrastructure. Split modules into separate services only when isolation, scaling, or ownership requires it.
- **Rationale:** Avoid premature microservice overhead while retaining clear contracts.
- **Trade-offs:** Requires disciplined module boundaries and tests to avoid tight coupling.
- **Revisit when:** Independent scaling, fault isolation, deployment cadence, or team ownership justifies extraction.

## ADR-035 — Proactive intelligence is recommendation-first and risk-tiered

- **Status:** Accepted
- **Decision:** Proactive outputs are prioritized into critical/immediate, important/near-term, normal/periodic, and informational/dashboard tiers. Default behavior is notify or recommend, not execute. Rate limits, quiet periods, source authorization, and escalation thresholds are configurable.
- **Rationale:** Delivers proactive value without notification spam or unauthorized side effects.
- **Trade-offs:** Exact thresholds and notification channels are tuned during pilot usage.
- **Revisit when:** Measured alert quality, false-positive rates, and user feedback justify new thresholds.

## ADR-036 — Backups must be encrypted, versioned, and restore-tested

- **Status:** Accepted
- **Decision:** Back up PostgreSQL and object data with consistent snapshots, encryption, versioning, separation of backup credentials, and scheduled restore drills. Define RPO/RTO before production.
- **Rationale:** Backup success is not proven until restoration and integrity are verified.
- **Trade-offs:** Retention and multi-region copies have storage and operational costs; those costs must be included in approved budgets.
- **Revisit when:** Deployment region, data classification, legal retention, and recovery objectives are known.

## Deferred operational parameters

These do not block the design baseline but must be configured before production: cloud vendor/region, identity hosting, model provider allowlist, numeric budget and quotas, data residency, backup destination/retention, RPO/RTO, monitoring destination, integration scopes, device inventory, and SOC asset allowlist. Unknown values must fail closed where they affect cost, authorization, privacy, or external side effects.
