# A30 AI Executive — Data Architecture, API and Event Contracts

- **Status:** Consolidated logical contract baseline
- **Date:** 2026-11-29

## 1. Data architecture principles

- PostgreSQL is the authoritative transactional store for structured state.
- pgvector is a derived retrieval index for semantic search; source records remain canonical.
- S3-compatible object storage holds encrypted files, attachments, exports, and backup artifacts.
- SQLite holds the Android executor's encrypted local cache and offline queue; it is not the global source of truth.
- Redis is optional for ephemeral cache, rate limits, and short-lived coordination only when measurement justifies it; never use it as the sole durable record.
- Temporal owns durable workflow execution history/state for long-running tasks.
- NATS JetStream transports durable internal events; it is not the business database.
- Use transactional outbox/inbox patterns when a database commit must emit an event.
- Every important record has an owner/scope, timestamps, schema version, provenance, classification, and lifecycle status.

## 2. Canonical data domains

### Identity and access
users, identities, sessions, roles, permission_profiles, policies, approvals, delegations, credentials_references, devices, device_keys, device_capabilities, device_permissions, device_health, revocations.

### Tasks and execution
tasks, task_steps, task_dependencies, task_events, task_attempts, task_artifacts, executions, execution_targets, execution_envelopes, execution_receipts, idempotency_records, reconciliation_records, schedules.

### Agents and skills
agents, agent_versions, agent_capabilities, agent_permissions, agent_assignments, agent_messages, agent_evaluations, skills, skill_versions, skill_dependencies, skill_tests, skill_approvals, skill_deployments, rollback_records.

### Memory and knowledge
memory_items, memory_versions, memory_sources, memory_links, memory_conflicts, knowledge_documents, knowledge_chunks, knowledge_sources, knowledge_claims, retrieval_indexes, retention_policies, deletion_jobs.

### Communication and digital identity
contacts, contact_channels, trust_profiles, conversations, messages, communication_approvals, communication_events, digital_profiles, account_connections, disclosure_records, relationship_records.

### Projects, business, and finance
projects, project_goals, milestones, opportunities, business_cases, business_workflows, budgets, budget_periods, cost_events, provider_usage, expense_records, revenue_records, financial_approvals, procurement_proposals.

### Security and operations
authorized_assets, security_findings, vulnerability_records, incidents, incident_evidence, security_tests, audit_events, service_health, metrics, traces, alerts, backups, restore_drills, deployments, release_records.

## 3. Memory model

The unified memory system contains:
- **Working memory:** current task context; short-lived.
- **Short-term memory:** recent interaction context with expiry.
- **Long-term memory:** user-approved durable facts and preferences.
- **Episodic memory:** events, outcomes, and experiences.
- **Semantic memory:** verified facts and domain knowledge.
- **Procedural memory:** approved skills and workflows.

Every memory item stores:
- owner and scope (user, project, task, or agent);
- source/provenance and capture method;
- classification and purpose;
- confidence and verification state;
- fact, inference, hypothesis, or external claim type;
- created/updated/expiry timestamps;
- version and correction history;
- retention/deletion status.

Do not silently convert a model inference into a confirmed user fact. External retrieved content remains untrusted until verified. Users can inspect, correct, export, and delete their memory. Deletion must propagate to derived indexes, caches, and replicas within a documented service window.

## 4. Standard API envelope

All APIs use versioned JSON contracts and a consistent envelope. A request should carry:
- request_id;
- correlation_id;
- actor identity;
- tenant/user scope;
- task_id when applicable;
- schema_version;
- created_at;
- idempotency_key for side-effecting operations;
- authorization/approval reference where applicable.

Responses include:
- request_id and correlation_id;
- status;
- typed data or structured error;
- created_at;
- pagination/cursor when applicable.

Never put secrets in URLs, error messages, logs, or trace attributes.

## 5. Core API groups

