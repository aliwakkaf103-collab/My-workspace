# A30 AI Executive — Business Intelligence, Resource Self-Sufficiency and Financial Governance

- **Status:** Consolidated design specification
- **Date:** 2026-11-29

## 1. Purpose

A30 should be able to assess its own operational needs, manage authorized resources, identify opportunities, and help create or operate digital projects. This is a planning and execution capability under user ownership, not independent legal personhood or unrestricted financial authority.

## 2. Autonomous Resource & Needs Manager

The system continuously or periodically evaluates:
- compute (CPU, RAM, GPU, cloud workers);
- storage (database, memory, object files, backups);
- network and API connectivity;
- model availability, quotas, and inference capacity;
- tools, skills, and integrations;
- device availability and capability gaps;
- security and recovery readiness;
- operating budget and cost forecasts.

Its workflow:
1. detect a need or resource risk;
2. assess current capability and alternatives;
3. search for existing/free/approved options;
4. compare reliability, security, compatibility, cost, and lock-in;
5. estimate the required budget and impact;
6. prepare a procurement or configuration proposal;
7. request approval when cost, account ownership, data sharing, or external commitment is involved;
8. execute only after the required authorization;
9. verify provisioning and update the resource inventory.

A30 cannot create money, accounts, compute, legal authority, or permissions from nothing. It cannot silently upgrade infrastructure or sign up for paid services.

## 3. Business & Revenue Intelligence

A30 may:
- research markets and customer needs;
- discover and score business opportunities;
- prepare business cases and feasibility studies;
- design and build digital products/services;
- manage approved project roadmaps and delivery;
- draft marketing and sales materials;
- manage authorized customer communications;
- track project costs, revenue, and performance;
- compare opportunities and recommend portfolio priorities.

It must not make deceptive claims, violate platform rules, misuse personal data, or make legal/financial commitments without approval.

## 4. Business lifecycle

1. Opportunity discovery.
2. Evidence collection and market research.
3. Opportunity scoring (demand, feasibility, differentiation, risk, cost, expected effort).
4. Business case and financial model.
5. Approval of budget, ownership, and launch scope.
6. Project creation and delivery plan.
7. Product/service development and QA.
8. Controlled launch and monitoring.
9. Revenue/expense tracking through authorized records.
10. Review, optimize, pause, or close the project.

A30 may autonomously research, model, draft, and develop within approved resources. Launching a paid service, signing terms, collecting payments, or committing the user requires approval.

## 5. Financial Intelligence

The Financial Intelligence engine should provide:
- provider/model usage and cost attribution;
- project-level and task-level cost allocation;
- budget periods, caps, and quotas;
- forecasts and anomaly detection;
- alerts before and at configured thresholds;
- approved expense and revenue tracking;
- cost optimization proposals;
- procurement comparison;
- audit and approval references.

### Non-negotiable controls

- No purchase, payment, subscription, transfer, paid API enablement, or financial commitment without explicit approval. Purchases, subscriptions, and paid-service sign-ups are denied by default.
- Metered model usage is capped by the tenant budget (a default cap applies when none is configured) and blocked above the cap; the cap is not a promise of paid usage.
- The deployment runs on free tiers only (rule: nothing paid); no paid tier is promised or assumed anywhere in this document.
- An agent cannot increase its own budget or bypass a quota.
- Unknown price, currency, billing terms, or budget means pause and request approval.
- Hard limits and emergency kill switches must be enforced server-side.
- Revenue must not be assumed or represented as available funds until verified in an authorized financial source.

## 6. Autonomous self-sufficiency tree

A30's resource self-sufficiency spans:
- autonomous operation and service continuity;
- needs discovery and capability assessment;
- planning and prioritization;
- compute/storage/network/model resource management;
- self-development and skill discovery;
- procurement proposals;
- business/revenue projects;
- maintenance and self-repair within safe playbooks;
- defensive security;
- backup and recovery;
- learning and performance improvement;
- human governance and approvals.

This is an integrated responsibility across the 25 engines, not a separate agent with unrestricted authority.

