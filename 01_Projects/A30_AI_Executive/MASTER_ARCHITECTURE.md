# A30 AI Executive — Master Architecture Tree

> **Canonical architecture is [ARCHITECTURE.md](ARCHITECTURE.md)** (newer, includes the deployment baseline). This file is the detailed 25-engine tree that ARCHITECTURE.md refers to. If the two disagree, ARCHITECTURE.md wins.

- **Status:** Consolidated logical architecture
- **Architecture:** Cloud-first hybrid, model-agnostic, device-independent
- **Date:** 2026-11-29

## 1. Architecture principles

1. One persistent executive identity and one authoritative policy plane.
2. Cloud services own durable orchestration, goals, synchronized memory, audit, and long-running work.
3. Devices are enrolled capability-based executors, not independent authorities.
4. Planning, authorization, and execution are separate responsibilities.
5. Specialist agents and skills are isolated and least-privileged.
6. Prefer direct, supported interfaces over UI automation.
7. Verify outcomes; never equate “command sent” with “task succeeded”.
8. Every consequential side effect is auditable and protected against duplicate execution.
9. Start with a compact deployment topology and preserve module boundaries.
10. All capabilities are constrained by actual OS, provider, API, and legal limits.

## 2. Top-level logical system

```text
A30 EXECUTIVE COMMAND CENTER
└── Executive Console (voice / text / quick invocation)
    └── API Gateway + Identity
        ├── Central Intelligence Core
        ├── Agent Orchestration Engine
        ├── Task Lifecycle Manager
        ├── Permission & Governance Engine
        ├── Model Intelligence & Model Gateway
        ├── Memory & Knowledge Core
        ├── Execution & Device Engine
        ├── API & Integration Intelligence
        ├── Communication & Digital Interaction
        ├── Project / Business / Financial Intelligence
        ├── Cybersecurity / SOC
        ├── Monitoring / Reliability / Recovery
        └── Audit, Privacy, Legal and Human-Control Services

Execution targets:
  A30 Cloud Workers | Android Executor | Computer Executor
  Web Executor | Authorized Physical-World Adapters (future)
```

The boxes are logical responsibilities. They do not imply one microservice or server per box.

## 3. The 25 engines

| # | Engine | Core responsibility |
|---|---|---|
| 01 | Central Intelligence Core | Understand intent, reason, plan, decide, maintain context, learn, manage goals, and monitor its own work |
| 02 | Agent Orchestration Engine | Register, create, assign, supervise, coordinate, evaluate, isolate, and retire specialist agents |
| 03 | Task Lifecycle Manager | Persist tasks, dependencies, schedules, deadlines, retries, cancellation, pause/resume, recovery, and reconciliation |
| 04 | A30 Execution Engine | Route tasks to the safest capable executor and verify actual outcomes |
| 05 | Permission & Governance Engine | Identity, policy, risk, approvals, scoped delegation, audit, and emergency stop |
| 06 | Memory & Knowledge Core | Unified working, short-term, long-term, episodic, semantic, and procedural memory |
| 07 | Knowledge Research & Intelligence | Discover sources, retrieve, compare, verify, cite, detect contradictions, and refresh stale knowledge |
| 08 | Proactive Intelligence & Autonomous Operations | Monitor authorized work, discover issues/opportunities, maintain goals, recommend and perform safe delegated actions |
| 09 | Model Intelligence & Model Gateway | Provider-neutral model registry, routing, evaluation, fallback, cost, performance, context, and data policy |
| 10 | AI Evaluation & Quality Assurance | Test cases, accuracy, hallucination checks, instruction compliance, agent evaluation, regression, benchmarks, and quality reports |
| 11 | API & Integration Intelligence | Discover services, manage connectors, map schemas, authenticate, test compatibility, process webhooks, monitor and recover integrations |
| 12 | Communication & Digital Interaction | Channels, messages, conversations, contacts, relationships, trust, response drafting, approval, scheduling, and communication audit |
| 13 | Digital Identity & Reputation | Persistent A30 identity, approved profiles/accounts, disclosure, ownership, reputation signals, and continuity across devices/models |
| 14 | Project & Business Intelligence | Project portfolio, opportunity discovery, market research, scoring, business lifecycle, delivery, and project performance |
| 15 | Financial Intelligence & Resource Governance | Cost accounting, budgets, resource forecasts, quotas, financial approvals, revenue/cost reporting, and spending controls |
| 16 | Monitoring, Observability & Reliability | Health, metrics, logs, traces, dependency maps, capacity, SLOs, incidents, and reliability reporting |
| 17 | Cybersecurity / A30 Cyber Defense | Defensive threat intelligence, attack-surface inventory, vulnerability management, detection, endpoint/network/cloud controls, DLP, and incident response |
| 18 | Privacy, Data Governance & Digital Rights | Classification, consent, purpose limitation, data lifecycle, retention, access governance, user rights, and lineage |
| 19 | File, Document & Digital Asset Intelligence | File discovery, parsing, OCR, metadata, versioning, indexing, conversion, storage, and access checks |
| 20 | User Experience & Human Interaction | Command Center, Console, approvals, notifications, settings, accessibility, localization, and RTL |
| 21 | Scheduling, Calendar & Time Intelligence | Time zones, calendar operations, recurrence, reminders, scheduling windows, and deadline awareness |
| 22 | Operations & Maintenance Engineering | Deployment, upgrades, dependency management, health checks, safe recovery, backup, runbooks, and rollback |
| 23 | Legal, Compliance & Platform Policy | Platform terms, permissions, licensing, privacy obligations, disclosure, jurisdiction, and operational constraints |
| 24 | Knowledge-to-Action & Decision Governance | Convert verified knowledge into proposals, evidence-backed options, approved decisions, and traceable implementation |
| 25 | Human Control & Transparency | Owner visibility, consent, explanations, activity history, pause/cancel, review, export, deletion, and emergency controls |

