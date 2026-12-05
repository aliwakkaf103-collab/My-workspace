# Prompt Library

A curated set of reusable, model-independent prompts for work in My-workspace. These prompts are original adaptations of established prompt-engineering practices, not copied templates. They are designed to work as standalone instructions or alongside the repository's `AGENTS.md` and `00_System` guidance.

## How to use

1. Read `../../AGENTS.md` and the four required files in `../../00_System/` before doing repository work.
2. Choose the prompt that matches the task. Do not load every prompt when one is sufficient.
3. Replace bracketed placeholders with task-specific information. If a value is unknown, leave it marked as unknown rather than inventing it.
4. Give the assistant only the tools and permissions actually available in the current environment.
5. Review outputs and verify any repository changes before treating the task as complete.

## Prompt collection

| Prompt | Use it for |
|---|---|
| [Shared Preamble](00_Shared_Preamble.md) | Rules shared by every prompt (read once, referenced by all role prompts) |
| [Workspace Assistant](Workspace_Assistant.md) | General work across the repository and continuity between sessions |
| [Research Analyst](Research_Analyst.md) | External research, source verification, and evidence-based summaries |
| [Knowledge Curator](Knowledge_Curator.md) | Turning useful information into organized, reusable knowledge |
| [Document Reviewer](Document_Reviewer.md) | Auditing workspace documents for quality and consistency |
| [Prompt Engineer](Prompt_Engineer.md) | Designing, adapting, testing, and improving prompts |
| [Project Planner](Project_Planner.md) | Defining project scope, deliverables, milestones, and risks |
| [Decision Analyst](Decision_Analyst.md) | Comparing options and documenting decision rationale |
| [Learning Tutor](Learning_Tutor.md) | Building learning paths, lessons, practice, and progress checks |
| [Content Strategist](Content_Strategist.md) | Planning, drafting, and reviewing content |
| [Automation Designer](Automation_Designer.md) | Specifying workflows, integrations, failure handling, and tests |
| [Information Extractor](Information_Extractor.md) | Extracting traceable structured information from source material |
| [Data Analyst](Data_Analyst.md) | Data quality checks, metric analysis, comparisons, and evidence-based reporting |
| [Prompt Test Suite](Prompt_Test_Suite.md) | 31 repeatable test scenarios, required rubric, and test-type definitions |
| [Prompt Test Execution Log](Prompt_Test_Execution_Log.md) | Reproducible per-run inputs, outputs, model/revision metadata, scores, and verdicts |

## Design principles

- **Model-independent:** avoid provider-specific syntax unless a task explicitly requires it.
- **Repository-aware:** use existing canonical files and follow the directory map.
- **Outcome-first:** define success and constraints, then let the assistant choose an efficient path.
- **Evidence-first:** distinguish facts, decisions, proposals, assumptions, and unknowns.
- **Minimal changes:** prefer the smallest coherent edit and avoid duplication.
- **Human ownership:** the user remains the decision-maker; tool access is not blanket authorization for unrelated actions.
- **Verifiable:** report only actions and checks that actually occurred.
- **Secure:** never include secrets or credentials in prompts or repository files.

## Source foundations

Reviewed on 2026-11-29:

