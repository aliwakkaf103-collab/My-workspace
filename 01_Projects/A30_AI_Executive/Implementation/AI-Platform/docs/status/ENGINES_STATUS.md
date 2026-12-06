# Engines status

Status date: 2026-12-05. Checked against the code at base commit a0ebc176,
in `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`. The engine
list is section 3 of `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`
(the 25-engine table). "Code" means at least one supporting code module
exists for the engine as named; it does not mean the whole engine is
finished. "Partial" means some named capability has code and some has none.
"None" means no code module exists for the engine as named.

| # | Engine | Status | File(s) |
|---|---|---|---|
| 01 | Central Intelligence Core | Code | `apps/api/app/services/planner.py` (build_execution_plan, replan_on_failure), `apps/api/app/services/knowledge.py` (recall_memories) |
| 02 | Agent Orchestration Engine | Code | `apps/api/app/agent_registry.py` (supervisor_scan, evaluation gate), `apps/api/app/agent_definition_ops.py`, `apps/worker/worker/agents.py` |
| 03 | Task Lifecycle Manager | Code | `apps/api/app/main.py:2523` (create task route), `apps/worker/worker/queue.py`, `apps/api/app/services/plan_subtasks.py`, `apps/api/app/services/task_tree.py` |
| 04 | A30 Execution Engine | Code | `apps/api/app/device_command_policy.py` (command-kind allowlist), `apps/api/app/device_pairing.py`, `apps/api/app/envelope.py` |
| 05 | Permission & Governance Engine | Code | `apps/api/app/roles.py`, `apps/api/app/tiers.py`, `apps/api/app/services/plan_gate.py`, approvals and audit routes in `apps/api/app/main.py` |
| 06 | Memory & Knowledge Core | Code | `apps/api/app/services/memory_curation.py`, `memory_dedupe.py`, `memory_provenance.py`, `memory_retention.py`, `memory_export.py`, `apps/api/app/services/knowledge.py` |
| 07 | Knowledge Research & Intelligence | Partial | Has: `apps/api/app/services/knowledge.py` (hybrid_knowledge_search), `apps/api/app/knowledge_citations.py`. Missing: source discovery, contradiction detection, stale-knowledge refresh — no module found |
| 08 | Proactive Intelligence & Autonomous Operations | Partial | Has: `apps/api/app/services/security_digest.py`, `apps/api/app/services/monitors.py` (run_monitors). Missing: autonomous delegated actions — no module found that performs them |
| 09 | Model Intelligence & Model Gateway | Code | `apps/api/app/config.py:88-93` (provider keys), `apps/api/app/usage_purpose.py` (tracked_generate), chat router used in `apps/api/app/main.py:2832, 3224` |
| 10 | AI Evaluation & Quality Assurance | None | No benchmark, hallucination-check, or evaluation module found; searches for `benchmark`, `hallucination` return nothing |
| 11 | API & Integration Intelligence | Partial | Has: `apps/api/app/main.py:4398-4450` (list/connect/revoke integrations), `apps/api/app/providers/oauth.py`. Missing: webhook processing and schema mapping — no module found |
| 12 | Communication & Digital Interaction | Code | `apps/api/app/main.py:1937-1989` (contacts routes), conversations routes, `apps/api/app/services/transactional_mail.py`, `apps/api/app/services/mail_inbound_summary.py` |
| 13 | Digital Identity & Reputation | None | No `reputation` module found. Identity exists only as auth plumbing (Google sign-in, sessions, tiers); no profiles, disclosure, or reputation signals |
| 14 | Project & Business Intelligence | Partial | Has: projects screens and API. Missing: the business half — searches for `opportunity` and `market` return nothing |
| 15 | Financial Intelligence & Resource Governance | Code | `apps/api/app/services/budget.py` (budgets, spend checks), `apps/api/app/cost_forecast.py`, `apps/worker/worker/cost_attribution.py` |
| 16 | Monitoring, Observability & Reliability | Code | `apps/api/app/observability.py`, `apps/api/app/services/monitors.py`, `apps/api/app/readiness.py`. Note: monitors are switched off in production — see `docs/status/MONITORS_STATUS.md` |
| 17 | Cybersecurity / A30 Cyber Defense | Code | `apps/worker/worker/soc_agent.py` (classify_event_mitre, ingest_security_event, correlate_incident), `apps/api/app/services/security_digest.py` |
| 18 | Privacy, Data Governance & Digital Rights | Partial | Has: `apps/api/app/services/memory_retention.py`, `conversation_retention.py`, `credential_sweep.py`, `docs/DATA_SAFETY.md`. Missing: a general consent or data-lineage module — "consent" in code is only the Google OAuth consent flow |
| 19 | File, Document & Digital Asset Intelligence | Partial | Has: `apps/worker/worker/documents.py`, `apps/api/app/documents_reindex.py`, `apps/api/app/document_cascade.py`. Missing: OCR — no OCR code found |
| 20 | User Experience & Human Interaction | Code | `apps/web/src/App.tsx` and the screens under `apps/web/src/screens/` |
| 21 | Scheduling, Calendar & Time Intelligence | None | No `schedul` module found. Calendar access is a read-only spike only: `apps/api/app/services/calendar_readonly.py` |
| 22 | Operations & Maintenance Engineering | Code | `apps/api/app/backup_status.py`, `scripts/neon_backup.py`, `apps/worker/worker/main.py`, `docs/DISASTER_RECOVERY.md` |
| 23 | Legal, Compliance & Platform Policy | None | No legal/policy engine code. Terms and privacy live only as static web pages; the only `legal` match in code is a test for those pages |
| 24 | Knowledge-to-Action & Decision Governance | None | No dedicated module. The nearest fragments (`plan_gate`, `task_review`) cover approval gating, not converting verified knowledge into decisions |
| 25 | Human Control & Transparency | Partial | Has: approvals, `apps/api/app/audit_export.py`, memory and conversation export, owner account deletion. Missing: an emergency stop — no `emergency` module or route found |

## Counts

- Code: 13 engines (01, 02, 03, 04, 05, 06, 09, 12, 15, 16, 17, 20, 22).
- Partial: 7 engines (07, 08, 11, 14, 18, 19, 25).
- None: 5 engines (10, 13, 21, 23, 24).

That is 13 with code, 7 partial, 5 with none, out of 25.