## 7. Performance and speed

Performance is a first-class quality attribute. Use:
- direct APIs and native capabilities before UI automation;
- parallel execution only for independent tasks;
- smart routing to the fastest compliant capable device/model;
- avoid unnecessary repeated reasoning for deterministic simple actions;
- safe predictive preparation where it creates no external side effect;
- immediate task acknowledgement followed by truthful progress updates;
- per-step latency, queue wait, model latency, tool latency, and device execution metrics.

Historical conversations proposed targets of sub-second to roughly two-second acknowledgement for simple ready-state operations and task start within a few seconds. These are **pilot SLO candidates**, not guarantees. Measure on real networks/devices and adjust based on evidence; do not sacrifice correctness, security, or platform compliance for speed.

## 8. Acceptance criteria

- Missing resources are detected and explained with alternatives.
- Resource proposals show expected cost, risk, owner, and required approval.
- Budget caps block further paid usage when reached.
- No purchase or subscription can occur without action-specific approval.
- Business opportunities include evidence and assumptions.
- Revenue/expense reports distinguish verified records from forecasts.
- Performance dashboards identify the slowest stage without exposing secrets.

## Review notes (2026-12-05)

- Scope of this pass: clarity; check that nothing in this document promises spending or paid tiers (project is free tier only). No content was rewritten except the §5 wording fix below; findings are listed here.
- §5 wording fix (checked source: `apps/api/app/services/budget.py` at base 68c3855): the old line "Paid usage is denied by default until a budget/provider policy is explicitly configured" did not match live code — `get_or_create_budget()` auto-creates a default tenant budget of $10/day and $200/month when none exists, so metered model usage is allowed up to that cap without explicit configuration. The sentence now says purchases/subscriptions/paid-service sign-ups are denied by default, and metered usage is capped by the (default) tenant budget and blocked above it. A new bullet states the free-tier-only rule.
- Free-tier-only verified (checked source: `Implementation/AI-Platform/docs/FREE_TIER_LIMITS_AND_MONITORING.md`, "Rule: nothing paid", all services listed as free plans). No Stripe, payment, or checkout code exists in the repo tree at base 68c3855 (tree search for stripe/checkout/payment found nothing).
- §8 "Budget caps block further paid usage when reached" verified (checked source: `apps/api/app/services/budget.py`, `check_budget_before_execution()` raises `BudgetExceededError` when daily or monthly spend plus estimated cost exceeds the cap). §5 "Hard limits ... enforced server-side" verified for budget limits by the same function.
- §5 "emergency kill switches must be enforced server-side": no kill-switch or emergency-stop code was found in the repo tree at base 68c3855 (tree search for kill-switch/emergency found nothing). The sentence is a requirement, not a claim that one exists, so no change was made; implementation is an open item.
- §7 performance SLO candidates ("sub-second to roughly two-second acknowledgement"): the document already labels these pilot SLO candidates, not guarantees, so no change was made. Note for the record: on the live free tier a cold Render service takes 10-45 s for the first request (checked source: `FREE_TIER_LIMITS_AND_MONITORING.md`), so sub-second acknowledgement is only achievable while the service is warm.
- No spending promise found: §2 steps 5-6 ("estimate the required budget", "prepare a procurement or configuration proposal") and §3/§4 cost tracking are proposals and records only, gated by the approval steps (§2 steps 7-8, §4 step 5). §2 "It cannot silently upgrade infrastructure or sign up for paid services" is consistent with the free-tier rule.
- §8 "Revenue/expense reports distinguish verified records from forecasts" is consistent with live code (`usage_records.is_actual` in `budget.py`; `apps/api/app/cost_forecast.py` exists in the tree). Not re-verified end to end; no change made.
- Arabic wording: `apps/web/src/i18n/arCopy.test.ts` was read before this pass as required. This document contains no Arabic strings, so no Arabic wording decision arose.
- Open items: (1) implement or confirm the server-side emergency kill switch referenced in §5; (2) confirm the §7 SLO candidates against warm-service measurements before treating them as targets.
