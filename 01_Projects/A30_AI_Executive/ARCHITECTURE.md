# A30 AI Executive — System Architecture

- **Status:** Consolidated logical and deployment baseline
- **Architecture style:** Cloud-first hybrid, model-agnostic, modular, capability-based execution
- **Date:** 2026-11-29
- **Implementation status:** P9.3 API/web/Android source exists; API and web are deployed as a live prototype; production acceptance and Android device acceptance remain incomplete

## 1. Architecture goals

1. Preserve one persistent executive identity and owner-controlled governance.
2. Keep identity, policy, task state, memory, and audit independent of any single device or model.
3. Run durable workflows in the cloud while using devices as enrolled execution nodes.
4. Separate planning, authorization, and execution.
5. Isolate agents, tools, and skills with least privilege.
6. Prefer supported APIs and direct execution over UI automation.
7. Verify outcomes and prevent duplicate side effects.
8. Begin with a compact deployment topology and scale only when measured needs justify it.

## 2. System context

The user interacts through the Executive Command Center and Executive Console (voice/text). Requests enter an authenticated API Gateway, resolve identity and project context, pass through policy/risk evaluation, and become durable tasks. The Central Intelligence Core plans the outcome; the Agent Orchestration Engine delegates bounded subtasks; the Model Gateway selects an allowed model; the Execution Router chooses cloud, Android, computer, web, or future physical-world execution. Approval, audit, cost, memory, and verification are cross-cutting controls.

The cloud is authoritative for durable task scheduling, workflow state, policy, audit, synchronized memory, and proactive monitoring. A device caches only the minimum data needed for approved local/offline work.

See [MASTER_ARCHITECTURE.md](MASTER_ARCHITECTURE.md) for the full 25-engine tree.

## 3. Core logical components

| Component | Responsibility | Authority boundary |
|---|---|---|
| Executive Command Center | Main control surface for tasks, projects, agents, approvals, memory, devices, finance, and security | No direct privileged execution |
| Executive Console | Voice/text command and response channel | Requests are authenticated and policy checked |
| API Gateway | Authenticated API entry, validation, rate limits, correlation | Cannot bypass policy |
| Identity & Device Registry | User, agent, service, and device identity; enrollment and revocation | Identity does not imply task permission |
| Permission & Approval Service | RBAC/ABAC, risk, consent, approval, delegation, and financial policy | Final authorization decision |
| Central Intelligence Core | Intent, reasoning, planning, decisions, context, learning, goals | Cannot grant itself permissions |
| Task Orchestrator | Durable workflow state, dependencies, retries, deadlines, pause/resume | Runs approved workflow definitions |
| Agent Runtime / Registry | Isolated specialist agents, manifests, tool allowlists, quotas, lifecycle | Scoped identity and short-lived grants |
| Model Gateway | Provider adapters, model selection, quality, latency, token/cost accounting, fallback | Provider allowlist and data-classification checks |
| Memory & Knowledge | User/project memory, research, provenance, retrieval, retention, export/delete | User-controlled lifecycle and scope |
| Integration Hub | External APIs, connectors, OAuth references, webhooks, normalized actions | Per-connector scopes |
| Execution Router | Selects a capable compliant executor | Cannot exceed device grants |
| Device Agent | Local Android/desktop execution, capability reporting, secure result return | No implicit root or unrestricted accessibility |
| Event Bus | Durable event distribution and replay | Events are not authorization tokens |
| Audit & Observability | Audit, traces, metrics, security alerts, cost telemetry | Agents cannot rewrite audit records |
| Skill Foundry / Development Lab | Build, sandbox, test, evaluate, approve, deploy, revoke, rollback | New capabilities inert until approved |
| Cyber Defense / SOC | Defensive monitoring, authorized tests, incidents, recovery coordination | Explicit asset allowlist |

These are logical responsibilities, not a requirement to deploy every box as a separate service.

## 4. Initial deployment baseline

- Docker Compose for the first controlled deployment.
- A compact modular service topology: gateway/API, core and policy, workflow workers, agent/skill workers, device gateway, and data infrastructure.
- PostgreSQL as transactional source of truth; pgvector as a derived retrieval index.
- Temporal for durable long-running workflows.
- NATS JetStream for internal durable events.
- Encrypted S3-compatible object storage for attachments and backup artifacts.
- OIDC/OAuth-compatible identity; Keycloak is the self-hosted reference implementation, with a managed provider replaceable through the same standards.
- SQLite for encrypted Android local cache/offline queue.
- Redis only as optional ephemeral cache/rate-limit store if measurement justifies it.
- TLS at service boundaries, private internal networking, and secrets held outside Git/images.

