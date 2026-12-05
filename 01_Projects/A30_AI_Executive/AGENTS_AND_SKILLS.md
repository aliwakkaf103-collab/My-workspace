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

## Review notes (2026-12-05)

Review of `AGENTS_AND_SKILLS.md` against live `main` (base commit 68c3855 per task brief).
No body text was rewritten; findings are listed here. Sources were checked live on
2026-12-05 before any finding was recorded. No Arabic wording was changed: this file
contains no Arabic strings, and `apps/web/src/i18n/arCopy.test.ts` was read first
(it governs `translations.ts` Arabic copy only).

### 1. Unclear sentences (suggested wording, not applied)

- §1 "the Task/Agent engines dispatch" — there is no component called "Task/Agent
  engines". The canonical names are "Task Orchestrator" (`ARCHITECTURE.md` §3) and
  "Agent Orchestration Engine" (`MASTER_ARCHITECTURE.md` engine 02). Suggested:
  "the Task Orchestrator and the Agent Orchestration Engine dispatch".
- §1 "the Governance Engine authorizes" — the canonical name is "Permission &
  Governance Engine" (`MASTER_ARCHITECTURE.md` engine 05; `ARCHITECTURE.md` §3 calls
  the service "Permission & Approval Service"). Suggested: "the Permission &
  Governance Engine authorizes".
- §5 "The Supervisor detects timeouts, low confidence, inconsistent outputs, and
  repeated failures." — "Supervisor" is not defined anywhere in this file. In the
  design docs the supervision function belongs to the Agent Orchestration Engine
  (`MASTER_ARCHITECTURE.md` engine 02: "supervise"). In the implementation it exists
  as the `supervisor_findings` table (`migrations/versions/0037_agent_registry_m7.py`)
  and the "Agent oversight" panel (`apps/web/src/i18n/translations.ts`,
  `supPanelTitle` / `supPanelFindings`). Suggested: name it "the Supervisor
  (supervision function of the Agent Orchestration Engine)" on first use.
- §6 "the first security agent does not self-certify" — the antecedent is unclear.
  It means the Cyber Defense Agent, the first of the three roles listed in §6.
  Suggested: "the Cyber Defense Agent does not self-certify".

### 2. Named agents and skills — existence check (live main)

- Central Intelligence Core — exists in design docs (`ARCHITECTURE.md` §2/§3;
  `MASTER_ARCHITECTURE.md` engine 01). No single code module of that name.
- Task Orchestrator — exists (`ARCHITECTURE.md` §3); see renamed list for the
  `MASTER_ARCHITECTURE.md` name.
- Supervisor — exists in implementation (`supervisor_findings` table, migration 0037;
  "Agent oversight" panel, `translations.ts` `supPanel*` keys). Not named in
  `ARCHITECTURE.md` / `MASTER_ARCHITECTURE.md` / `REQUIREMENTS.md`.
- Security Auditor, Incident Response Agent, Security Operations Center — named in
  `REQUIREMENTS.md:30`; no matching module found in `apps/api/app/services/`.
- Cyber Defense — exists as engine 17 "Cybersecurity / A30 Cyber Defense"
  (`MASTER_ARCHITECTURE.md`) and "Cyber Defense / SOC" (`ARCHITECTURE.md` §3).
- Skill Foundry — exists: `ARCHITECTURE.md` §3, `REQUIREMENTS.md:27` and
  `REQUIREMENTS.md` FR-14, and in the web UI (`apps/web/src/foundry/SkillFoundryPanel.tsx`).
- Self-Development Lab — named in `REQUIREMENTS.md:27` and FR-14; merged with Skill
  Foundry in `ARCHITECTURE.md` §3 (see renamed list).
- §2 baseline roster (14 specialist agents) — design-only. The live agent catalog
  (`apps/api/app/services/agent_presets.py`) has only four presets: Planner,
  Researcher, Writer, Reviewer. Only "Research" has a near-match (preset "Researcher").
  The file itself states the table "is the baseline roster, not a closed list", so
  this is a design/implementation gap, not an error in the file.
- §9 data entities — confirmed in `DATA_AND_API_CONTRACTS.md` ("Agents and skills"
  section): agents, agent_versions, agent_capabilities, agent_permissions,
  agent_assignments, agent_messages, agent_evaluations, skills, skill_versions,
  skill_dependencies, skill_tests, skill_approvals, skill_deployments; `audit_events`
  appears in the same file's security section. Live code uses `agent_definitions`
  (migration 0001, per the 0037 docstring) as the registry table, not `agents`.
  Not in `DATA_AND_API_CONTRACTS.md`: skill_permissions, development_proposals,
  development_runs, evaluation_results, sandbox_runs, artifacts (the file lists
  `task_artifacts` instead). Missing from §9 but present in code: `supervisor_findings`
  (migration 0037).

### 3. Renamed names (doc name -> canonical / live name)

- Governance Engine -> Permission & Governance Engine (`MASTER_ARCHITECTURE.md` engine 05)
- Task/Agent engines -> Task Orchestrator + Agent Orchestration Engine
  (`ARCHITECTURE.md` §3; `MASTER_ARCHITECTURE.md` engine 02)
- Task Orchestrator -> Task Lifecycle Manager (`MASTER_ARCHITECTURE.md` engine 03;
  same responsibility, different name)
- Supervisor -> supervision function of the Agent Orchestration Engine
  (`MASTER_ARCHITECTURE.md` engine 02); implemented as `supervisor_findings` and the
  "Agent oversight" panel
- QA / Evaluation -> AI Evaluation & Quality Assurance (`MASTER_ARCHITECTURE.md` engine 10)
- Integration Engineer -> API & Integration Intelligence (`MASTER_ARCHITECTURE.md` engine 11)
- File & Document -> File, Document & Digital Asset Intelligence
  (`MASTER_ARCHITECTURE.md` engine 19)
- Business & Opportunities; Project Management -> Project & Business Intelligence
  (`MASTER_ARCHITECTURE.md` engine 14)
- Communication -> Communication & Digital Interaction (`MASTER_ARCHITECTURE.md` engine 12)
- Phone & Device -> Execution & Device Engine / Device Agent (`ARCHITECTURE.md` §3;
  `MASTER_ARCHITECTURE.md` §2)
- Research -> Knowledge Research & Intelligence (`MASTER_ARCHITECTURE.md` engine 07);
  live preset is "Researcher" (`agent_presets.py`)
- Skill Foundry + Self-Development Lab -> "Skill Foundry / Development Lab", one merged
  row (`ARCHITECTURE.md` §3)
- Security Operations Center -> "Cyber Defense / SOC", one merged row (`ARCHITECTURE.md` §3)
- skill_rollbacks (§9) -> rollback_records (`DATA_AND_API_CONTRACTS.md`)
- agents (§9 entity) -> agent_definitions table (migrations 0001, per 0037 docstring)

### 4. Open items

- Owner decision needed: which canonical name wins for the §1 dispatch sentence and
  for "Governance Engine" — `ARCHITECTURE.md` is canonical over `MASTER_ARCHITECTURE.md`
  per that file's own header, but `ARCHITECTURE.md` §3 uses "Permission & Approval
  Service" while `MASTER_ARCHITECTURE.md` uses "Permission & Governance Engine".
- The §2 roster vs the live four-preset catalog (Planner, Researcher, Writer, Reviewer)
  is a design/implementation gap for the lead to confirm, not a wording fix.
- GitHub API was rate-limited at check time (limit 0 remaining, reset 08:15 UTC
  2026-12-05), so existence checks used raw file fetches and GitHub web tree pages
  instead of the API tree; no `git clone` was used.