### Engine status pages

Per-engine status is tracked in [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) (checked 2026-12-05; 5 engines have no code — 10, 13, 21, 23, 24 — and 7 are partial — 07, 08, 11, 14, 18, 19, 25 — per `MASTER_PLAN_FULL_VERSION.md` section 9). Where a separate status page exists for an engine's capability, it is linked as well. Every link below was verified to exist at base commit 39aaf91. Per-engine gap pages for the engines with no code or partial coverage are being added in batch 10 (tasks 351-362) and do not exist at this commit yet; this table will link them once they are merged.

| # | Engine | Status page(s) |
|---|---|---|
| 01 | Central Intelligence Core | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 02 | Agent Orchestration Engine | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md), [SKILL_EXECUTION_STATUS.md](Implementation/AI-Platform/docs/status/SKILL_EXECUTION_STATUS.md) |
| 03 | Task Lifecycle Manager | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 04 | A30 Execution Engine | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 05 | Permission & Governance Engine | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md), [MFA_STATUS.md](Implementation/AI-Platform/docs/status/MFA_STATUS.md) |
| 06 | Memory & Knowledge Core | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 07 | Knowledge Research & Intelligence | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 08 | Proactive Intelligence & Autonomous Operations | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 09 | Model Intelligence & Model Gateway | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 10 | AI Evaluation & Quality Assurance | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 11 | API & Integration Intelligence | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 12 | Communication & Digital Interaction | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md), [VOICE_AND_SPEECH_STATUS.md](Implementation/AI-Platform/docs/status/VOICE_AND_SPEECH_STATUS.md) |
| 13 | Digital Identity & Reputation | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 14 | Project & Business Intelligence | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 15 | Financial Intelligence & Resource Governance | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 16 | Monitoring, Observability & Reliability | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md), [MONITORS_STATUS.md](Implementation/AI-Platform/docs/status/MONITORS_STATUS.md) |
| 17 | Cybersecurity / A30 Cyber Defense | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 18 | Privacy, Data Governance & Digital Rights | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md), [ACCOUNT_DELETION_STATUS.md](Implementation/AI-Platform/docs/status/ACCOUNT_DELETION_STATUS.md) |
| 19 | File, Document & Digital Asset Intelligence | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 20 | User Experience & Human Interaction | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 21 | Scheduling, Calendar & Time Intelligence | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 22 | Operations & Maintenance Engineering | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 23 | Legal, Compliance & Platform Policy | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 24 | Knowledge-to-Action & Decision Governance | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md) |
| 25 | Human Control & Transparency | [ENGINES_STATUS.md](Implementation/AI-Platform/docs/status/ENGINES_STATUS.md), [ACCOUNT_DELETION_STATUS.md](Implementation/AI-Platform/docs/status/ACCOUNT_DELETION_STATUS.md) |

## 4. Central Intelligence Core internals

- Intent Engine — interpret the requested outcome and retrieve applicable constraints.
- Reasoning Engine — analyze, compare, test assumptions, and distinguish facts from uncertainty.
- Planning Engine — decompose outcomes into tasks, dependencies, and acceptance conditions.
- Decision Engine — rank allowed options by goal fit, quality, cost, time, risk, and reversibility.
- Context Engine — retrieve relevant user/project memory and current task state.
- Learning Engine — learn from verified outcomes and corrections; propose improvements.
- Goal Manager — track top-level goals and subordinate plans without changing protected goals.
- Self-Monitoring — detect loops, contradictions, missing inputs, degraded quality, and resource anomalies.