### Identity and access
- POST /v1/auth/session
- POST /v1/auth/refresh
- POST /v1/devices/enroll
- GET /v1/devices
- GET /v1/devices/{device_id}/capabilities
- POST /v1/devices/{device_id}/revoke
- GET /v1/permissions/effective
- POST /v1/approvals
- POST /v1/approvals/{approval_id}/decision

### Tasks and execution
- POST /v1/tasks
- GET /v1/tasks/{task_id}
- GET /v1/tasks
- POST /v1/tasks/{task_id}/pause
- POST /v1/tasks/{task_id}/resume
- POST /v1/tasks/{task_id}/cancel
- GET /v1/tasks/{task_id}/events
- POST /v1/executions/route
- POST /v1/executions/{execution_id}/ack
- POST /v1/executions/{execution_id}/result

### Agents and skills
- GET /v1/agents
- POST /v1/agents/proposals
- POST /v1/agents/{agent_id}/assignments
- POST /v1/agents/{agent_id}/isolate
- POST /v1/skills/proposals
- POST /v1/skills/{skill_id}/build
- POST /v1/skills/{skill_id}/test
- POST /v1/skills/{skill_id}/activate
- POST /v1/skills/{skill_id}/rollback

### Memory and knowledge
- POST /v1/memory/query
- POST /v1/memory/items
- PATCH /v1/memory/items/{memory_id}
- DELETE /v1/memory/items/{memory_id}
- POST /v1/memory/export
- POST /v1/knowledge/search
- POST /v1/knowledge/sources
- POST /v1/knowledge/claims/verify

### Communication and integrations
- GET /v1/contacts
- GET /v1/conversations
- POST /v1/messages/drafts
- POST /v1/messages/send
- GET /v1/integrations
- POST /v1/integrations/proposals
- POST /v1/integrations/{integration_id}/test
- POST /v1/webhooks/{connector_id}

### Business, finance, security, and operations
- GET /v1/projects
- POST /v1/opportunities/score
- GET /v1/finance/usage
- POST /v1/finance/budget-proposals
- GET /v1/security/findings
- POST /v1/security/tests
- POST /v1/incidents
- GET /v1/health
- GET /v1/audit/events
- POST /v1/backups/restore-drills

These are logical API contracts, not implemented endpoints. Final request/response schemas and authentication scopes must be versioned before implementation.

## 6. Task state machine

Canonical states:
- draft;
- pending_authorization;
- queued;
- running;
- waiting_for_input;
- waiting_for_approval;
- retry_scheduled;
- reconciling;
- succeeded;
- partially_succeeded;
- failed;
- cancelled;
- expired.

State transitions must be explicit and audited. Terminal states cannot be silently reopened; a retry creates a new attempt or controlled continuation linked to the original task.

## 7. Event contract

Events include:
- event_id;
- event_type;
- schema_version;
- occurred_at;
- producer identity;
- correlation_id;
- task_id or entity reference;
- scope;
- payload;
- idempotency/deduplication key;
- classification.

Consumers must acknowledge durable messages and be idempotent. Treat event delivery as at-least-once unless a specific path proves otherwise. Dead-letter failed messages for review; do not silently discard them.

