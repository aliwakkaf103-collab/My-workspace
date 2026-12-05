# Engine 24 gap — Knowledge-to-Action & Decision Governance

Status date: 2026-12-05. Checked against current main at HEAD
`8e3e5e4c94d3e37ae9bada51e2bb41c3cce29d25` ("MUSE_TASKS: batch 13
(tasks 479-528)"). Batch 12 was assigned at base `9f75c92`; main has
since advanced, so every file below was fetched from current main,
not from the batch base. Paths are relative to
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/` unless
stated otherwise.

Engine 24 is **Knowledge-to-Action & Decision Governance**. Its
designed job, per `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`
section 3, engine 24 row:

> Convert verified knowledge into proposals, evidence-backed options,
> approved decisions, and traceable implementation.

Status: **None** — no code module exists for the engine as named.
`docs/status/ENGINES_STATUS.md` (engine 24 row: "None", checked
against the code at base commit `a0ebc176`) and
`01_Projects/A30_AI_Executive/MASTER_PLAN_FULL_VERSION.md` section 9
(status word **not built**) agree. This page lists only what the
code lacks today, with each gap pointed at a checked source. It
contains no estimates and no plan.

## The designed job, in four parts

1. **Proposals** — turn verified knowledge into a written proposal.
2. **Evidence-backed options** — lay out the options with the
   evidence behind each one, so the choice is checkable.
3. **Approved decisions** — record which option was approved, by
   whom, and why.
4. **Traceable implementation** — link the decision to the work that
   carries it out, so the outcome traces back to the decision and
   the evidence.

## What the code has today (verified by reading)

The knowledge side exists in fragment form; the conversion side
does not. Nothing below converts verified knowledge into a decision.

### Knowledge retrieval — exists, but nothing consumes it as decisions

- `apps/api/app/services/knowledge.py` — `hybrid_knowledge_search`
  returns scored results from indexed document chunks and active
  memories, each with `source_type`, `document_id`, `filename`,
  and `page_number`. It is retrieval, not a proposal: it returns
  search hits, and nothing in the file builds a proposal, lists
  options, or records a decision.
- `apps/api/app/knowledge_citations.py` — `get_citations` exists.
  Citations exist as a lookup; nothing attaches them to options
  or decisions (see gap 2).

### `plan_gate` — approval gating only, no knowledge input

File: `apps/api/app/services/plan_gate.py` (197 lines, read in full).
A plan created with `require_approval=true` sits in
`pending_approval` until `POST /api/v1/tasks/{id}/approve-plan`;
reject cancels the plan. The decided gate is recorded in the
`plan_gates` table (`state`, `decided_by`, `decided_at`, `reason`,
`parent_task_id` — see `migrations/versions/0030_plan_gate.py`).
A text search of the whole file for `knowledge`, `evidence`,
`option`, `citation`, and `proposal` returns nothing: it takes no
knowledge input, builds no proposal, lists no options, and cites
no evidence. It approves or rejects a plan that already exists.

### `task_review` — scoring a task result, not deciding

File: `apps/api/app/services/task_review.py` (278 lines, read in
full). `POST /api/v1/tasks/{id}/review` scores a child task's
result 0–100 (pass at 60), with at most one bounded retry on fail,
and records the outcome in `task_reviews` (`score`, `verdict`,
`reasons`, `heuristic`, `retried`, `final_state`). The only
"decide" in the file is `decide()`, which maps a pass/fail verdict
to a retry or a final state — it records no decision, no options,
and no evidence, and takes no knowledge input. A review scores one
result against its goal; it does not turn knowledge into a
proposal or a decision.

### Approvals flow — per-object gating, not decision governance

- `apps/api/app/main.py` has approve routes for individual objects:
  agent definitions (`/api/v1/agents/definitions/{id}/approve`),
  memory items (`/api/v1/memory/items/{item_id}/approve`), and
  skill publishing (`/api/v1/skills/{skill_id}/publish`). Each
  approves something that already exists.
- `apps/web/src/screens/KnowledgeAndGovernanceScreens.tsx`
  (889 lines) shows memory-item approve/reject buttons, an
  approvals list with bulk approve/reject, and auto-curation
  decision badges (`promote` / `review` / `reject`). "Decision"
  there means a memory-curation or approval verdict on one item,
  not a recorded decision with options and evidence behind it.

### Related design, not code

- `MASTER_ARCHITECTURE.md` section 4 lists a Decision Engine
  that ranks allowed options by goal fit, quality, cost, time,
  risk, and reversibility, and section 5 item 8 lists a Human
  Control Plane (approval, pause, cancel, review, audit,
  emergency stop). Both are design text. No module for the
  Decision Engine is named or cited in `ENGINES_STATUS.md`, and
  no file with `decision` in its path under
  `Implementation/AI-Platform/` is code for it (see the tree
  search below). The Human Control Plane pieces that exist
  (approvals, audit events) are listed above; they gate work,
  they do not connect knowledge to a decision.

## Gaps

| # | Gap: what engine 24 would need that the code lacks | Pointed at |
|---|---|---|
| 1 | **No proposal builder.** No module takes a knowledge result (from `hybrid_knowledge_search`) and produces a proposal. | Tree search for `proposal` under `Implementation/AI-Platform/` returns nothing; `knowledge.py` returns search hits only; `plan_gate` builds no proposal. |
| 2 | **No evidence-backed options.** No module lists options with the evidence behind each one. `get_citations` exists, but nothing attaches citations to options, and no options list exists anywhere. | `plan_gate.py`: no `option`/`evidence`/`citation` match in the file; `task_review.py`: scores one result, lists no options; tree search for `option` returns only CI docs and severity-option tests. |
| 3 | **No decision record.** No table or endpoint stores a decision: chosen option, decider, reason, evidence links. The nearest record, `plan_gates`, stores a plan-level approve/reject (`state`, `decided_by`, `decided_at`, `reason`) with no options and no evidence link; `task_reviews` stores scores, not decisions. | `migrations/versions/0030_plan_gate.py` (`plan_gates` columns); `task_review.py` (`task_reviews` insert columns); tree search for `decision` returns only an ADR doc, `docs/status/ENGINE_24_DECISION_GAP.md`, and tests. |
| 4 | **No traceable implementation link.** No stored link runs from a decision to the plan or task carrying it out, so an outcome cannot be traced back to a decision and its evidence. `plan_gates.parent_task_id` links a gate to its own plan, not a decision to implementation. | `plan_gate.py` (`_decide_gate` updates only the gate row); no `decision` module found in the tree search. |
| 5 | **No knowledge input to any approval.** No approval path takes verified knowledge as input: `plan_gate` takes a plan, the `main.py` approve routes take an object id, and the governance screen approves listed items. Knowledge retrieval and approval gating exist side by side and never meet. | `plan_gate.py` (no `knowledge` match); `main.py` approve routes listed above; `knowledge.py` has no caller that files a proposal. |
| 6 | **No governance module as named.** Tree search for `governance` returns only the web screen `KnowledgeAndGovernanceScreens.tsx` and its dev doc — a display and approval UI, not a governance engine. | Tree search; screen read (approval buttons and curation badges only, see above). |

What is **not** a gap: knowledge retrieval (`hybrid_knowledge_search`,
`get_citations`), approval gating (`plan_gate`, the `main.py`
approve routes, the governance screen), task-result scoring
(`task_review`), and audit events (`record_audit_event`, used by
`plan_gate` and `task_review`) all exist. The gap is the layer
between them: nothing turns retrieved knowledge into a proposal,
options, a recorded decision, and a traceable implementation.

## Relation to `ENGINE_24_DECISION_GAP.md`

`docs/status/ENGINE_24_DECISION_GAP.md` (batch 10, task 355)
already describes this engine's decision gap and proposes build
slices. This page is different: it lists gaps only, with no plan
and no estimates, per batch 12 task 473. It also closes one item
that page left open — it verifies `task_review` here (read in
full at current HEAD; that page could not locate its file path).
Where the two pages overlap, they agree: no dedicated module,
`plan_gate` is approval gating only.

## Review notes (2026-12-05)

- New page (batch 12, task 473). Branch `muse/p12-engine-24-gap`.
  The file did not exist at HEAD: a fetch of its exact raw URL
  returned HTTP 404, and no `docs/status/engine_gaps/` directory
  exists on main yet.
- Sources fetched from current main at HEAD
  `8e3e5e4c94d3e37ae9bada51e2bb41c3cce29d25` and read for this page:
  `docs/status/ENGINES_STATUS.md`,
  `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`
  (section 3 row 24, section 4 Decision Engine, section 5 item 8,
  review notes),
  `01_Projects/A30_AI_Executive/MASTER_PLAN_FULL_VERSION.md`
  (section 9),
  `01_Projects/A30_AI_Executive/MUSE_TASKS.md` (task 473),
  `docs/status/ENGINE_24_DECISION_GAP.md`,
  `apps/api/app/services/plan_gate.py` (197 lines, read in full),
  `apps/api/app/services/task_review.py` (278 lines, read in full),
  `apps/api/app/services/knowledge.py` (`hybrid_knowledge_search`),
  `apps/api/app/knowledge_citations.py` (`get_citations`),
  `apps/web/src/screens/KnowledgeAndGovernanceScreens.tsx`,
  `migrations/versions/0030_plan_gate.py` (`plan_gates` table),
  `apps/api/app/main.py` (approve routes only, by line search).
- Absence method: a filename search of the full repo tree at HEAD
  for `proposal`, `decision`, `governance`, and `option` under
  `Implementation/AI-Platform/`, plus reading the nearest
  fragments in full. No repo-wide content grep was run, so a
  dedicated module under an unrelated name would not have been
  found by filename; none is named in `ENGINES_STATUS.md` or
  `MASTER_ARCHITECTURE.md` either.
- No git commands and no clone were used. Files were fetched with
  `curl` from `raw.githubusercontent.com` and the GitHub API tree
  endpoint; the patch was built with plain `diff` and verified
  with `patch --dry-run` on a scratch copy.
