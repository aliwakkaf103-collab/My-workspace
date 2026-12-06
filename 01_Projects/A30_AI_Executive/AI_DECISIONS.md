# A30 decision log — decision, why, what was rejected, dated

Running log. Newest at the bottom. One entry per decision: what, why, what was rejected and why. Never edit history; reverse a decision by adding a new entry. The 30 user-confirmed product decisions (U-001..U-030) and the delegated ADRs are in the reference register below (merged from the former `DECISIONS.md`) — caution: those were recovered from a ChatGPT export and several were ChatGPT proposals the owner answered "yes" to; his chat messages remain the final authority where they differ.

## Reference register: user-confirmed decisions and ADRs (merged from DECISIONS.md on 2026-12-02)

Original header: "A30 AI Executive: Decision Register and Architecture Decision Records", dated 2026-11-29. Content below is unchanged except heading levels.

- **Status:** Consolidated under the user's delegated engineering authority
- **Date:** 2026-11-29

This register distinguishes historical user-confirmed product decisions from engineering choices made under the user's current explicit delegation. Delegation authorizes selecting and documenting a technical baseline; it does not authorize purchases, subscriptions, production account connections, or external commitments.

### 1. User-confirmed product decisions

The decisions below were explicitly selected or accepted in the recovered A30 project conversations. See [PROJECT_HISTORY.md](PROJECT_HISTORY.md) for provenance.

| ID | Decision | Operative interpretation |
|---|---|---|
| U-001 | A30 AI Executive | Persistent executive AI system, not merely a chatbot |
| U-002 | Initial device profile | Galaxy A30, Android 11, 4 GB RAM, no Root |
| U-003 | Hybrid intelligence | Cloud-first heavy reasoning plus local execution and offline-safe capability |
| U-004 | All invocation methods | Floating bubble, notification shortcut, voice, wake word when feasible |
| U-005 | Background-first execution | Preserve foreground screen; prefer direct APIs before UI automation |
| U-006 | Shizuku + virtual execution | Combine available methods and route automatically; test compatibility |
| U-007 | High autonomy | Execute routine delegated tasks; seek approval for important/sensitive actions |
| U-008 | Combined communication policy | Clear ordinary commands may send directly; preview when requested/ambiguous/sensitive; contact trust settings apply |
| U-009 | Automatic user-controlled memory | Learn/save useful context; user can inspect, edit, and delete |
| U-010 | Executive core + specialists | One central coordinator with bounded specialist agents |
| U-011 | Proactive operation | Monitor authorized work, detect issues/opportunities, and perform safe delegated actions |
| U-012 | Continuous monitoring | Configurable, useful alerts, no unnecessary notification noise |
| U-013 | Broad practical permissions | Use available lawful/platform capabilities; protected actions require approval |
| U-014 | File and project management | Manage authorized files/projects; protect important deletion/overwrite |
| U-015 | Internet and integrations | Use external services within authorized scopes; paid/data-sensitive actions need approval |
| U-016 | 24/7 operation | Durable cloud workflows continue independently; Android background remains platform-limited |
| U-017 | Encrypted automatic backup | Versioned, verified, restorable backups; never replace good copies with corrupt ones |
| U-018 | Multi-device continuity | Add/replace/revoke phones, tablets, computers, and cloud nodes without losing identity/memory |
| U-019 | Persistent digital identity | Identity survives model/device replacement; no human impersonation |
| U-020 | Long-term goals | Self-directed subordinate goals within owner-defined top-level goals and governance |
| U-021 | Resource and financial intelligence | Discover needs, forecast resources, compare alternatives; no spending without approval |
| U-022 | Proactive digital relationships | Discover and manage collaboration opportunities with AI disclosure and platform compliance |
| U-023 | Dynamic agent team | Create, evaluate, stop, and isolate subordinate agents under scoped permissions |
| U-024 | Self-Development Lab | Experiment in isolation; production promotion requires review/approval and rollback |
| U-025 | Model-agnostic operation | Route among multiple providers/models; preserve A30 identity and memory |
| U-026 | Persistent Knowledge Core | Source-backed knowledge, freshness, contradiction checks, fact/inference distinction |
| U-027 | Physical-world extensibility | Future authorized smart-home, sensor, computer, network, and robot adapters |
| U-028 | Defensive security team | Continuous Cyber Defense, independent Security Auditor, Incident Response Agent, and SOC |
| U-029 | Unified Command Center | One main control surface for the whole system |
| U-030 | Device-independent future | Architecture must scale beyond the current A30 phone |

### 2. Delegated engineering decisions