The Core proposes and plans. It does not grant itself execution permissions.

## 5. Shared cross-cutting safety layers

These controls apply across all engines:

1. **Transaction Safety Layer:** transactional outbox/inbox, idempotency keys, deduplication, and side-effect boundaries.
2. **Agent Isolation & Trust Boundary:** distinct identities, restricted tools, filesystem/network boundaries, quotas, and untrusted-input handling.
3. **Memory Integrity Guard:** provenance, classification, versioning, conflict detection, deletion propagation, and poisoning defenses.
4. **Service Resilience Manager:** health checks, bounded retries, circuit breakers, queue limits, graceful degradation, and recovery.
5. **Execution Reconciliation:** reconcile uncertain external outcomes before retrying; never blindly repeat payments, messages, publishing, or production changes.
6. **Privacy Gateway:** classify and minimize data before model/provider or connector transfer.
7. **Cost Guard:** estimate, meter, cap, and block paid operations when authorization or budget is absent.
8. **Human Control Plane:** approval, pause, cancel, review, audit, and emergency stop.

## 6. Execution targets and device independence

### A30 Cloud Brain
Durable task scheduling, model routing, agent coordination, memory synchronization, goals, audit, proactive monitoring, security monitoring, and heavy compute.

### Android Executor
Initial profile: Galaxy A30 / Android 11 / 4 GB RAM / no Root. It handles local supported actions, device state, user interaction, and offline-safe work. It must declare capabilities and platform restrictions.

### Computer Executor
Future Windows, Linux, and macOS nodes for development, large files, desktop applications, and compute-intensive tasks. Each node is separately enrolled and revocable.

### Web Executor
Browser-based tasks through authorized sessions, scoped connectors, and approved automation. It must not bypass authentication, platform controls, or human verification.

### Physical World Interface
Future adapters for authorized smart-home devices, sensors, network equipment, and robots. Safety-critical actions require separate policy and approval controls.

### iOS
Future integration only where Apple's platform permissions and policies permit the requested capability. Do not promise unrestricted background control.

Each device exposes a signed capability profile: platform/version, supported actions, available resources, connectivity, permission state, and security posture. The Execution Router dispatches only tasks compatible with that profile.

## 7. Task execution lifecycle

1. Receive request and authenticate the owner.
2. Resolve intent, project context, constraints, and desired outcome.
3. Create a durable task ID and persist the initial state.
4. Decompose the task and assign agents/tools.
5. Classify data and action risk.
6. Obtain action-specific approval if required.
7. Select the best compliant model and executor.
8. Execute with scoped credentials and idempotency protection.
9. Verify the actual result using evidence.
10. Persist outputs, events, audit, cost, and lessons.
11. Reconcile any uncertain side effects before retrying.
12. Report completion, partial completion, or blocker accurately.

## 8. Deployment topology baseline

Initial deployment should be a compact modular service topology:
- API gateway and user interface backend.
- Core application, policy, approvals, identity integration.
- Durable workflow service and workers.
- Isolated agent/skill workers.
- Device gateway.
- PostgreSQL, event broker, object storage, and monitoring.

Docker Compose is the initial single-environment deployment choice. Kubernetes is a later scaling/availability option, not a prerequisite. Logical module boundaries remain stable if services are later extracted.

## 9. Communication and data planes

- HTTPS REST APIs for interactive requests and administrative operations.
- Durable workflow orchestration for long-running processes.
- NATS JetStream for asynchronous internal events.
- WebSocket or Server-Sent Events for live task status, with polling fallback.
- Signed, expiring device task envelopes over authenticated outbound connections.
- Transactional outbox/inbox and idempotent consumers for event-driven side effects.

## 10. Architecture completion statement

The logical system architecture is consolidated. Deployment-specific values (cloud vendor/region, provider accounts, actual budget, device inventory, integration inventory, legal jurisdiction, retention and recovery objectives) remain configuration inputs. They do not justify inventing credentials or incurring costs.

## Review notes (2026-12-05)

Docs-only review (batch 5, task 91). No content above was rewritten; the
findings below are the review result. Base commit 68c3855; the live file
fetched from main is byte-identical to the file at 68c3855 (SHA-256
41c8ece230a6b4cdf7031b8b34cf822af2078ca22c0d40502fd73c1d7e14fb14, both
copies). `arCopy.test.ts` was read first; this file has no Arabic copy, so
no Arabic wording decision arose.

### Typos
- None found. Checked the full text against common misspellings
  (separate/occurred/receive/environment and similar) and read every
  section; spelling is consistent American English throughout.

