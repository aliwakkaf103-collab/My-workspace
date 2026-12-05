# A30 AI Executive — Security and Trust Model

> Repository-wide security policy, secret handling and incident response are canonical in [the root SECURITY.md](../../SECURITY.md). This file keeps only the A30-specific threat model and trust design.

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

The three-agent security team is the target operating model for the cloud, where infrastructure permits:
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

## 11. Security validation

Use OWASP ASVS for web/API and OWASP MASVS for Android. Validate threat model, dependencies, containers, secrets, authorization, prompt-injection resistance, tenant isolation, replay/idempotency, device revocation, backup restoration, and scoped penetration testing before production.

References:
- [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/)
- [OWASP MASVS](https://mas.owasp.org/MASVS/)
- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/)
- [Android security best practices](https://developer.android.com/privacy-and-security/security-best-practices)

## Review notes (2026-12-05)

Task 96 (branch `muse/security-md-review`): docs-only comparison of this file
against `Implementation/AI-Platform/docs/LIVE_AUDIT_2026-12-05.md` and
`Implementation/AI-Platform/docs/PENTEST_CHECKLIST.md`, both live-fetched from
`main` (HTTP 200) at 2026-12-05 10:42 +03. No policy text above was changed;
only this list was added. The root `SECURITY.md` referenced in the header was
also fetched live (HTTP 200) and exists. `arCopy.test.ts` was read first; this
file contains no Arabic strings, and that test guards `translations.ts` keys
only, so no Arabic wording decision arises here.

### Where the design and the live evidence agree

- B052 CORS (live audit): only the deployed web origin is allowed; `evil.example`
  and `localhost:5173` get 400 with no allow-origin header. Consistent with §2
  (public API edge) and §3 (explicit scope).
- B053 security headers (live audit): API and web HSTS, `frame-ancestors 'none'`,
  `x-frame-options DENY`, nosniff, referrer policies, permissions-policy. Consistent
  with §2/§11; the design doc does not record the exact header values.
- B055 JWT (live audit): access 900 s, refresh 30 days, rotation, tampered /
  `alg=none` / role-edited tokens rejected, refresh-as-bearer rejected,
  `logout-all` cleans sessions. Consistent with §3 (short-lived tokens).
  Caveat, from the audit itself: the natural 15-minute expiry was not waited out;
  only lifetime claims were read.
- B059 dependency audit and B060 secret scan (live audit): 0 vulnerabilities,
  no real secret found. Consistent with §3 (never commit secrets) and §11
  (validate dependencies/secrets).
- B061 personal-data check (live audit): no phone number or email address in
  tracked files; only the public repository handle appears in URLs. Consistent
  with §7 and with the root SECURITY.md (repository public by owner decision,
  2026-12-04).
- B063 cookie flags (live audit): `ai_access_token` HttpOnly/Secure/SameSite=Lax,
  Path=/, 900 s; `ai_refresh_token` Path=/api/v1/auth, 30 days; CSRF token and
  session hint not HttpOnly by design. Consistent with §3; the design doc does
  not specify cookie flags. Note from the audit: the login response body also
  carries both tokens (bearer flow), so the B053 CSP matters.
- B065 error leakage (live audit): standard error envelope with request id, no
  traceback/path/library/SQL text. Consistent with §10/§11.
- Audit-log integrity (pentest checklist, automated): `ai_app_user` cannot
  UPDATE/DELETE `audit_events`; a trigger blocks even the owner. Consistent
  with §10 ("Protect audit data from agent modification"); the design doc does
  not state append-only.
- `/metrics` returns 401 without a session in production
  (`A30_PROMETHEUS_PUBLIC=0` set live); `/docs` and `openapi.json` are disabled
  in production (404) — pentest checklist, verified 2026-12-05. Consistent with
  §2/§3 least-privilege posture; not mentioned in this file.

### Differences between this design doc and the live state

1. User deletion controls (§7) vs. no self-delete endpoint. §7 promises user
   "review, correction, export, deletion, and retention controls", but the
   pentest checklist (Known gaps) states user self-delete (`DELETE /api/v1/me`)
   does not exist yet, held per B067. What exists is the admin delete-account
   route (owner-tier only, purges or fails loudly). Open item: record the
   self-delete gap here, or in the checklist, when B067 lands; do not present
   §7 as fully implemented until then.
2. Revocation (§3) vs. stateless access tokens. §3 says "Revocation invalidates
   sessions/keys", but the pentest checklist (Known gaps) states access tokens
   are stateless: a stolen access token works until it expires (900 s per
   B055). Open item: note the mid-life revocation limit for bearer access
   tokens; the 900 s lifetime is the mitigation.
3. Deletion propagation (§7) vs. retained records. §7 says propagate deletion
   to indexes, caches, and replicas "within a defined service window", but the
   pentest checklist (Known gaps) states `audit_events` is append-only and is
   kept after account deletion (rows hold only opaque ids), and backups keep
   deleted accounts until they rotate out. Open item: name the audit-log and
   backup-retention exceptions and the rotation window.
4. Secure transport (§8) vs. cleartext exception in the release APK. §8
   requires secure transport, but the pentest checklist (Known gaps) states the
   localhost and 10.0.2.2 cleartext exception ships in the release APK network
   config. This also sits uneasily with checklist manual item 9 ("confirm no
   cleartext traffic"). Open item: owner decision on keeping the exception.
5. Tenant isolation (§3/§11) vs. login-path exception. The checklist requires
   RLS on every table with `tenant_id`, but records (Known gaps) that
   `ai_app_user` has full DML on users, tenants, and a few identity tables
   with no RLS, needed for login. Open item: name this exception in the
   design doc; it is currently unstated.
6. Dependency/container validation (§11) vs. pin strength. The checklist
   (Known gaps) states Python requirements are pinned but not hash-locked,
   and base images are pinned by tag, not by digest
   (nginx:1.27-alpine, node:20-alpine, python:3.11-slim). Open item: record
   the pin level; §11 validation does not claim hash/digest locking, so this
   is a precision gap, not a contradiction.
7. MFA (§3) is unverified in the live sources. §3 requires MFA for privileged
   administration and sensitive approvals; neither the live audit nor the
   pentest checklist records an MFA check. Open item: verify live or mark as
   design-only. Not a contradiction — absence of evidence, not evidence of
   absence.
8. Login throttling is absent from this file and is described differently by
   the two live sources. The checklist (automated tests plus manual item 6)
   records per-IP/per-email throttles and says a live 429 with Retry-After was
   verified 2026-12-05; the live audit says rate-limit brute force (B054) was
   "not covered" live, kept off on purpose to avoid locking the throwaway
   account. Open item: reconcile which live check actually ran before citing
   either; this file itself says nothing about throttling.
9. Checklist manual item 8 presupposes the missing endpoint. Manual item 8
   says to test account deletion via `DELETE /me` on a throwaway account, but
   Known gaps in the same file says `DELETE /api/v1/me` does not exist yet
   (see difference 1). Open item: fix or annotate manual item 8 in the
   checklist; no change made here because the checklist is outside this
   task's file.
10. Staleness pointer. This file is dated 2026-11-29 ("Consolidated design
    baseline") and §11 calls for "scoped penetration testing before
    production", but it does not reference the pentest checklist or the
    2026-12-05 live audit, which are the current evidence. Open item: add a
    pointer to those two docs when the file is next revised (not done here:
    no policy/content change in this task).

### Second pass (2026-12-05)

Task 223 (batch 7, branch `muse/p3-security-root-doc`): re-checked every claim
in the Task 96 notes above against the live files at main HEAD
`3211453d5c753d526fcda68ad92e732c86bda4cf` (fetched 2026-12-05 ~11:30 +03) and
against the implementation tree at the same HEAD. One policy sentence was
corrected (§9, see finding 3); the rest of the policy text is unchanged. No
code was changed. No Arabic strings in this file; the `arCopy.test.ts` tanwin
rules do not apply here.

#### Re-verification of the Task 96 notes

- B052/B053/B055/B059/B060/B061/B063/B065: all match the current
  `Implementation/AI-Platform/docs/LIVE_AUDIT_2026-12-05.md` (unchanged since
  the first pass).
- Audit-log integrity, `/metrics` 401, `/docs` and `openapi.json` 404: all match
  the current `Implementation/AI-Platform/docs/PENTEST_CHECKLIST.md`.
- Differences 1, 2, 3, 5, 6, 8, 9, 10 from the first pass are still open and
  still accurate against the current checklist.
- Difference 4 (cleartext exception) is superseded by code — see finding 1.
- Difference 7 (MFA) is strengthened by code search — see finding 2.
- The root `SECURITY.md` (header link `../../SECURITY.md`) still exists at HEAD
  (HTTP 200). All four reference links at the end of §11 return HTTP 200
  (OWASP ASVS, OWASP MASVS, OWASP API Security Top 10, Android security best
  practices).

#### New findings, checked against code at HEAD 3211453d

1. Cleartext exception is debug-only, not release (corrects difference 4).
   `apps/android/app/src/main/res/xml/network_security_config.xml` (release):
   `cleartextTrafficPermitted="false"`, comment "no cleartext anywhere". The
   localhost / 10.0.2.2 / 127.0.0.1 exception lives only in
   `apps/android/app/src/debug/res/xml/network_security_config.xml`, comment
   "This overlay never ships in a release APK". `apps/android/app/build.gradle.kts`
   throws unless the release `A30_API_BASE_URL` starts with `https://`. So §8
   "Require secure transport" is consistent with the release build; the
   checklist Known gap ("exception ships in the release APK") is stale at this
   HEAD and needs correcting in the checklist itself (outside this file, not
   changed here). Not build-verified: no build was run in this task.
2. MFA (§3) has a flag and a UI badge but no enforcement in code. `mfa_enabled`
   exists (`apps/api/app/db.py:49`, DEFAULT 0), is read into the profile
   response (`apps/api/app/main.py:1533`) and shown as on/off
   (`apps/web/src/subscriber/SubscriberProfileSettings.tsx:69-70`,
   `translations.ts` subProfileMfaOn/Off). No code path ever sets it to 1 and
   no TOTP / enrolment / verification endpoint or login-time check exists (no
   `mfa_enabled = 1` / `SET mfa_enabled` anywhere; no MFA route in
   `openapi.yaml` or `API_REFERENCE.md`). The badge can therefore only show
   "off" today. §3 "require MFA..." stays a design requirement; it is not
   implemented, not merely unverified.
3. SOC three-agent team (§9) is a target model, not a running one. SOC tables
   exist (`migrations/versions/0007_p8_defensive_soc.py`: authorized_assets,
   detection_rules, security_events, security_incidents, incident_responses),
   but no Cyber Defense / Security Auditor / Incident Response agent code
   exists in `apps/`, `packages/` or `services/`, and
   `docs/POST_V1_PLAN.md` (M10) frames the auditor role, incident playbooks
   and rehearsal as post-v1 work (6–10 days). §9's opening sentence was
   corrected in this pass from "operates continuously" to "is the target
   operating model", so it no longer reads as a current-state claim.
4. VirtualDisplay (§8) is design-only. Zero hits in the whole implementation
   tree; only design docs mention it. Shizuku, by contrast, has code backing
   (`packages/domain/domain/intent.py`, `contracts/__init__.py`,
   `openapi.yaml` `shizuku_available`, `migrations/versions/0002_...`).
5. Encryption (§7) is partly backed. Integration OAuth tokens are encrypted at
   rest via Fernet (`apps/api/app/services/crypto_vault.py`,
   `encrypt_secret` / `decrypt_secret`; used in `apps/api/app/main.py:5375-5376`
   and `5452-5453`). No evidence was found for encryption of memory rows or
   of backups beyond this; that part of §7 stays design-only.
6. Model routing records (§6) are mostly backed. `usage_records` records
   provider, model, tokens in/out and cost (`apps/api/app/db.py:638-653`,
   `migrations/versions/0002_p1_rls_and_core_tables.py:165`), with
   `agent_key` / `task_id` as the purpose proxy. Data class and latency are
   not columns there, so those two fields of §6 stay design-only.
7. Skill approval (§5) is backed; signing is not. `skill_versions.py` has an
   approval workflow (`approval_status` published/disabled, `skill:approve`
   permission, `approved_by` / `approved_at`). No cryptographic signature
   check on skill artifacts was found.
8. Device task envelopes (§8) are partly backed. Commands expire
   (`device_command_policy.py`: `expire_due_commands`, `expires_at`) and only
   allowlisted kinds can be queued (`COMMAND_ALLOWLIST`); no signed-envelope /
   HMAC mechanism was found in the device code.

Open items carried forward: differences 1, 2, 3, 5, 6, 8, 9, 10 from the first
pass, plus findings 2, 3, 4, 5, 6, 7, 8 above (MFA enforcement, SOC agents,
VirtualDisplay, memory/backup encryption, model-record data class and latency,
skill signing, envelope signing), plus the stale cleartext gap line in the
pentest checklist (finding 1 — the fix belongs in that file).