The historical conversations compared these technologies but did not record the user's explicit selection. The user has since delegated technical choices. The following choices are therefore **assistant engineering decisions made under current delegation**, not historical user selections.

#### ADR-025 — Docker Compose first; Kubernetes only when justified
- **Status:** Accepted under delegation.
- **Decision:** Start with Docker Compose for the first controlled deployment; keep modules containerized and boundaries explicit. Move to Kubernetes only when measured multi-node availability, scaling, or operational requirements justify it.
- **Reason:** Minimize initial operations burden without sacrificing portability.
- **Revisit:** When the workload or availability target exceeds the Compose operating model.

#### ADR-026 — Temporal for durable workflows
- **Status:** Accepted under delegation.
- **Decision:** Use Temporal for long-running workflows, timers, retries, pause/resume, and recovery. Keep side effects in activities with idempotency and reconciliation.
- **Reason:** Durable task execution is a core requirement; a custom workflow engine would duplicate complex reliability behavior.
- **Revisit:** If pilot workflows prove a simpler solution meets the same durability and audit needs.

#### ADR-027 — NATS JetStream for internal events
- **Status:** Accepted under delegation.
- **Decision:** Use NATS JetStream for durable internal event streams and replay. Use outbox/inbox patterns and idempotent consumers; treat delivery as at-least-once.
- **Reason:** Lightweight durable event transport that complements rather than replaces Temporal/PostgreSQL.
- **Revisit:** If measured throughput, retention, or multi-region needs favor another broker.

#### ADR-028 — OIDC/OAuth standards; Keycloak reference implementation
- **Status:** Accepted with deployment selection deferred.
- **Decision:** Application code depends on OIDC/OAuth-compatible interfaces. Keycloak is the reference self-hosted candidate; a managed identity provider may be selected later without changing application authorization contracts.
- **Reason:** Avoid building a custom identity system or coupling the application to one vendor.
- **Revisit:** When cloud vendor, region, ownership, MFA, and cost are known.

#### ADR-029 — PostgreSQL + pgvector, object storage, SQLite local; Redis optional
- **Status:** Accepted under delegation.
- **Decision:** PostgreSQL is the transactional source of truth; pgvector is a derived semantic index; encrypted S3-compatible object storage holds artifacts/backups; SQLite holds bounded encrypted Android cache/offline work. Redis is optional ephemeral cache/rate limiting only if justified by measurement.
- **Reason:** Clear source-of-truth boundaries and portable storage.
- **Revisit:** If data volume, residency, or measured performance requires another topology.

#### ADR-030 — Deny-by-default paid usage and hard financial governance
- **Status:** Accepted under delegation.
- **Decision:** Paid usage is blocked until provider and budget policy are configured. Enforce hard caps, quotas, task estimates, alerts, and kill switches. Every purchase, payment, subscription, transfer, and commitment requires explicit approval.
- **Reason:** Prevent unbounded agent spend and surprise commitments.
- **Revisit:** Only when the owner explicitly configures providers, budget values, and billing policies.

#### ADR-031 — Cloud is durable control plane; devices are capability-based executors
- **Status:** Accepted under delegation, consistent with user-confirmed multi-device intent.
- **Decision:** Cloud owns durable tasks, schedules, policy, audit, and synchronized memory. Devices enroll with unique identities and signed capability profiles.
- **Reason:** Preserve continuity across device replacement and disconnection.
- **Revisit:** If data residency or platform constraints require a different boundary.

#### ADR-032 — Shizuku and VirtualDisplay remain optional
- **Status:** Accepted under delegation, consistent with the user's selected combined approach.
- **Decision:** Use supported Android APIs first; Shizuku and VirtualDisplay are optional adapters, runtime-checked and tested per app/API/OEM. Neither is a hard dependency.
- **Reason:** Android/OEM restrictions prevent universal background UI automation.
- **Revisit:** When actual Galaxy A30 tests prove a reliable supported capability.

#### ADR-033 — Separate planning from authorization and execution
- **Status:** Accepted under delegation, consistent with high autonomy and protected approvals.
- **Decision:** A30 may research, plan, draft, and perform low-risk delegated tasks. High-impact external actions, destructive operations, production changes, intrusive security tests, and all financial commitments require exact approval immediately before execution.
- **Reason:** High autonomy must not become uncontrolled authority.
- **Revisit:** Narrow low-risk standing authorizations may be configured explicitly; financial/high-impact actions remain action-specific.

#### ADR-034 — Compact modular deployment first
- **Status:** Accepted under delegation.
- **Decision:** Preserve logical module boundaries but deploy a small number of processes first: gateway/API, core/policy, workflow workers, agent workers, device gateway, and data infrastructure.
- **Reason:** Avoid premature microservice complexity.
- **Revisit:** When independent scaling, isolation, or ownership requires service extraction.

