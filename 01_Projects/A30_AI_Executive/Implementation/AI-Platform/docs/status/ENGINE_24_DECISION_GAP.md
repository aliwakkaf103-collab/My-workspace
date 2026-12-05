# Engine 24 decision gap — Knowledge-to-Action & Decision Governance

Status date: 2026-12-05. Base commit 39aaf91. Status word per
`01_Projects/A30_AI_Executive/MASTER_PLAN_FULL_VERSION.md` section 9:
**not built**. Engine 24 is one of the 5 engines with no code
(10, 13, 21, 23, 24), per section 9 and per
`Implementation/AI-Platform/docs/status/ENGINES_STATUS.md`
(engine 24 row: "None").

Engine 24 is **Knowledge-to-Action & Decision Governance**:
convert verified knowledge into proposals, evidence-backed options,
approved decisions, and traceable implementation
(`01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`, section 3,
engine 24).

## As designed

`MASTER_ARCHITECTURE.md` section 3, engine 24 row:

> Convert verified knowledge into proposals, evidence-backed options,
> approved decisions, and traceable implementation.

The surrounding design gives engine 24 four jobs, in order:

1. **Proposals** — turn verified knowledge into a written proposal.
2. **Evidence-backed options** — lay out the options with the evidence
   behind each one, so the choice is checkable.
3. **Approved decisions** — record which option was approved, by whom,
   and why.
4. **Traceable implementation** — link the decision to the work that
   carries it out, so the outcome can be traced back to the decision
   and the evidence.

Related design pieces live elsewhere and are not engine 24 itself:
the Central Intelligence Core Decision Engine
(`MASTER_ARCHITECTURE.md` section 4) ranks allowed options by goal
fit, quality, cost, time, risk, and reversibility, and the shared
Human Control Plane (section 5, item 8) covers approval, pause,
cancel, review, audit, and emergency stop. Engine 24 is the layer
that connects verified knowledge to a decision and then to the
implementation — none of those pieces does that job on its own.

## Code today

There is **no dedicated module** for engine 24. The nearest code
fragments are the ones named in the batch-5 review notes of
`MASTER_ARCHITECTURE.md` and in `ENGINES_STATUS.md`: `plan_gate`,
`task_review`, and the approvals flow. Of those, only `plan_gate`
was located and read at base 39aaf91; the others were not verified
(see below).

### `plan_gate` — verified (read at 39aaf91)

File: `Implementation/AI-Platform/apps/api/app/services/plan_gate.py`
(fetched from raw.githubusercontent.com at 39aaf91, HTTP 200,
9,973 bytes).

What it does: it is a human approval gate on a whole plan, from
multi-agent op 11. A plan created with `require_approval=true`
sits in `pending_approval` and the worker skips its children until
`POST /api/v1/tasks/{id}/approve-plan`. Reject cancels the plan.
Functions read: `create_gate`, `_decide_gate`, `approve_plan`,
`reject_plan`, `cancel_plan`, `cancel_plan_rows`, `run_task`,
`register_plan_gate_routes`. Decisions are recorded in the
`plan_gates` table (`state`, `decided_by`, `decided_at`, `reason`)
and as audit events (`plan.approved`, `plan.rejected`,
`plan.cancelled`).

What it does **not** do: it takes no knowledge input, builds no
proposal, lists no options, and cites no evidence. It approves or
rejects a plan that already exists; it does not convert verified
knowledge into that plan, and it does not link a decision to the
knowledge or the options behind it. It covers step 3 (an approval)
for plans only — not steps 1, 2, or 4 of the designed job.

### `task_review` — not verified

`task_review` is named as a nearest fragment in the
`MASTER_ARCHITECTURE.md` review notes and in `ENGINES_STATUS.md`,
but neither fetched source gives its file path, and no path for it
could be located from `MASTER_ARCHITECTURE.md`. Its file was not
fetched, so no claim is made here about what it does or whether it
exists at 39aaf91.

### Approvals flow — not verified for engine 24

The approvals and audit routes in
`Implementation/AI-Platform/apps/api/app/main.py` are cited by
`ENGINES_STATUS.md` for engine 05 (Permission & Governance), not
for engine 24. They were not fetched for this page, so no engine-24
claim rests on them.

### Gap table

| Designed job | Code today |
|---|---|
| Proposals from verified knowledge | None — no module builds a proposal from knowledge |
| Evidence-backed options | None — no module lists options with evidence |
| Approved decisions, with who and why | Partial, plan-level only — `plan_gate` records approve/reject with decider, timestamp, and a reason string on a `plan_gates` row; it records no options and no evidence link |
| Traceable implementation (decision to work done) | None — task statuses and audit events exist, but no decision-to-implementation link was found; the link itself is not verified |

### Absence — what was and was not checked

The "not built" status rests on `MASTER_PLAN_FULL_VERSION.md`
section 9 and `ENGINES_STATUS.md`, which both list engine 24
among the engines with no code. The nearest fragment that could be
located (`plan_gate`) was read at 39aaf91 and confirmed to be
approval gating only, not knowledge-to-decision. No tree listing
was used, so absence of any other dedicated engine-24 module was
not re-proven at 39aaf91; if a dedicated module exists under a
different name, it was not found by the sources checked here.

## Smallest first slice that could be built free

Everything below reuses what already exists (the deployed API,
Neon Postgres, the audit trail); nothing here needs a paid tier.

1. **A decision record.** A `decision_records` table (or an
   extension of the existing `plan_gates` pattern): proposal text,
   options considered, evidence links (knowledge citation IDs),
   chosen option, decider, reason, timestamp. One migration, one
   write path. This is the smallest useful slice: decisions become
   records instead of chat text.
2. **A read-only decision log.** One endpoint (and later one
   screen) listing decision records with their options and evidence
   links, so any decision can be checked after the fact.
3. **Proposal from knowledge.** One endpoint that takes a knowledge
   result (the existing `hybrid_knowledge_search` in
   `apps/api/app/services/knowledge.py`, cited by `ENGINES_STATUS.md`
   for engine 07) and files it as a draft proposal with its
   citations attached, ready for a human to approve or reject
   through the existing `plan_gate` approve/reject routes.
4. **Decision-to-plan link.** Store the decision record ID on the
   plan/task it approves, so implementation traces back to the
   decision and the evidence. This closes step 4; it comes last
   because it only matters once decisions are recorded.

Slice 1 alone is shippable and is the recommended start. Slices 2-4
build on it in order. No slice needs a new provider, a new
database, or a paid service.

## Review notes (2026-12-05)

- New page (batch 10, task 355). Base commit 39aaf91. The file did
  not exist at 39aaf91: a fetch of its exact raw URL returned
  HTTP 404.
- Sources fetched at 39aaf91 and read for this page:
  `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`,
  `01_Projects/A30_AI_Executive/Implementation/AI-Platform/docs/status/ENGINES_STATUS.md`,
  `01_Projects/A30_AI_Executive/MASTER_PLAN_FULL_VERSION.md`
  (section 9), and
  `01_Projects/A30_AI_Executive/Implementation/AI-Platform/apps/api/app/services/plan_gate.py`
  (HTTP 200, 9,973 bytes).
- `task_review` is named in two checked sources but its file path
  could not be located from them, so it is reported as not
  verified rather than described. No directory listing, GitHub API
  call, or git command was used.
- No Arabic copy is in this page, so no Arabic wording decision
  arose. Status word "not built" matches
  `MASTER_PLAN_FULL_VERSION.md` section 9.
