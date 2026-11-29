# A30 AI Executive — System Architecture

- **Status:** Design baseline
- **Architecture style:** Cloud-first hybrid, modular services, capability-based device execution
- **Date:** 2026-11-29
- **Scope:** Logical and deployment architecture; no implementation is included

## 1. Architectural goals

1. Keep identity, policy, task state, and durable memory independent of any single device or model.
2. Make cloud orchestration persistent across device disconnection, app closure, and device replacement.
3. Isolate agents and tools so a compromised or misbehaving component cannot inherit unrestricted executive authority.
4. Make every consequential action attributable, policy-checked, idempotent where possible, and auditable.
5. Start with a deployable small footprint and allow scale-out without requiring a redesign.

## 2. System context

The user interacts through an Executive Command Center (web interface initially; Android companion thereafter). Requests enter an authenticated API Gateway, pass through identity and policy checks, and become durable tasks. The Orchestrator coordinates workflow state and delegates bounded work to agents. The Model Gateway selects a provider/model based on task capability, policy, quality, latency, data classification, and budget. Agents use approved tools through the Integration Hub or route execution to enrolled devices through the Execution Router. Results, approvals, events, and audit records return to the command center.

The cloud is authoritative for durable task state, schedules, policy, audit, and synchronized memory. A device may cache only the minimum data required for its approved local work.

## 3. Logical components

| Component | Responsibility | Authority boundary |
|---|---|---|
| Executive Command Center | Chat/command UI, task views, approvals, device status, memory controls | No direct privileged execution |
| API Gateway / BFF | Authenticated API entry, validation, rate limits, request correlation | No policy bypass |
| Identity & Device Registry | User identity, sessions, device enrollment, keys, revocation, capability profiles | Issues identity; does not grant task permissions by itself |
| Policy & Approval Service | RBAC/ABAC, risk classification, consent, approval lifecycle, spending rules | Final authorization decision for sensitive actions |
| Task Orchestrator | Durable workflow state, retries, deadlines, compensation, task handoffs | Executes only approved workflow definitions |
| Agent Runtime / Registry | Isolated specialist agents, manifests, tool allowlists, quotas, lifecycle | Each agent receives a scoped identity and short-lived grants |
| Model Gateway | Provider adapters, model selection, structured I/O, token/cost accounting, fallback | Providers receive only task-minimized context |
| Memory & Knowledge Service | User memory, project knowledge, retrieval, provenance, retention, export/delete | User-controlled access and lifecycle |
| Integration Hub | External APIs/connectors, OAuth token references, webhooks, normalized actions | Per-integration scopes; no shared unrestricted credentials |
| Execution Router | Selects cloud worker or device based on declared capabilities and policy | Cannot exceed enrolled device grants |
| Device Agent | Local Android/desktop execution, local capability reporting, secure result return | Sandboxed; no implicit root or unrestricted accessibility |
| Event Bus | Durable event distribution and replay for internal services | Events are not authorization tokens |
| Audit & Observability | Append-oriented audit trail, traces, metrics, security alerts, cost telemetry | Audit records cannot be rewritten by agents |
| Skill Foundry | Draft, package, sandbox, evaluate, sign, approve, publish, revoke skills | New skills are inert until approval and policy publication |
| Cyber Defense / SOC Agent | Defensive monitoring, detection, asset inventory, authorized testing coordination | Strict asset allowlist; production changes and external tests require approval |

These are logical responsibilities, not a requirement to deploy every component as a separate service. The first release should combine components where practical while preserving clear module boundaries.

## 4. Recommended deployment baseline

### Initial topology

- One managed or self-hosted container environment using Docker Compose for the first controlled deployment.
- PostgreSQL as the primary transactional store for users, devices, task metadata, approvals, configuration, and audit indexes.
- Temporal as the durable workflow engine for long-running tasks, retries, timers, and recovery.
- NATS JetStream for asynchronous domain events and service decoupling.
- S3-compatible object storage for encrypted attachments, exports, and backup artifacts.
- Keycloak or a compatible OIDC identity provider; the application must depend on OIDC/OAuth standards rather than Keycloak-specific APIs.
- Separate worker processes for agent execution and untrusted skill sandboxes.
- TLS at all service boundaries; private network paths for internal services; public exposure limited to the gateway and explicitly required endpoints.

Compose is the initial operational choice, not a claim that a single host is sufficient for every production load. A Kubernetes migration is justified only when measured availability, scaling, isolation, or deployment needs exceed the Compose operating model.

### Logical flow

1. User submits a request through the Command Center.
2. Gateway authenticates the session and creates a correlation ID.
3. Policy service classifies the request and decides whether it can run, needs approval, or must be rejected.
4. Orchestrator persists a workflow and dispatches bounded agent work.
5. Model Gateway selects an allowed model and records provider, model, token usage, latency, and estimated/actual cost.
6. Agent requests tools through Integration Hub or device work through Execution Router.
7. Policy is checked again immediately before each consequential side effect; approval is bound to the exact action parameters and expires.
8. Results and events are persisted; audit records are appended; the UI receives status updates.
9. On failure, workflow retries only safe/idempotent operations, reconciles uncertain side effects, or pauses for human intervention.