#### ADR-035 — Proactive intelligence is recommendation-first and risk-tiered
- **Status:** Accepted under delegation, consistent with the user's proactive intent.
- **Decision:** Classify alerts as critical/immediate, important/near-term, normal/periodic, or informational. Default proactive behavior is notify/recommend; execute only safe actions already delegated.
- **Reason:** Prevent noise and unintended side effects.
- **Revisit:** Tune thresholds using pilot precision, false-positive rate, and user feedback.

#### ADR-036 — Encrypted, versioned, restore-tested backups
- **Status:** Accepted under delegation, consistent with the user's explicit backup decision.
- **Decision:** Use a 3-2-1-inspired backup plan: encrypted primary backups, versioning, separate credentials, at least one logically/administratively separate copy, and scheduled restore drills. Exact providers, retention, RPO, and RTO remain deployment parameters.
- **Reason:** Backup success is proven by restoration, not by upload status.
- **Revisit:** When deployment region, data classification, cost, and recovery objectives are set.

### 3. Deferred deployment parameters

These are intentionally not invented:
- Final production cloud provider and region. **Current prototype deployment:** Render, Virginia; this does not yet settle the long-term production hosting decision.
- Final model-provider allowlist and routing policy. **Current prototype configuration:** Gemini is configured and its live smoke test has passed; final provider choices, data policy, and spend caps remain open.
- Numeric operating budget, quotas, and alert thresholds.
- Managed vs self-hosted identity deployment.
- Data residency, legal jurisdiction, retention periods, RPO/RTO.
- Backup destination and key custody.
- Actual devices, integration accounts, communication channels, and trusted-contact list.
- Explicit Cyber Defense asset allowlist and permitted test windows.

Unknown values fail closed when they affect cost, privacy, authorization, or external side effects.

### 4. Decision maintenance

A future change must record the decision ID, prior state, new state, rationale, affected documents, migration impact, tests, and date. Historical user decisions must not be silently rewritten.


#### ADR-037 — Defer off-site backup implementation until owner request
- **Status:** Accepted — explicit owner decision on 2026-12-01.
- **Decision:** Keep the existing Neon recovery branch clone and manual Neon snapshot. Do not create an external backup destination, enable backup automation/schedules, purchase an upgraded plan, or run an off-site restore drill until the owner explicitly requests it.
- **Scope:** This defers execution of the backup architecture in ADR-036; it does not mark the backup requirement complete or cancel the need for independent encrypted backups before production release.
- **Reason:** The owner chose to postpone this work and will reactivate it later.
- **Revisit:** Only when the owner requests implementation.

## Dated decision log (newest at the bottom)

## 2026-11-29 — Project recovery baseline
- **What:** Rebuilt the project in `My-workspace` from the migrated AI-Platform source; old repo deleted.
- **Why:** Single canonical workspace.
- **Rejected:** Rebuilding from the V5 ZIP or from scratch (docs: `03_Archive/A30_AI_Executive/IMPLEMENTATION_MIGRATION.md`).

## 2026-12-02 — Fix worker DB context loss after commit (PR #50, merged)
- **What:** `DBConnection` stores user/tenant context and re-applies it after `commit()`/`rollback()`.
- **Why:** `SET LOCAL ROLE` and `set_config(..., true)` are transaction-local; after the worker's first commit the task row became invisible and the outbox insert violated RLS. This made every live task hang `pending` forever (verified in production 02:28 and 07:11).
- **Rejected:** Reconnecting per operation (slow, complexity); session-level `SET` without `LOCAL` (leaks identity across pooled connections — a security regression).

## 2026-12-02 — Audit log stores non-UUID ids in metadata (PR #50, merged)
- **What:** `record_audit_event` moves non-UUID `resource_id` (e.g. tool names) to `metadata.resource_ref`, leaving the UUID column NULL.
- **Why:** Inserting `knowledge_search` into a UUID column aborted the PostgreSQL transaction mid-task.
- **Rejected:** Widening the column to TEXT (loses type safety for the 99% case); silently dropping the value (loses audit trail).

## 2026-12-02 — Gemini model catalog: 3.5-flash-lite + flash-lite-latest (PR #50, merged)
- **What:** Replaced `gemini-2.5-flash` (tier 2) and `gemini-2.5-pro` (tier 3) with `gemini-3.5-flash-lite` (tier 2) and `gemini-flash-lite-latest` (tier 1). OpenAI entries unchanged.
- **Why:** Google returns 404 for gemini-2.5-* on new API keys (verified live). Only lite models have free quota.
- **Rejected:** `gemini-pro-latest` (429, no free quota); `gemini-flash-latest` (429 after quota exhaustion); paid OpenAI (the owner cannot pay).
- **Open consequence:** no high-quality model tier on the free plan. The owner to decide if/when that matters.