Kubernetes is a later option when measured scaling, availability, or operations require it; it is not a first-release dependency.

## 5. Request and execution flow

1. Authenticate the owner and establish request/correlation IDs.
2. Resolve intent, project context, constraints, and target outcome.
3. Persist a task and its dependencies.
4. Classify data and action risk.
5. Build a plan and delegate bounded work to agents.
6. Check permissions and obtain exact approval where required.
7. Select a compliant model and capable executor.
8. Execute with scoped credentials, expiry, and idempotency protection.
9. Verify the actual result with evidence.
10. Persist state, outputs, costs, events, audit, and lessons.
11. Reconcile uncertain external outcomes before retrying.
12. Report success, partial completion, failure, or blocker truthfully.

## 6. Data and memory boundaries

- PostgreSQL is authoritative for structured application state.
- Temporal is authoritative for workflow execution history/state.
- NATS JetStream is transport/replay, not the business database.
- Object storage holds encrypted binary artifacts and snapshots.
- Device storage holds encrypted cache and bounded offline work only.
- Vector indexes are derived and rebuildable.

Memory is divided into working, short-term, long-term, episodic, semantic, and procedural stores. Each item carries owner/scope, classification, provenance, confidence, fact/inference status, timestamps, retention, and lifecycle. Retrieval enforces scope and classification before semantic ranking.

See [DATA_AND_API_CONTRACTS.md](DATA_AND_API_CONTRACTS.md).

## 7. Device and background execution

Every device enrolls with a unique identity and signed capability profile. The Execution Router considers capability, policy, availability, cost, latency, and task risk.

The Android companion:
- is a native Kotlin/Jetpack Compose application;
- uses supported Android scheduling and foreground-service patterns where appropriate;
- supports local work and encrypted offline queue/reconciliation;
- reports permissions/capabilities and rejects expired/revoked task envelopes;
- uses Accessibility only when explicitly enabled and required;
- treats Shizuku and VirtualDisplay as optional capability modules;
- never assumes unrestricted background control of arbitrary apps.

Android 11 and OEM battery/background rules can stop or restrict work. Cloud workflows remain durable when the phone is unavailable. Future Windows, Linux, macOS, and iOS adapters must pass platform-specific conformance tests before support is claimed.

## 8. Resilience and side-effect safety

- Persist workflow state and outbox records atomically where needed.
- Use idempotency keys and deduplicating consumers.
- Use bounded retries with backoff and circuit breakers.
- Distinguish not-started, in-progress, succeeded, failed, and outcome-unknown.
- Pause when an external effect cannot be reconciled safely.
- Protect backups with encryption, versioning, separate credentials, and restore drills.
- Keep production and skill-development environments isolated.

## 9. External technical references

Checked 2026-11-29; revalidate before implementation:
- [Android background execution limits](https://developer.android.com/about/versions/oreo/background)
- [Shizuku setup guide](https://shizuku.rikka.app/guide/setup/)
- [Android VirtualDisplay API](https://developer.android.com/reference/android/hardware/display/VirtualDisplay)
- [Docker Compose production guidance](https://docs.docker.com/compose/how-tos/production/)
- [Temporal production deployment](https://docs.temporal.io/production-deployment)
- [NATS JetStream concepts](https://docs.nats.io/nats-concepts/jetstream)
- [Keycloak documentation](https://www.keycloak.org/documentation)
- [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)
- [OWASP MASVS](https://mas.owasp.org/MASVS/)

## Review notes (2026-12-05)

- Internal references verified live 2026-12-05 (HTTP 200 from raw.githubusercontent.com, branch main, base commit 68c3855): `MASTER_ARCHITECTURE.md` (contains "25 engines", matching section 2 "full 25-engine tree") and `DATA_AND_API_CONTRACTS.md`.
- External references in section 9 verified live 2026-12-05 (all HTTP 200 after redirects): Android background execution limits, Shizuku setup guide, Android VirtualDisplay API, Docker Compose production guidance, Temporal production deployment, NATS JetStream concepts, Keycloak documentation, OWASP ASVS, OWASP MASVS.
- No typos found on a full read; no content was changed.
- `arCopy.test.ts` was read first per the task instructions; this file contains no Arabic copy, so no Arabic wording decision arose.
- Left unchanged, unverified: the "P9.3" implementation-status label in the header — no checked source in the referenced files confirms that label; it is not a typo, so it is left as-is for the owner/lead.
