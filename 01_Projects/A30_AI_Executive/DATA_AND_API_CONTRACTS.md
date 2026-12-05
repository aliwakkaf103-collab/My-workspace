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

## Review notes (2026-12-05)

Task 88 — data API contracts review (branch `muse/data-api-contracts-review`).
Checked each of the 54 endpoints named in section 5 against
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/docs/API_REFERENCE.md`
(live, main @ 68c3855) and, as a second source,
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/openapi.yaml`
(live, main @ 68c3855; 176 paths, 209 operations).
Matching is by method + path, treating the `/api/v1` base prefix and
`{id}`-style parameter names as equivalent to the `/v1` + `{task_id}` forms
used in section 5. No endpoint was added, removed, or reworded by this review;
the lists below are the finding.

Result: 11 of 54 named in API_REFERENCE.md; 43 missing from it as named.

Named in API_REFERENCE.md (11):
- POST /v1/auth/session
- POST /v1/auth/refresh
- POST /v1/approvals/{approval_id}/decision
- POST /v1/tasks
- GET /v1/tasks/{task_id}
- GET /v1/tasks
- POST /v1/tasks/{task_id}/cancel
- POST /v1/memory/items
- DELETE /v1/memory/items/{memory_id}
- GET /v1/conversations
- GET /v1/projects

Missing from API_REFERENCE.md but present in openapi.yaml (10) — these exist
in the spec but the reference summary does not list them:
- POST /v1/devices/enroll
- GET /v1/devices
- POST /v1/devices/{device_id}/revoke
- POST /v1/skills/{skill_id}/test
- POST /v1/skills/{skill_id}/activate
- POST /v1/skills/{skill_id}/rollback
- PATCH /v1/memory/items/{memory_id}
- GET /v1/contacts
- GET /v1/integrations
- GET /v1/audit/events

Missing from both API_REFERENCE.md and openapi.yaml as named (33):
- GET /v1/devices/{device_id}/capabilities
- GET /v1/permissions/effective
- POST /v1/approvals (same path exists in openapi.yaml with GET only)
- POST /v1/tasks/{task_id}/pause
- POST /v1/tasks/{task_id}/resume
- GET /v1/tasks/{task_id}/events
- POST /v1/executions/route
- POST /v1/executions/{execution_id}/ack
- POST /v1/executions/{execution_id}/result
- GET /v1/agents
- POST /v1/agents/proposals
- POST /v1/agents/{agent_id}/assignments
- POST /v1/agents/{agent_id}/isolate
- POST /v1/skills/proposals
- POST /v1/skills/{skill_id}/build
- POST /v1/memory/query
- POST /v1/memory/export (same path exists in openapi.yaml with GET only)
- POST /v1/knowledge/search (same path exists in openapi.yaml with GET only)
- POST /v1/knowledge/sources
- POST /v1/knowledge/claims/verify
- POST /v1/messages/drafts
- POST /v1/messages/send
- POST /v1/integrations/proposals
- POST /v1/integrations/{integration_id}/test
- POST /v1/webhooks/{connector_id}
- POST /v1/opportunities/score
- GET /v1/finance/usage
- POST /v1/finance/budget-proposals
- GET /v1/security/findings
- POST /v1/security/tests
- POST /v1/incidents
- GET /v1/health (openapi.yaml has GET /api/v1/health/live, /api/v1/health/ready,
  /api/v1/livez and /api/v1/readyz, but no plain GET /api/v1/health)
- POST /v1/backups/restore-drills

Notes:
- Section 5 already states these are logical contracts, not implemented
  endpoints, so the 33 absent from the spec are consistent with that
  disclaimer; they are listed here for traceability, not as errors.
- The actionable gap is the 10 endpoints that are in openapi.yaml but not
  listed in API_REFERENCE.md: the reference presents itself as the unified
  reference yet lists only 32 method+path operations explicitly and defers
  the rest to openapi.yaml.
- Count drift in API_REFERENCE.md itself: its heading says 36 paths while its
  Health bullet says 175 paths; the live openapi.yaml has 176 paths.
- Sources checked live on 2026-12-05: DATA_AND_API_CONTRACTS.md,
  API_REFERENCE.md, openapi.yaml (all main @ 68c3855), and
  apps/web/src/i18n/arCopy.test.ts (read before any wording decision; no
  Arabic wording was changed by this review).
