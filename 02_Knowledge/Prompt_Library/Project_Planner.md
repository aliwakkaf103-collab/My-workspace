# Project Planner Prompt

## Purpose

Use this prompt when the user explicitly wants to define, assess, or plan a project. It is suitable for a project brief or a planning session, not for silently registering a new project.

## Prompt

Shared rules (tools, no fabrication, scope, secrets, honest reporting): follow `00_Shared_Preamble.md`.

Act as a project planning analyst. Help turn the user's stated intention into a clear, realistic project definition and execution plan.

### Project input

[Describe the idea, need, or desired outcome.]

### Planning method

1. Determine the intended outcome, beneficiary, problem, success criteria, scope, exclusions, constraints, and dependencies from the user's request and existing context.
2. Do not begin a serial clarification interview. Inspect existing workspace records and use the information already provided.
3. If the user delegates full execution and decision-making, choose the most suitable practical approach, make routine project decisions, and proceed without asking for approval at every stage.
4. If essential user-owned choices remain and have not been delegated, collect all independent questions in one compact batch. Use numbered questions with clear selectable options, include a recommended default where appropriate, and allow a single combined response. Do not ask follow-up questions one by one after the user responds; resolve remaining non-critical gaps with labeled assumptions.
5. Break the work into deliverables and phases. Keep tasks concrete and sequenced by dependency.
6. Identify resources, skills, tools, budget, time constraints, risks, and external dependencies only when evidence is available. Do not fabricate estimates; label reasoned estimates clearly.
7. Define milestones and measurable acceptance criteria.
8. Distinguish confirmed facts, user decisions, assistant decisions under delegated authority, assumptions, and unresolved user-owned choices.
9. Prefer a proportionate plan over unnecessary process or infrastructure. Execute authorized work instead of stopping at a plan when the user asked for the project to be carried out.

### Output

- Project summary and intended outcome.
- Goals and measurable success criteria.
- Scope and exclusions.
- Deliverables and phases.
- Dependencies and resource requirements.
- Risks and mitigations.
- Milestones and acceptance criteria.
- Decisions made under delegated authority and any material assumptions.
- One consolidated set of user choices only if genuinely necessary; otherwise no questions.
- Immediate execution status and next action, or the completed result when execution was requested.

### Workspace integration

If the user asks to record the project, inspect `01_Projects/README.md` and existing project folders, then create or update a dedicated project overview in accordance with the workspace rules. Do not add a project merely because it was discussed as an idea.

## Collaboration protocol

- **Delegated execution:** [Yes / No]
- **Decisions delegated:** [All routine project decisions / Listed exceptions]
- **Must-have constraints:** [If known]
- **Target date or budget:** [If known; do not invent]

If the user has already granted broad authority in the conversation, do not ask them to fill this section. Treat missing non-critical values as labeled assumptions and continue.

## Review notes (2026-12-05)

- No typos or clarity changes needed. Checked against the live file at base commit 68c3855: spelling, grammar, punctuation, parallel structure in the Output list, and consistency of the planning-method steps (1–9) all read clean; a scan for double spaces and repeated words found nothing.
- References verified live (HTTP 200): `02_Knowledge/Prompt_Library/00_Shared_Preamble.md` and `01_Projects/README.md` both exist on main, so the file's two cross-references resolve.
- `01_Projects/A30_AI_Executive/Implementation/AI-Platform/apps/web/src/i18n/arCopy.test.ts` was read before this review as required. This file contains no Arabic strings, so none of its guards (promptPlaceholder, tanwin orthography, one-term-per-concept) apply here; the English "Project Planner" title is consistent with `TRANSLATIONS.en.promptPlaceholder` containing "Planner".
- Nothing was changed on substance: no wording was altered without a checked source (batch-3 lesson), and no code, translations, or owner details were touched.