### Broken references
- None found. The file's only link, `[ARCHITECTURE.md](ARCHITECTURE.md)`
  in the header note, resolves: `ARCHITECTURE.md` in the same directory
  returns HTTP 200 from raw.githubusercontent.com on main. That file in
  turn links back to `MASTER_ARCHITECTURE.md`. No other links, and no
  internal cross-reference points at a missing section (sections 1-10
  are all present).

### Engines named that have no code
Checked against the live repo tree on main
(`Implementation/AI-Platform/`, via the GitHub API tree listing) and by
fetching the named evidence files (HTTP 200). "No code" means no dedicated
module for the engine as named; supporting fragments, where they exist,
are named. The pinned-tree API call for 68c3855 returned HTTP 403
(rate-limited), so the tree check used current main; the reviewed file
itself is byte-identical at 68c3855, and the cited modules predate this
review. Engines not listed here have at least one supporting code module
(e.g. 01 planner/intent, 02 agent_registry, 03 task routes/worker queue,
05 roles/tiers/approvals, 06 memory services, 09 providers router/llm,
12 mail/contacts/conversations, 15 budget/cost, 16 observability/monitors,
17 soc_agent/rules, 20 the web app, 25 approvals/audit/export).

- **10 AI Evaluation & Quality Assurance** — no code. No evaluation,
  benchmark, or hallucination-check module exists: tree search for
  `benchmark` and `hallucination` returns nothing, and `eval` matches
  only the memory-retrieval filter. Test files exist, but no engine code
  runs accuracy, hallucination, regression, or benchmark checks.
- **13 Digital Identity & Reputation** — no code as named. Tree search
  for `reputation` returns nothing. Identity exists only as auth
  plumbing (Google sign-in, sessions, tiers); there is no module for
  persistent identity profiles, disclosure, ownership, or reputation
  signals.
- **21 Scheduling, Calendar & Time Intelligence** — no code as named.
  Tree search for `schedul` returns nothing; `calendar` matches only
  `apps/api/app/services/calendar_readonly.py` (verified HTTP 200) plus
  the `CALENDAR_READONLY_SPIKE.md` doc and its test. No scheduling,
  recurrence, reminder, or deadline-awareness engine exists; calendar
  access is a read-only spike.
- **23 Legal, Compliance & Platform Policy** — no code as named. Tree
  search for `legal` matches only `tests/unit/test_web_legal_pages.py`
  (a test for static legal pages). No policy/compliance engine code
  exists; platform terms and privacy obligations live only as web pages
  and docs.
- **24 Knowledge-to-Action & Decision Governance** — no dedicated code.
  No module converts verified knowledge into proposals/options/decisions;
  the nearest fragments are `plan_gate`, `task_review`, and the approvals
  flow, which cover approval gating, not knowledge-to-decision tracing.

### Partial coverage (named capability, only part implemented)
- **14 Project & Business Intelligence** — project portfolio code exists
  (projects screens/API), but the business half has no code: tree search
  for `opportunity` and `market` returns nothing, so opportunity
  discovery, market research, and scoring are unimplemented.
- **19 File, Document & Digital Asset Intelligence** — document
  handling exists (worker documents, reindex, attachments), but tree
  search for `ocr` returns nothing, so the claimed OCR capability has
  no code.

### Naming drift (not changed; owner/lead decision)
- Section 2 calls the box "Execution & Device Engine" and the execution
  targets "A30 Cloud Workers", while section 3 #04 names it "A30
  Execution Engine", section 6 heads the cloud target "A30 Cloud Brain",
  and section 6 / ARCHITECTURE.md call the dispatcher the "Execution
  Router". One name per concept would remove the drift.
- Section 2 lists 13 boxes, not all 25 engines: engines 07, 08, 10, 13,
  19, 20, 21, 22, and 24 have no box in the top-level diagram, and the
  single box "Project / Business / Financial Intelligence" covers two
  tabled engines (#14 and #15).

### Batch 10, task 363 (2026-12-05)
- Added the "Engine status pages" table after the section 3 engine list
  (branch `muse/p10-engine-links`, base 39aaf91). Every link in it was
  verified by curl fetch at 39aaf91 (HTTP 200). No existing text was
  changed. The per-engine gap pages from batch 10 tasks 351-362 do not
  exist at this base yet, so the table links the shared
  `ENGINES_STATUS.md` for every engine plus the separate status pages
  that do exist; it will need a follow-up to link the gap pages once
  they are merged. The extra page-to-engine mappings (skill execution
  to 02, MFA to 05, voice to 12, account deletion to 18 and 25,
  monitors to 16) are the reviewer's mapping from each page's content
  to the engine remits, except monitors to 16, which
  `ENGINES_STATUS.md` itself cross-references; the lead may reassign
  them. This file has no Arabic copy, so no Arabic wording decision
  arose.