## 5. Data architecture

### System-of-record boundaries

- PostgreSQL: authoritative structured state and transactional records.
- Temporal: authoritative workflow execution history/state for workflow lifecycles.
- NATS JetStream: durable event transport, not the sole source of business truth.
- Object storage: encrypted binary objects and snapshots, referenced by immutable IDs and checksums.
- Device storage: encrypted local cache and queued execution envelopes only; it is not the authoritative task ledger.

Use transactional outbox/inbox patterns when database changes must reliably emit events. Consumers must be idempotent. Event delivery is treated as at-least-once unless a specific transport guarantee proves otherwise.

### Memory model

Memory records carry owner, scope, classification, source/provenance, created/updated timestamps, retention, and lifecycle status. Separate:
- User-approved durable facts/preferences.
- Project-specific context.
- Task/session context with expiry.
- Retrieved external content, always marked untrusted.
- Derived summaries with links to source records.

Memory must support inspect, edit, export, delete, retention policies, and correction of stale facts. Retrieval must enforce ownership and classification filters before semantic similarity ranking. A vector index is a derived search aid, never the canonical source of truth.

## 6. Agent and model contracts

Every agent manifest declares: stable agent ID/version, purpose, input/output schema, data classification, allowed tools, allowed destinations, resource quotas, timeout, retry policy, human-approval requirements, and owner. Agents do not receive ambient credentials. Tool access is granted through short-lived, task-scoped capabilities.

The Model Gateway provides provider-neutral request/response contracts and adapters. Model choice is policy-driven and observable. Provider fallback is allowed only when the fallback model meets the same data-handling, quality, region, and budget constraints. Sensitive context must not be sent to a provider merely because it is available.

## 7. Device and execution architecture

Each device enrolls with a unique identity and a signed capability profile (OS/version, supported actions, available resources, connectivity, security posture, and permitted local APIs). The Execution Router chooses a target using capability matching, policy, availability, user preference, and task risk.

The Android companion:
- Maintains a secure device identity and revocable session.
- Receives signed, expiring, narrowly scoped execution envelopes.
- Reports capability/health and task acknowledgements.
- Runs supported work locally and returns signed results.
- Stores only encrypted minimal offline queue/cache data.
- Reconciles queued work after reconnect and rejects expired or revoked instructions.

Shizuku is an optional elevated bridge requiring explicit local setup and revalidation. It must not be assumed available after reboot or on every Android build. VirtualDisplay is an optional UI automation capability only after device/API-specific proof; it is not a general background-control guarantee. Use supported Android APIs, foreground services, WorkManager/jobs, and push wakeups as appropriate. Respect Android background execution limits and user-visible permission requirements.

Future platform adapters (iOS, Windows, Linux, macOS, cloud workers) implement the same device-agent contract with platform-specific capability declarations. Platform policy and OS restrictions remain authoritative.

## 8. Communication patterns

- Synchronous HTTPS APIs for interactive commands, approvals, status reads, and short requests.
- Durable workflow orchestration for long-running business processes.
- NATS JetStream for internal asynchronous events and replay.
- WebSocket or server-sent events for UI status streaming, with polling fallback.
- Signed device messages over an authenticated outbound channel; avoid exposing device control ports publicly.

Every request/event carries correlation ID, actor, tenant/user scope, task ID where relevant, schema version, timestamp, and idempotency key where side effects are possible.

## 9. Resilience and failure semantics

- **Transaction safety:** commit state and outbox records atomically; use idempotency keys for external writes.
- **Agent isolation:** enforce process/container boundaries, resource limits, network egress policy, and tool allowlists.
- **Memory integrity:** validate schema, provenance, access scope, and deletion propagation.
- **Service resilience:** health checks, bounded retries with jitter, circuit breakers, queue limits, and graceful degradation.
- **Execution reconciliation:** distinguish not-started, in-progress, succeeded, failed, and outcome-unknown; never blindly repeat an uncertain payment, message, or production change.
- Pause workflows when an external side effect cannot be safely reconciled.
- Backups must be encrypted, versioned, separated from primary credentials, and restore-tested.

## 10. Scale and migration path

Start modular, not microservice-maximal. Keep stable interfaces and deploy the API, orchestrator workers, agent workers, and device gateway as separate processes only when operationally useful. Move from Compose to Kubernetes only with measured justification. Database read replicas, worker pools, queue partitioning, and regional deployment are later scaling options, not initial requirements.

## 11. External references

Checked for this design baseline on 2026-11-29; revalidate before implementation:
- [Android background execution limits](https://developer.android.com/about/versions/oreo/background)
- [Android Shizuku user guide](https://shizuku.rikka.app/guide/setup/)
- [Android VirtualDisplay API](https://developer.android.com/reference/android/hardware/display/VirtualDisplay)
- [Docker Compose production guidance](https://docs.docker.com/compose/how-tos/production/)
- [Temporal production deployment](https://docs.temporal.io/production-deployment)
- [NATS JetStream concepts](https://docs.nats.io/nats-concepts/jetstream)
- [Keycloak documentation](https://www.keycloak.org/documentation)
- [OWASP MASVS](https://mas.owasp.org/MASVS/)
- [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)
