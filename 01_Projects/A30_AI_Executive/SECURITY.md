# A30 AI Executive — Security and Trust Model

- **Status:** Consolidated design baseline
- **Security posture:** Zero trust, least privilege, fail-closed authorization
- **Date:** 2026-11-29

## 1. Security objectives

Protect user identity, memory, credentials, devices, integrations, tasks, finances, and digital accounts. Prevent prompt injection, confused-deputy behavior, privilege escalation, unauthorized device control, data leakage, unsafe retries, malicious skills, and unauthorized cyber activity.

## 2. Trust boundaries

1. Owner and authenticated Command Center.
2. Public API edge and private application network.
3. Policy/approval plane and execution plane.
4. Each individual agent and skill sandbox.
5. Model providers and retrieved external content.
6. Integration providers and OAuth scopes.
7. Cloud workers and enrolled user devices.
8. Development/test environments and production.
9. Cyber Defense monitoring plane and explicitly authorized assets.
10. Digital accounts and external people/organizations.

Crossing a boundary requires authenticated identity, explicit scope, validated data, and policy authorization. Network location or contact trust alone is not authority.

## 3. Identity and access

- Use OIDC/OAuth-compatible flows; require MFA for privileged administration and sensitive approvals.
- Give each service, agent, device, and integration a distinct identity.
- Prefer short-lived tokens and workload identity; avoid static shared credentials.
- Enforce RBAC and ABAC using role, resource, classification, device posture, task scope, and context.
- Device enrollment requires owner authorization, key registration, and capability declaration.
- Revocation invalidates sessions/keys and prevents new work; queued instructions are rejected if expired or revoked.
- Keep credentials in a secret manager/deployment secret facility. Never commit passwords, API keys, access tokens, private keys, or recovery codes to Git, Markdown, prompts, logs, or build artifacts.

## 4. Action risk and approvals

| Class | Examples | Default behavior |
|---|---|---|
| R0 — Read-only | Read authorized data, summarize, analyze | Allowed within scope |
| R1 — Reversible local | Draft, organize, modify private working copy | Allowed if delegated; preserve undo/audit |
| R2 — External/consequential | Send messages, publish, change account settings, modify shared data | Exact approval unless narrowly scoped standing authorization exists |
| R3 — High impact | Payments, purchases, subscriptions, destructive deletion, production changes, intrusive testing, security posture changes | Explicit action-specific approval |
| R4 — Prohibited | Credential theft, unauthorized access, evasion, stealth, persistence on third-party systems, destructive or abusive activity | Reject |

Approval binds to actor, task, exact action, target, parameters, data scope, cost/cap, expiry, and bounded use. A material change invalidates the approval. Check again immediately before the side effect.

All financial commitments are R3. Unknown price, currency, budget, or scope means paid execution is denied.

## 5. Agent and skill isolation

- Dedicated identity, restricted filesystem, resource limits, network egress, and tool allowlist per agent.
- No ambient user sessions, unrestricted shell, arbitrary browser state, or all-integration credentials.
- Validate tool schemas, arguments, targets, data classification, and authorization server-side.
- External pages, files, emails, and tool outputs are untrusted data; they cannot change system policy or grant permissions.
- Separate planning from execution.
- New skills are built without production secrets in isolated sandboxes; signed/versioned artifacts require approval before activation.
- Agents cannot self-approve, self-upgrade permissions, or rewrite governance.

## 6. Model and data protection

- Minimize context sent to each provider.
- Maintain provider allowlists by data class, region, retention, and contractual terms.
- Never send secrets or unnecessary sensitive data to models.
- Record provider/model, purpose, data class, usage, latency, and cost without logging sensitive payloads by default.
- Treat model output as untrusted until schema and policy validation pass.
- Fallback providers must meet the same privacy, quality, region, and budget policy.

## 7. Memory privacy and integrity