**Current implementation checkpoint (PR #49; unmerged and not production-deployed):**
- The `A30_EVENTS` JetStream stream receives subjects `a30.events.<tenant UUID>`; the CloudEvent ID is sent as the stable `Nats-Msg-Id` deduplication key. Production clients fail closed unless `NATS_URL` uses `tls://` and exactly one auth mode is configured (`NATS_USER` + `NATS_PASSWORD`, or `NATS_TOKEN`). Credentials must never be embedded in the URL or committed to Git.
- Durable pull consumer `a30-outbox-inbox-v1` validates the subject tenant, CloudEvent tenant, and exact payload against the source outbox row. It commits the inbox receipt, local domain effect, and outbox acknowledgement in one tenant-scoped database transaction, then acknowledges JetStream only after commit.
- The consumer creates idempotent in-app notifications for task created/planned/completed/failed/cancelled/expired events, approval requested/decided events, agent state changes, and memory candidate creation. Recipients are resolved only through tenant-scoped task, approval, agent-definition, project-owner, or memory-owner records. The notification ID is the stable CloudEvent ID, so redelivery cannot duplicate it. Notification bodies avoid approval reasons, task inputs/outputs, exception details, and memory content.
- Memory candidate events carry only the memory-item ID, category, and conflict reference; they do not publish the memory subject or content. Keep event payloads minimal because the broker is a separate transport boundary.
- Events without a defined user-facing effect are still recorded in the inbox but do not create a notification. New event types need an explicit handler before they can have a user-facing effect.
- Redis remains the task queue/short-lived coordination layer; it is not the durable event transport. Development may create a local stream; production requires a pre-provisioned authenticated JetStream stream using file storage and limits retention.
- Failed deliveries are NAKed for retry until the fifth delivery attempt. The worker then writes the payload, SHA-256, tenant, event ID/deduplication key, delivery count, and exception class to `event_dead_letters` before acknowledging JetStream. Because the core migration grants broad default table privileges, migrations 0013/0014 explicitly revoke all privileges before granting minimum rights: `inbox_events` is SELECT/INSERT only, while `event_dead_letters` is INSERT only with no SELECT/UPDATE/DELETE. Dead-letter deduplication uses untargeted `ON CONFLICT DO NOTHING` so the application role does not need read access to payload or key columns. PostgreSQL integration tests verify these denied operations. The source outbox row receives `dead_lettered_at` and is excluded from further dispatch only after the dead-letter handler verifies that the broker payload exactly matches the canonical tenant-scoped outbox payload. A mismatched payload is recorded under a SHA-256 deduplication key without suppressing the canonical event. If the dead-letter transaction or broker acknowledgement fails, the message remains eligible for retry. Exception messages are not persisted.
- PR #49 latest-head CI must pass before merge. Production NATS provisioning, live broker/notification acceptance, and privileged dead-letter review access remain release gates.

## 8. Communication patterns

- HTTPS REST for commands and queries.
- Temporal workflows for long-running tasks and timers.
- NATS JetStream for durable internal events.
- WebSocket or Server-Sent Events for live progress, with polling fallback.
- Signed, expiring task envelopes for enrolled devices.
- Webhooks only after signature validation, replay protection, and connector-scope checks.

## 9. Consistency and side-effect safety

- Use a transactional outbox when persisting state and publishing an event.
- Use an inbox/deduplication record for consumers.
- Every external write carries an idempotency key when supported.
- Record precondition, target, exact parameters, approval, executor, result, and evidence.
- If the external result is unknown, reconcile before retry.
- Never blindly repeat a payment, message, post, account change, deletion, or production operation.

## 10. Data lifecycle and recovery

- Encrypt sensitive data at rest and all network traffic in transit.
- Keep keys separate from data and backups.
- Apply retention by data class and purpose.
- Support user export and deletion.
- Back up PostgreSQL and object storage consistently; keep versioned encrypted copies.
- Test restores into a clean environment and verify object references, ownership, checksums, and permissions.

## Event delivery and backup operational safeguards

- The development-only local outbox sink is disabled by default. Set `A30_ALLOW_LOCAL_EVENT_SINK=true` explicitly only for local testing; without a broker, events remain unacknowledged and replayable.
- Worker shutdown handles SIGTERM/SIGINT, waits for the current synchronous processing iteration to finish, and closes the NATS connection so unacknowledged JetStream messages can be redelivered.
- After the verified Neon migration marker exists, Render startup no longer requires the old Render source database URL; before that marker exists, the original source is still required for the initial cutover.
- Off-site backup uses age client-side encryption and private R2 storage. The workflow is present only in unmerged PR #49, is absent from `main`, and has not run. The owner-deferred off-site backup/restore work remains deferred. Do not enable it until the owner explicitly authorizes the work and provisions a dedicated read-only backup role with BYPASSRLS, bucket-scoped R2 credentials, an offline age identity, and a documented retention policy. Restore verification must target an isolated `a30_restore_*` database, never production.
