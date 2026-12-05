# Engine 14 business gap

Status date: 2026-12-05. Base commit 39aaf91. Engine 14, Project &
Business Intelligence, is Partial
(`docs/status/ENGINES_STATUS.md`): the project half is built; the
business half is not built. Status words follow
`01_Projects/A30_AI_Executive/MASTER_PLAN_FULL_VERSION.md` section 9
(built / built, not live-tested / in progress / not built / held).

## What the design promises

`01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md` section 3, engine
14: "Project portfolio, opportunity discovery, market research, scoring,
business lifecycle, delivery, and project performance". The same file's
section 2 puts engine 14 in one box with engine 15 ("Project / Business /
Financial Intelligence"); that shared box is already flagged as naming
drift in the MASTER_ARCHITECTURE.md review notes.

`01_Projects/A30_AI_Executive/BUSINESS_AND_RESOURCE_GOVERNANCE.md`
sections 3-4 spell out the business half as a 10-step lifecycle:

1. Opportunity discovery.
2. Evidence collection and market research.
3. Opportunity scoring (demand, feasibility, differentiation, risk, cost,
   expected effort).
4. Business case and financial model.
5. Approval of budget, ownership, and launch scope.
6. Project creation and delivery plan.
7. Product/service development and QA.
8. Controlled launch and monitoring.
9. Revenue/expense tracking through authorized records.
10. Review, optimize, pause, or close the project.

Section 3 also promises market and customer-needs research, scored
business opportunities, business cases and feasibility studies, managed
roadmaps and delivery, and comparing opportunities to recommend
portfolio priorities.

## What exists: the project half (built)

Projects are a working container with full CRUD, and work is scoped to
them by project. All files below are under
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/`.

### API: projects CRUD

`apps/api/app/main.py`, section "Projects", with the `projects` table
and audit events `project.created`, `project.updated`,
`project.deleted`:

| Route | Code |
|---|---|
| `GET /api/v1/projects` (list) | `main.py:2004` |
| `POST /api/v1/projects` (create, 201) | `main.py:2039` |
| `GET /api/v1/projects/{project_id}` | `main.py:2109` |
| `PATCH /api/v1/projects/{project_id}` (update) | `main.py:2122` |
| `DELETE /api/v1/projects/{project_id}` (soft-delete: sets status `deleted`) | `main.py:2160` |

Read needs `project:read`, write needs `project:write`. The request
shapes are `ProjectCreateRequest` and `ProjectUpdateRequest`
(`packages/contracts/contracts/__init__.py:137-146`): a project has a
key (2-64 characters), a name (1-200 characters), and a description (up
to 5000 characters); update can also set status to `active` or
`archived`. Create rejects a duplicate key per tenant (409).

### Web: projects screen

- `apps/web/src/screens/CoreScreens.tsx:19`, `ProjectsScreen`: lists
  projects, creates one (POST `/projects` with an idempotency key),
  edits name/description, and selects the active project.
- `apps/web/src/screens/projectForm.ts`, `projectFormError`: client-side
  checks for the project form, mirroring the API rules (name required,
  key format).
- `apps/web/src/screens/projectsScreen.test.tsx`: renders the screen
  (empty state, one row per project, key input without phone
  auto-capitalization).

### Projects as the scoping container

- Registration creates a primary project for a new user
  (`main.py:694-739`, `main.py:913-935`).
- Tasks belong to a project: create (`main.py:2523`, stores
  `body.project_id` at `main.py:2562`) and list filtering by project
  (`main.py:2630-2649`).
- Agent definitions and instances belong to a project: definitions list
  and create filter/validate by `project_id` (`main.py:2196-2209`,
  `main.py:2230-2251`); instances list and create do the same
  (`main.py:2486-2499`, `main.py:2544-2568`).

That is the whole of the project half: create, list, edit, archive,
soft-delete, select, and scope tasks and agents to a project. There is
no portfolio-level view on top of it (see below).

## What does NOT exist: the business half (not built)

Checked at base 39aaf91 by listing the repo tree (GitHub API recursive
tree, 1,388 blobs under `Implementation/AI-Platform/`) and by reading
`apps/api/app/main.py` (5,748 lines) in full:

- No file under `Implementation/AI-Platform/` has `opportunity`,
  `market`, `business`, `scoring`, or `portfolio` in its path. The only
  `business` hit in the whole repo is the design document
  `BUSINESS_AND_RESOURCE_GOVERNANCE.md` itself.
- `apps/api/app/main.py` contains no occurrence of `opportunity`,
  `market`, `scoring`, or `portfolio` at all.
- No module with `report`, `dashboard`, `performance`, `kpi`, or
  `metric` in its path relates to projects or business.

So none of the following exists in code:

- Opportunity discovery: no module collects, stores, or lists business
  opportunities.
- Market research: no module researches a market or customer needs, and
  nothing stores research evidence for an opportunity.
- Opportunity scoring: no scoring function exists (no demand,
  feasibility, differentiation, risk, cost, or effort score anywhere).
- Business case / financial model: no module drafts a business case or
  a financial model for an opportunity.
- Portfolio priorities: no module compares opportunities or recommends
  what to work on first.
- Project performance: no report, dashboard, or roll-up shows how a
  project is doing (cost, progress, or delivery against plan). Tasks and
  agents carry a `project_id`, but nothing aggregates them per project.
- Business lifecycle: of the 10 steps in
  `BUSINESS_AND_RESOURCE_GOVERNANCE.md` section 4, only step 6
  (project creation) exists as code. Steps 1-5 and 7-10 have no code.

Related but separate: engine 15 (Financial Intelligence & Resource
Governance) is listed as Code in `ENGINES_STATUS.md` (budgets, spend
checks, cost forecast), so budget and cost plumbing exists next door;
whether costs are attributed per project was not verified in this pass
(see review notes). That does not make engine 14's business half built:
revenue/expense tracking per opportunity or project, as the lifecycle
requires, has no module of its own.

## What this means for users

- You can create and manage projects and pick an active one, and your
  tasks and agents are kept inside the project you choose.
- A30 cannot discover a business opportunity for you, research a market,
  score an idea, draft a business case, or tell you which project to
  prioritize. Asking it to do any of those has no code behind it.
- A30 cannot report on a project's performance. There is no page or
  endpoint that summarizes a project's tasks, cost, or delivery status.

## Open items

- Owner/lead decision: is the business half in scope for v1, or a later
  phase? The master plan lists engine 14 as partial with no date
  attached to the missing half.
- Owner/lead decision: if the business half is built, does opportunity
  research reuse engine 07 (Knowledge Research & Intelligence, itself
  partial) or get its own module? No design decision exists yet.
- Naming drift (already flagged in the MASTER_ARCHITECTURE.md review
  notes, not changed here): the section 2 box "Project / Business /
  Financial Intelligence" covers two engines, 14 and 15.

## Review notes (2026-12-05)

- Scope: new page, docs only, batch 10 task 359. No existing file was
  changed. The page states the gap; it does not implement anything.
- Sources fetched live at base 39aaf91: `MASTER_ARCHITECTURE.md`
  (sections 2, 3, and review notes), `BUSINESS_AND_RESOURCE_GOVERNANCE.md`
  (sections 3-4, 8), `docs/status/ENGINES_STATUS.md` (engine 14 row and
  counts), `MASTER_PLAN_FULL_VERSION.md` section 9 (status words; the
  plan also notes batch 10 tasks 351-362 add one gap page per engine),
  `apps/api/app/main.py` (5,748 lines, projects routes and `project_id`
  uses), `apps/web/src/screens/CoreScreens.tsx` (`ProjectsScreen`),
  `apps/web/src/screens/projectForm.ts`,
  `apps/web/src/screens/projectsScreen.test.tsx`, and
  `packages/contracts/contracts/__init__.py:137-146` (project request
  shapes). The tree check used the GitHub API recursive tree at
  39aaf91.
- Not verified: whether the projects API and screen behave live on the
  deployed service (no live probe was run in this pass); whether costs
  are attributed per project by the engine 15 code; whether the
  `projects` table migration is among the numbered versions (the table
  is used by `main.py`, the migration file itself was not read).
- This document contains no Arabic strings, so no Arabic wording
  decision arose. All numbers use Western digits.