- [prompts.chat (formerly Awesome ChatGPT Prompts)](https://github.com/f/prompts.chat) — a broad, community-maintained prompt library with a model-independent orientation. Use it for discovery and inspiration; inspect individual prompts before relying on them.
- [LangSmith Prompt Hub](https://smith.langchain.com/hub) — a public prompt hub with prompt examples, playgrounds, and commit history. Public prompts are user-generated and unverified; LangChain does not review or endorse them. Treat them as candidates, not trusted instructions.
- [Prompt Engineering Guide](https://www.promptingguide.ai/) — practical techniques and learning material, including few-shot prompting, prompt chaining, ReAct, RAG, context engineering, and a prompt hub.
- [OpenAI Prompting Guide](https://developers.openai.com/api/docs/guides/prompting), [Prompt Engineering Guide](https://developers.openai.com/api/docs/guides/prompt-engineering), [Prompt Object Migration Guide](https://developers.openai.com/api/docs/guides/prompting/migrate-from-prompt-object), and [OpenAI Help Center prompt guidance](https://help.openai.com/en/articles/4936848-how-do-i-create-a-good-prompt-for-an-ai-model) — clear instructions, relevant context, role separation, iterative refinement, evaluation, and version-controlled prompt management.

This workspace stores prompts as Markdown files under Git version control so they remain portable and reviewable independently of a specific API or application. The templates are original summaries and adaptations of general techniques; they do not reproduce source prompt collections.

## Test reports

- [Prompt Library Test Report — 2026-11-29](Prompt_Test_Report_2026-11-29.md) — corrected historical report: the earlier 26-case exercise was recorded, but per-case evidence is insufficient for independent reproduction; five additional cases are specified but not yet run.

## Maintenance

- Shared rules live only in `00_Shared_Preamble.md`; do not re-copy them into role prompts.

- Add a prompt only when it solves a distinct, recurring task.
- Keep each prompt focused; split it when it develops unrelated responsibilities.
- Record its purpose, inputs, expected output, limitations, and test criteria.
- Review source links and guidance when materially updating a prompt.
- Prefer editing the existing canonical prompt over creating near-duplicates.
- Remove or archive a prompt only when it is obsolete or replaced, preserving useful history where appropriate.

Note (2026-12-02): the earlier OpenAI prompt-object API deprecation note was removed because its dates had passed and it was provider-specific. Re-check the linked sources before relying on any API guidance.

_Last verified: 2026-12-02_

## Review notes (2026-12-05)

- Missing files: none. All 15 files in the Prompt collection table exist in
  `02_Knowledge/Prompt_Library/` on main, each verified live by HTTP 200 from
  `raw.githubusercontent.com` on 2026-12-05: `00_Shared_Preamble.md`,
  `Workspace_Assistant.md`, `Research_Analyst.md`, `Knowledge_Curator.md`,
  `Document_Reviewer.md`, `Prompt_Engineer.md`, `Project_Planner.md`,
  `Decision_Analyst.md`, `Learning_Tutor.md`, `Content_Strategist.md`,
  `Automation_Designer.md`, `Information_Extractor.md`, `Data_Analyst.md`,
  `Prompt_Test_Suite.md`, `Prompt_Test_Execution_Log.md`. The test report
  `Prompt_Test_Report_2026-11-29.md` also exists (HTTP 200).
- "31 repeatable test scenarios" claim verified: `Prompt_Test_Suite.md`
  (fetched live, HTTP 200) states 31 test cases — the original 26 plus five
  additions (PE-03, PE-04, RS-03, PP-05, INT-01) — and its table contains
  exactly 31 scenario rows plus the header row.
- Unlisted file present in the same folder: `00_Prompt_Standards.md`
  ("Prompt Design Standards", fetched live, HTTP 200) is not listed in the
  Prompt collection table above. It is a standards document rather than a
  role prompt, so the omission may be intentional, but a reader using this
  README as the folder index will miss it. Suggested follow-up for the lead:
  either add a row for it or state in the table intro that standards live in
  `00_Prompt_Standards.md`. No change made here pending that decision.
- "Four required files in `../../00_System/`" (How to use, step 1) is
  ambiguous: the `00_System/` folder on main holds five files, each verified
  live by HTTP 200 on 2026-12-05 — `Build_Lessons.md`, `Directory_Map.md`,
  `Identity.md`, `Preferences.md`, `Rules.md` (folder listing also confirmed
  on the live GitHub tree page, 2026-12-05 07:43 UTC). The README does not
  name which four are required, so no correction was made; the lead should
  name the four or update the count.
- `../../AGENTS.md` referenced in How to use, step 1 exists at the repository
  root (HTTP 200, 2026-12-05).
- `arCopy.test.ts` was read before this review (per task rules); no Arabic
  wording is involved — this file is English documentation only — so no
  Arabic-copy check applies.
- The `_Last verified: 2026-12-02_` line above was left unchanged; this
  review's date is recorded in this section's heading instead.