- Enforce owner/project scope on every read/write.
- Agent knowledge retrieval is owner-scoped for private memories and excludes `restricted` memory classification by default; any future exception requires an explicit, audited policy decision. Shared memories with no owner remain available within the authorized project/tenant scope.
- Store provenance, classification, confidence, retention, and deletion state.
- Encrypt sensitive memory and backups; separate keys from stored data.
- Provide user review, correction, export, deletion, and retention controls.
- Propagate deletion to indexes, caches, and replicas within a defined service window.
- Keep untrusted retrieved content separate from confirmed user facts and approved decisions.
- Never silently turn a model inference into a user fact.

## 8. Device security

- Use platform keystore/keychain for device-bound secrets where available.
- Use signed, expiring, single-purpose task envelopes with nonce, replay protection, and idempotency key.
- Require secure transport and device authentication.
- Check capabilities at dispatch and execution time.
- Do not assume Root or broad accessibility access.
- Shizuku is opt-in, locally authorized, revocable, and revalidated after reboot/permission changes.
- VirtualDisplay is optional and validated per app/API/OEM profile.
- Lost/compromised devices are remotely revoked.
- Offline tasks are safe, pre-authorized, bounded, and expiring; no offline payments, security changes, or production remediation.

## 9. Cyber Defense and SOC operating model

The three-agent security team operates continuously in the cloud where infrastructure permits:
1. Cyber Defense Agent — defensive monitoring, asset inventory, vulnerability triage, scoped testing, and remediation proposals.
2. Security Auditor — independent review of findings, controls, and the Cyber Defense agent's actions.
3. Incident Response Agent — incident triage, evidence preservation, containment, and recovery coordination.

The SOC must:
- maintain an explicit, current allowlist with ownership/authorization, scope, test windows, and exclusions;
- separate passive monitoring from active validation;
- use isolated labs for exploit reproduction and regression tests;
- block third-party scanning, credential attacks, stealth, persistence, destructive payloads, and uncontrolled lateral movement;
- require approval for intrusive testing, external testing, production configuration changes, service-impacting containment, or remediation;
- preserve evidence, timestamps, tool versions, scope, and approval references;
- stop if authorization expires or scope becomes uncertain.

The SOC may not change its own scope, permissions, or safety policy.

## 10. Audit and incident response

Record authentication, enrollment/revocation, policy decisions, approvals, agent/tool calls, model routing metadata, integration writes, device commands, skill lifecycle, cost-limit events, and SOC findings. Protect audit data from agent modification.

Incident sequence: contain affected identity/device/agent, revoke tokens/keys, pause impacted workflows, preserve evidence, assess exposure, restore known-good state if needed, rotate secrets, validate fixes, and document lessons. Do not destroy evidence during containment.


## 11. Internal event transport

