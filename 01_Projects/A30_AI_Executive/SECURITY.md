# A30 AI Executive — Security and Trust Model

- **Status:** Design baseline
- **Security posture:** Zero-trust boundaries, least privilege, fail-closed authorization
- **Date:** 2026-11-29

## 1. Security objectives

Protect user identity, memory, credentials, devices, integrations, tasks, and financial interests. Prevent prompt injection, confused-deputy behavior, privilege escalation, unauthorized device control, data leakage, unsafe retries, and unauthorized cyber activity.

## 2. Trust boundaries

1. User and authenticated Command Center.
2. Public API edge and private application network.
3. Policy/approval plane and execution plane.
4. Agent runtime and each individual agent.
5. Model providers and retrieved external content.
6. Integration providers and their OAuth scopes.
7. Cloud workers and enrolled user devices.
8. Production environment and isolated Skill Foundry/test sandboxes.
9. Cyber Defense monitoring plane and systems under explicit authorization.

Crossing a boundary requires authenticated identity, explicit scope, validated data, and policy authorization. Network location alone is not trust.

## 3. Identity and access

- Use OIDC/OAuth 2.1-compatible flows; require MFA for privileged administration and sensitive approvals.
- Give each service, agent, device, and integration a distinct identity.
- Prefer short-lived tokens and workload identity; avoid static shared credentials.
- Enforce role-based access plus attribute/context checks for resource, classification, device posture, and task scope.
- Device enrollment requires an explicit owner action, key registration, and capability declaration.
- Revocation must invalidate sessions/keys and prevent new work; queued instructions must be rejected if expired or revoked.
- Never place API keys, access tokens, private keys, or recovery codes in Git, Markdown, prompt fixtures, logs, or build artifacts. Use a secret manager or deployment secret facility.

## 4. Authorization and approval policy

### Default risk classes

| Class | Examples | Default behavior |
|---|---|---|
| R0 — Read-only | Read authorized records, summarize, analyze | May run within granted scope |
| R1 — Reversible local change | Draft, organize, modify a private working copy | May run if explicitly delegated; retain undo/audit |
| R2 — External or consequential | Send messages, publish content, change account settings, modify shared data | Require action-specific approval unless a narrowly scoped standing authorization is explicitly configured |
| R3 — High impact | Payments, purchases, subscriptions, production changes, destructive deletion, security posture changes, intrusive testing | Require explicit approval for each action; no standing blanket approval |
| R4 — Prohibited | Credential theft, unauthorized access, evasion, persistence on third-party systems, destructive or abusive activity | Reject |

Approval records bind to actor, task, exact action, target, parameters, cost estimate/cap where applicable, expiry, and one-time or explicitly bounded use. Any material parameter change invalidates the approval. Approval is checked immediately before execution, not only when the task is created.

Financial commitments are always R3. If budget, price, currency, or scope is unknown, paid execution is denied until explicitly configured and approved.

## 5. Agent isolation and tool safety

- Each agent runs with a dedicated identity, restricted filesystem, resource limits, network egress policy, and explicit tool allowlist.
- No ambient access to user sessions, arbitrary shell, arbitrary browser state, or all connected integrations.
- Tool calls validate schema, arguments, target, classification, and authorization server-side.
- Untrusted content is data, not policy. Retrieved pages, files, emails, documents, and tool outputs cannot authorize actions or override system instructions.
- Separate planning from execution. Plans may be generated autonomously; consequential actions still pass through the policy service.
- Use deterministic validation for high-impact operations rather than relying only on model judgment.

## 6. Model and data protection

- Minimize context sent to each provider; include only data necessary for the task.
- Maintain a provider allowlist by data classification, region, retention, and contractual terms.
- Do not send secrets or unnecessary personal data to model providers.
- Record provider/model, request purpose, data class, token usage, and cost metadata without logging sensitive prompt payloads by default.
- Treat model output as untrusted until schema and policy validation pass.
- Provider fallback must obey the same classification and budget policy; if no compliant provider is available, pause or fail safely.

## 7. Memory security and integrity

- Enforce owner and project scope on every read/write.
- Store provenance, classification, retention, and deletion state.
- Encrypt sensitive memory and backups; separate encryption keys from stored data.
- Provide user review, correction, export, deletion, and retention controls.
- Propagate deletion to derived indexes, caches, and replicas within a documented service-level window.
- Keep untrusted retrieved content separate from confirmed user facts and approved decisions.
- Never silently convert a model inference into a confirmed user fact.

## 8. Device security

- Use platform keystore/keychain facilities for device-bound secrets where available.
- Use signed, expiring, single-purpose task envelopes with nonce/idempotency key and replay protection.
- Require secure transport and device authentication for all control messages.
- Device capabilities are declared and checked at dispatch and execution time.
- Do not assume root or broad accessibility access.
- Shizuku is opt-in, locally authorized, revocable, and revalidated after reboot or permission changes.
- VirtualDisplay is treated as an optional UI capability and tested per Android/API/vendor combination.
- A lost or compromised device can be remotely revoked; it must not retain authority after revocation.
- Offline actions are limited to safe, pre-authorized, expiring work; no offline payment, account-security change, or production remediation.

## 9. Skill Foundry security lifecycle

1. Draft skill manifest and source.
2. Static scan, dependency/SBOM review, secret scan, and policy lint.
3. Build in isolated sandbox with no production credentials.
4. Test declared inputs, adversarial inputs, network egress, resource limits, and tool boundaries.
5. Review results and sign immutable version/digest.
6. Require approval before production activation.
7. Monitor execution and revoke quickly on policy violation or vulnerability.

A skill cannot self-approve, change its own permissions, or publish a new production version.

## 10. Cyber Defense / SOC operating limits

The SOC agent is defensive only:
- Monitor and analyze only assets in an explicit, current allowlist with documented ownership/authorization.
- Maintain asset identity, scope, allowed techniques, test windows, and exclusions.
- Separate passive monitoring from active validation.
- Use isolated labs for exploit reproduction and regression tests.
- No third-party scanning, credential attacks, stealth, persistence, destructive payloads, or uncontrolled lateral movement.
- Require approval before intrusive testing, external testing, production configuration changes, blocking/isolating assets, or remediation with service impact.
- Preserve evidence, timestamps, tool versions, scope, and operator/approval references.
- Stop when scope is uncertain, authorization expires, or safety boundaries are crossed.

## 11. Audit, detection, and incident response

Record security-relevant events: authentication, enrollment/revocation, policy decisions, approvals, agent/tool invocations, model routing metadata, integration writes, device commands, skill lifecycle, cost-limit events, and SOC findings. Protect logs from modification by agents and use retention/immutability appropriate to the deployment.

Incident response sequence: contain affected identity/device/agent, revoke tokens and keys, pause impacted workflows, preserve audit evidence, assess data exposure, restore from known-good state if required, rotate secrets, validate fixes, and document lessons. Do not automatically delete evidence during containment.

## 12. Security validation

Use OWASP ASVS for web/API controls and OWASP MASVS for Android client controls. Add threat-model review, dependency and container scanning, secret scanning, authorization tests, prompt-injection tests, tenant-isolation tests, replay/idempotency tests, device revocation tests, backup restore tests, and scoped penetration testing before production.

External references:
- [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)
- [OWASP MASVS](https://mas.owasp.org/MASVS/)
- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/)
- [Android security best practices](https://developer.android.com/privacy-and-security/security-best-practices)