## 2026-12-02 — Merge and change policy (standing)
- **What:** Every merge to `main` needs the owner's explicit OK. His existing material (env vars, old files, PR #8) is never modified or deleted. New work goes on branches.
- **Why:** His standing instruction, 2026-12-02 ~02:12.
- **Rejected:** Autonomous merges (his trust model: important things need his approval).

## 2026-12-02 — Three-file AI-first foundation (this file set)
- **What:** `AI_READ_FIRST.md` + `AI_STATE.md` + `AI_DECISIONS.md` + `AI_PERSONA.md` at the project root, written for AI before humans.
- **Why:** The owner's framing (2026-12-02): the brain needs a current-state file, a decisions log, and a persona file that any AI reads first. The existing doc set is human-oriented and partly describes aspiration as fact.
- **Rejected:** Rewriting the existing docs in place (violates "don't touch his existing things"); a single combined file (harder to keep current; state ages faster than persona).

## 2026-12-02 — BACKLOG: own WhatsApp number for the AI copy
- **What:** The owner wants the AI copy to have its own phone number to activate WhatsApp (fits the "own social accounts" north star).
- **Why:** His voice message 46932178, 2026-12-02.
- **Rejected for now:** free/virtual numbers (WhatsApp blocks them).
- **Open:** paid number (~few $/month, conflicts with cannot-pay) vs cheap Syrian SIM. Present options and costs at the social-accounts phase.


## 2026-12-03
- **Waves 5 to 8 reinstated.** Decision: continue the 100-op hardening plan in waves; each wave is merged by the lead one at a time with the local gate (`scripts/pre_push_gate.sh`), deployed, then live-probed. **Why:** The owner's chat instructions relayed 2026-12-03 evening (his rule: only live testing counts; not live-tested is reported as "NOT tested"). **Rejected:** counting unit-only or staging-run results as done.
- **Backup and restore done.** ADR-037 had deferred off-site backup; encrypted dumps of the Render and Neon databases are on the owner's cloud drive and a restore was proven 2026-12-03. Weekly automation is still open.
- **Merge policy.** The lead merges autonomously after the local gate and pushes main directly (no PR), free tier only, no model calls or TTS bursts in prod, lockdown stays off, no tier changes on real accounts.
- **Android fix.** The WebView hang was a build-target problem (bundle used Chrome 85+ syntax). Decision: pin Vite `build.target` to chrome80/safari13.

_Last verified: 2026-12-03_


## 2026-12-05 (from the full export read)
- **Builder rule (OR-23).** The owner's standing instruction to any build AI: fix, test, and do not come back to him until all tests pass, even if it takes hours. Practice today: the local gate before every push. **Why:** his repeated chat instructions in the build phase.
- **No self-creating agents in the workspace (OR-42).** The owner said no when asked about agents that create themselves, in the workspace project. A30's Skill Foundry stays post-v1 and approve-first. **Why:** his chat answer.
- **Workspace requirements (OR-43).** From the owner's chat: the workspace works from phone and computer, may run real tasks within granted permissions, keeps running when the chat app is closed, and only proposes new agents, skills or tools. Open: whether it acts inside granted permissions or asks at every step.
- **Exposed keys (OR-46).** Any key the owner ever pasted into a chat or uploaded file counts as exposed. Rotate each one at its provider. No key value is recorded here. The no-secrets rule for this repo still holds.
- **Coverage table.** `REQUIREMENTS_COVERAGE.md` maps his stated requirements to the repo. Personal and third-party items stay out of the repo.

_Last verified: 2026-12-05_

## 2026-12-06: safe default environment

- **Decision (lead, under the owner's standing grants):** `APP_ENV` now defaults to `production`. Demo accounts (`owner@ai-platform.local`, `user@acme.local`) are created only when `APP_ENV` is explicitly `development` or `test`. A process with no `APP_ENV` also refuses SQLite and turns on lockdown and strict config checks.
- **Why:** the old default was `development`, so a deploy that forgot the variable would have seeded a known-password owner account (audit item 1, `AUDIT_BACKLOG_2026-12-06.md`).
- **Effect:** local runs need `APP_ENV=development`; tests set `APP_ENV=test` in `tests/conftest.py`. Any host that relied on the old default must now set `APP_ENV` and a strong `APP_SECRET_KEY` explicitly. Pinned by `tests/unit/test_default_env_production_seed.py`.