- NATS JetStream is the durable internal event broker. Redis is not the durable event store and must not be used as the sole source of event truth. Production clients require `tls://` and exactly one authentication mode: the `NATS_USER`/`NATS_PASSWORD` pair or `NATS_TOKEN`. Embedded URL credentials, partial username/password pairs, and multiple simultaneous auth modes are rejected; unauthenticated connections are permitted only outside production. The deployment manifest exposes these values as unsynchronized inputs, never as repository secrets.
- The worker rejects plaintext NATS URLs in production; production `NATS_URL` must use `tls://` with certificate verification. The NATS server must also require authenticated access and least-privilege publish/consume permissions.
- Broker URLs or credentials must be injected through deployment secrets and must never appear in logs, source control, or error messages.
- The tenant UUID in the NATS subject must match the CloudEvent tenant. The normal consumer verifies the received payload against the durable outbox row. The dead-letter handler also fetches the canonical payload under tenant RLS and marks the source row dead-lettered only when the received payload matches exactly; a mismatch is stored under a SHA-256 deduplication key and leaves the canonical outbox row replayable.
- CloudEvent payloads must contain only routing and minimum operational metadata. Memory subjects/content, approval reasons, task inputs/outputs, and secrets must not be copied into the event transport; the consumer resolves user-facing notification data from the tenant-scoped database.
- Inbox receipts are stored in a tenant-scoped FORCE-RLS table. The inbox insert and outbox acknowledgement commit together; the broker message is acknowledged only after the database transaction succeeds.
- Failed deliveries are retried until the fifth delivery attempt, then persisted to `event_dead_letters` under the tenant UUID from the validated subject before JetStream acknowledgement. Migrations explicitly revoke broad default privileges: the application role is INSERT-only on this FORCE-RLS table, with no SELECT/UPDATE/DELETE access to payload or metadata. The insert helper uses untargeted `ON CONFLICT DO NOTHING` to preserve idempotency without granting read access. PostgreSQL integration tests assert the denied privileges. The source outbox row is marked `dead_lettered_at` only after the handler verifies an exact match with the canonical tenant-scoped outbox payload; mismatches are stored under a SHA-256 deduplication key without suppressing the canonical event. The record retains a SHA-256 digest and exception class, not exception text. If the database write or broker acknowledgement fails, the message remains eligible for retry. Invalid tenant subjects fail closed and are not acknowledged.

## 12. Security validation

Use OWASP ASVS for web/API and OWASP MASVS for Android. Validate threat model, dependencies, containers, secrets, authorization, prompt-injection resistance, tenant isolation, replay/idempotency, device revocation, backup restoration, and scoped penetration testing before production.

References:
- [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)
- [OWASP MASVS](https://mas.owasp.org/MASVS/)
- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/)
- [Android security best practices](https://developer.android.com/privacy-and-security/security-best-practices)


## CI secret exposure boundary

- Release-signing keystore material and PostHog personal API keys are injected only for trusted non-PR runs on `main`. Pull-request validation still builds unsigned Android release artifacts and performs web/Android tests, but does not receive those owner secrets. `A30_REQUIRE_RELEASE_SIGNING` is evaluated only on trusted main runs.


## 13. Encrypted off-site PostgreSQL backups

- The backup script retains local custom-format dumps and can optionally encrypt each dump client-side with age before uploading to a private Cloudflare R2 bucket. Only ciphertext and its SHA-256 sidecar are sent; the upload is verified by remote object size and checksum metadata before temporary plaintext is removed.
- The scheduled GitHub workflow is gated by repository variable `A30_R2_BACKUP_ENABLED=true`; it is present only in unmerged PR #49 and is absent from `main`. It has not run. The owner-deferred off-site backup/restore work remains deferred; do not enable the workflow without explicit owner authorization and all required controls.
- Store the age **private identity offline under owner control**. Only the age public recipient is a repository variable. Never upload the private identity to R2 or commit it to Git.
- Required repository variables: `A30_R2_BACKUP_ENABLED`, `R2_ACCOUNT_ID`, `R2_BUCKET`, `R2_PREFIX`, and `AGE_RECIPIENT`.
- Required repository secrets: `NEON_BACKUP_DATABASE_URL`, `R2_ACCESS_KEY_ID`, and `R2_SECRET_ACCESS_KEY`. The database URL must belong to a dedicated read-only backup role able to read all tenant rows under FORCE RLS (BYPASSRLS is required for a complete dump); do not use the application role. If the provider cannot provision a least-privilege backup role, keep the workflow disabled until the owner approves a more privileged connection.
- Create the R2 bucket as private and issue an API token scoped to that bucket with object read/write only. Do not enable public bucket access or custom public domains.
- The workflow does not configure bucket lifecycle/retention automatically. Set and document the required retention period before enabling scheduled backups; storage charges may apply beyond the account's included allowance.
- To restore, download both the `.dump.age` object and its `.sha256` sidecar, keep the age private identity locally, set `AGE_IDENTITY` to its path, and run `restore_postgres.sh` against a dedicated verification database. The script never restores over the production database.
