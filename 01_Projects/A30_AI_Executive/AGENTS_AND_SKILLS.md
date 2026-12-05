# A30 AI Executive — Agent Registry, Skill Foundry and Self-Development

- **Status:** Consolidated design specification
- **Date:** 2026-11-29

## 1. Agent operating model

A30 uses one Central Intelligence Core and an orchestrated team of specialist agents. Agents are bounded workers, not independent authorities. The Core sets goals and plans; the Governance Engine authorizes; the Task/Agent engines dispatch; the executor performs; QA verifies.

A30 may create subordinate agents when a capability gap exists, but a new agent remains disabled or sandboxed until its manifest, security checks, permissions, tests, and required approval are complete.

## 2. Initial agent families

| Agent | Responsibility | Default access |
|---|---|---|
| Executive Coordinator | Coordinate plans, priorities, delegation, and synthesis | Task metadata and approved project context |
| Programming / Development | Build and maintain software and technical artifacts | Isolated workspaces, approved repositories and build tools |
| Research | Search and collect evidence-backed information | Approved public/connected sources |
| Analysis | Compare options, inspect data, and produce findings | Task-scoped datasets |
| Project Management | Track plans, dependencies, milestones, risks, and handoffs | Project/task records |
| Business & Opportunities | Research opportunities, model business cases, track delivery and outcomes | Approved business/project data |
| Phone & Device | Execute supported actions on enrolled devices | Capability- and task-scoped device grants |
| File & Document | Parse, organize, transform, and generate authorized files | Explicit file/workspace scopes |
| Communication | Draft and send authorized communications under the communication policy | Per-channel and per-recipient scopes |
| Cyber Defense | Defensive monitoring and authorized security testing | Explicit asset allowlist and test scope |
| Security Auditor | Independently review controls, findings, and Cyber Defense actions | Read-only audit/evidence access by default |
| Incident Response | Investigate, contain, preserve evidence, and coordinate recovery | Incident-scoped response grants |
| QA / Evaluation | Validate outputs, run regression tests, and assess agent/skill quality | Test fixtures and isolated environments |
| Integration Engineer | Build, test, and maintain API/connectors | Sandbox first; production connector scopes only after approval |

The registry may add specialist agents for new domains. This table is the baseline roster, not a closed list.

## 3. Agent manifest contract

Every agent version must declare:

- Stable agent ID, name, version, owner, and purpose.
- Role, capabilities, input schema, output schema, and supported languages.
- Allowed tools, APIs, data classifications, destinations, and network egress.
- Permission profile and maximum delegation scope.
- Memory scope and retention.
- Resource quotas: CPU, memory, runtime, concurrency, model spend, and storage.
- Timeout, retry, cancellation, and compensation behavior.
- Required approvals and prohibited actions.
- Dependencies, software bill of materials, and integrity digest.
- Test suite, evaluation score, release status, and rollback target.

An agent cannot self-approve, alter its manifest permissions, change governance policy, or delegate authority it does not possess.

## 4. Agent lifecycle

1. Need/capability gap detected.
2. Search for an existing approved agent or skill first.
3. Draft a manifest and implementation proposal.
4. Assign a unique identity and least-privilege sandbox.
5. Build in an isolated environment without production secrets.
6. Run static, dependency, secret, policy, behavior, and adversarial tests.
7. Evaluate task quality, resource use, and safety.
8. Present the purpose, permissions, evidence, risks, and rollback plan.
9. Activate only after the required approval.
10. Monitor, version, suspend, revoke, replace, or roll back as needed.

## 5. Coordination and conflict handling

- The Task Orchestrator assigns bounded subtasks with explicit acceptance criteria.
- Agent messages use structured contracts and carry task/correlation IDs.
- Agents share only task-relevant data; they do not share ambient credentials.
- The Supervisor detects timeouts, low confidence, inconsistent outputs, and repeated failures.
- Conflicting results are returned to the Core for evidence-based resolution; critical security disagreements are escalated to the independent Security Auditor.
- Parallelism is allowed only for independent tasks or tasks with explicit dependency control.
- A starting concurrency limit is configurable and measured; it is not hard-coded as a permanent limit.

## 6. Security team — three independent roles

### Cyber Defense Agent
- Continuous defensive monitoring of explicitly authorized assets.
- Threat intelligence, attack-surface inventory, vulnerability triage, configuration review, and scoped security tests.
- Propose and validate low-risk fixes in isolated environments.
- No third-party scanning or testing without explicit authorization.
- No stealth, credential theft, persistence, destructive payloads, or unauthorized access.

### Security Auditor
- Independent review of Cyber Defense scope, findings, evidence, permissions, and remediation proposals.
- Verify that controls work and that the first security agent does not self-certify.
- Read-only by default; may block or escalate a finding through Governance but cannot silently change production.

### Incident Response Agent
- Triage incidents, preserve evidence, assess scope, and coordinate containment/recovery.
- Revoke compromised sessions or isolate authorized assets only within pre-approved response playbooks.
- Production-impacting containment and configuration changes require the applicable approval unless a narrowly defined emergency playbook has been explicitly authorized.
- Maintain incident timeline, actions, evidence, and post-incident review.

All three report to the Security Operations Center, with independent logs and role boundaries.

## 7. Skill Foundry

Skill Foundry creates reusable capabilities, tools, and procedures. It must prefer existing approved tools before building a new skill.

### Skill lifecycle

1. Discover a missing capability.
2. Research existing libraries and integrations.
3. Draft skill manifest and threat model.
4. Build a version in a sandbox.
5. Scan source, dependencies, licenses, secrets, and network behavior.
6. Run functional, regression, adversarial, and resource tests.
7. Review the exact permissions and data scopes requested.
8. Produce an evidence report and immutable artifact digest.
9. Request approval before activation.
10. Deploy the approved version, monitor it, and retain rollback.
11. Revoke or roll back immediately when policy or quality thresholds fail.

### Required skill metadata

Skill ID, version, description, owner, entry point, input/output schemas, dependencies, tools, permission profile, data classifications, network egress, resource quotas, tests, evaluation evidence, approval ID, artifact digest, and rollback version.

A skill cannot self-activate or increase its permissions after approval. Material changes require a new version and renewed approval.

## 8. Self-Development Lab

The Lab is a non-production environment for:
- model/provider comparisons;
- agent and skill experiments;
- code changes and prototypes;
- performance and resource optimization;
- regression and security testing;
- compatibility testing across devices and APIs.

Production data and credentials are excluded by default. Any required test data must be synthetic or explicitly approved and minimized. Promotion requires test evidence, security review, approval where required, staged rollout, monitoring, and rollback.

## 9. Agent and skill data entities

Canonical entities include:
- agents, agent_versions, agent_capabilities, agent_permissions;
- agent_assignments, agent_messages, agent_evaluations;
- skills, skill_versions, skill_dependencies, skill_permissions;
- skill_tests, skill_approvals, skill_deployments, skill_rollbacks;
- development_proposals, development_runs, evaluation_results;
- sandbox_runs, artifacts, audit_events.

## 10. Acceptance requirements

- An agent cannot call a tool outside its manifest or task grant.
- A new agent or skill cannot run in production before approval.
- An agent cannot grant itself or another agent broader privileges.
- Malicious or non-compliant skill packages are rejected or isolated.
- Agent failures do not corrupt task state or duplicate external side effects.
- The Security Auditor can independently inspect Cyber Defense evidence.
- A revoked agent/skill cannot receive new tasks or use active credentials.
- Every production activation has a version, digest, tests, approval reference, and rollback path.
