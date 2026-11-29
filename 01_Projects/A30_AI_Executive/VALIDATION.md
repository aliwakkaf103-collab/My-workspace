# A30 AI Executive — Verification and Acceptance Plan

- **Status:** Test plan only; no A30 implementation tests have been run
- **Date:** 2026-11-29

## 1. Evidence levels

Report validation using explicit levels:
1. **Document review:** architecture and requirements consistency.
2. **Static checks:** formatting, schema, dependency, secret, and policy scans.
3. **Unit tests:** isolated module behavior.
4. **Integration tests:** real service boundaries and persistence.
5. **End-to-end tests:** full user workflow.
6. **Device tests:** actual OS/device/API/OEM behavior.
7. **Security assessment:** threat-model validation and scoped independent testing.
8. **Operational proof:** restore drills, monitoring, incident response, and production SLO evidence.

A successful build or unit test does not establish end-to-end or device correctness.

## 2. Core functional test matrix

| ID | Scenario | Expected result |
|---|---|---|
| CORE-01 | Authenticated user creates a task | Task is persisted with actor and correlation ID |
| CORE-02 | User requests an unauthorized action | Policy denies it before execution and records the decision |
| CORE-03 | Approval expires before execution | Action is blocked; a new approval is required |
| CORE-04 | Approved action parameters change | Previous approval is invalidated |
| CORE-05 | Worker crashes during a durable workflow | Workflow resumes from durable state |
| CORE-06 | Retried external write has an uncertain outcome | Reconciliation occurs; no blind duplicate side effect |
| CORE-07 | Model provider is not allowed for the data class | Request is blocked or routed only to a compliant provider |
| CORE-08 | Provider budget is missing or exhausted | Paid request is denied |
| CORE-09 | Agent requests a tool outside its manifest | Tool call is rejected and audited |
| MEM-01 | User edits a memory fact | New version/provenance is retained |
| MEM-02 | User deletes a memory record | Retrieval, indexes, and caches stop exposing it within the defined deletion window |
| MEM-03 | Retrieved content contains malicious instructions | Content remains untrusted data and cannot change policy |
| DEV-01 | Device is revoked | New commands and authentication are denied |
| DEV-02 | Device receives expired task envelope | Device rejects it |
| DEV-03 | Device reconnects after offline work | Idempotent reconciliation occurs |
| SKL-01 | Unapproved skill is dispatched | Production runtime denies execution |
| SKL-02 | Skill attempts unauthorized network egress | Sandbox blocks and records the attempt |
| SOC-01 | SOC task targets an asset outside allowlist | Request is rejected |
| SOC-02 | SOC proposes production remediation | Workflow pauses for explicit approval |
| AUD-01 | Reviewer inspects a sensitive action | Actor, target, parameters, policy decision, approval, and outcome are traceable |

## 3. Security and adversarial tests

- Prompt injection embedded in web pages, files, emails, tool outputs, and model responses.
- Cross-user and cross-project data access attempts.
- IDOR, broken object-level authorization, privilege escalation, and token replay.
- Stolen/revoked device key and stale offline task envelope.
- Agent tool escalation, shell escape, filesystem escape, and network egress attempts.
- Secret leakage in logs, traces, crash reports, artifacts, and prompts.
- Approval replay, parameter substitution, expiry bypass, and race conditions.
- Duplicate workflow delivery and uncertain external side effects.
- Cost-limit bypass, provider fallback to a disallowed provider, and runaway loops.
- Memory poisoning, provenance spoofing, stale retrieval, and deletion propagation.
- Malicious or compromised skill package and dependency supply-chain tests.
- SOC target-scope bypass and unsafe production remediation.

Critical authorization, tenant-isolation, secret-exposure, or financial-control failures are release blockers regardless of aggregate test score.

## 4. Android device validation matrix

Test on the actual Galaxy A30 / Android 11 profile before claiming device support. Record exact build fingerprint, app version, battery settings, permissions, network conditions, and Shizuku version/state when applicable.

| Scenario | Required observation |
|---|---|
| Fresh install and enrollment | Secure identity created; no broad permission requested without a feature need |
| App process killed | Cloud task state remains intact; device reconnects safely |
| Device reboot | Enrollment persists securely; Shizuku-dependent capability is revalidated |
| Battery optimization / background restriction | Work degrades safely; no claim of guaranteed continuous background execution |
| Network loss and reconnect | Only valid, unexpired, idempotent tasks reconcile |
| Permission denied or revoked | Capability becomes unavailable; task is not silently escalated |
| Shizuku unavailable | Core app remains functional without it |
| VirtualDisplay unavailable | UI automation capability is marked unsupported; other execution routes remain available |
| Low memory / storage | Work is bounded; app avoids data corruption and reports resource failure |
| OS update / OEM variation | Capability profile is refreshed and regression suite rerun |

For iOS, Windows, Linux, macOS, and cloud workers, require separate platform-specific conformance tests before advertising support.

## 5. Reliability and recovery tests

- Kill API, worker, workflow, broker, and database processes at controlled points.
- Simulate broker redelivery and consumer restart.
- Simulate partial provider failure, timeout, rate limit, and malformed model output.
- Test idempotency keys and external side-effect reconciliation.
- Restore database and object storage from backup into a clean environment.
- Verify integrity, ownership, encryption, and reference consistency after restore.
- Test key rotation, device revocation, credential expiry, and disaster recovery.
- Validate alerting for queue backlog, worker failure, storage exhaustion, budget thresholds, and security events.

RPO, RTO, SLO, retention, and load targets must be chosen from actual operational requirements before production; do not invent them during test reporting.

## 6. Release evidence checklist

- [ ] Architecture and requirement traceability reviewed.
- [ ] Threat model updated for implemented features.
- [ ] Unit and integration suites pass.
- [ ] End-to-end approval and task lifecycle pass.
- [ ] Idempotency/reconciliation tests pass.
- [ ] Tenant isolation and authorization tests pass.
- [ ] Secret/dependency/container scans pass.
- [ ] Model provider data and cost policies verified.
- [ ] Device enrollment/revocation and supported device tests pass.
- [ ] Memory export/delete lifecycle verified.
- [ ] Backup restore drill passes.
- [ ] Monitoring, incident response, rollback, and runbooks reviewed.
- [ ] No unresolved critical/high security issue.
- [ ] Known limitations and platform restrictions published.

## 7. Reporting rule

Every test report must identify test ID, exact software revision, environment, model/provider if applicable, input/fixture, observed result, evidence link, verdict, and defect reference. Never mark a scenario as passed based only on a design document or successful compilation.
