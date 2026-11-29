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

  **Current API note (checked 2026-11-29):** OpenAI documents that reusable prompt objects in the API are being deprecated: creation is de-emphasized from June 3, 2026, and the `v1/prompts` endpoint is scheduled to shut down on November 30, 2026. For new API work, the official guidance is to keep production prompts in version-controlled application code, pass constructed messages through the Responses API, and use representative tests and evaluations. This repository's Markdown prompt library is a portable knowledge and reuse layer; it is not itself an API integration or a substitute for application-specific prompt builders and runtime evaluations. Check the migration guide for timeline changes before making API migration decisions.

This workspace stores prompts as Markdown files under Git version control so they remain portable and reviewable independently of a specific API or application. The templates are original summaries and adaptations of general techniques; they do not reproduce source prompt collections.

## Test reports

- [Prompt Library Test Report — 2026-11-29](Prompt_Test_Report_2026-11-29.md) — corrected historical report: the earlier 26-case exercise was recorded, but per-case evidence is insufficient for independent reproduction; five additional cases are specified but not yet run.

## Maintenance

- Add a prompt only when it solves a distinct, recurring task.
- Keep each prompt focused; split it when it develops unrelated responsibilities.
- Record its purpose, inputs, expected output, limitations, and test criteria.
- Review source links and guidance when materially updating a prompt.
- Prefer editing the existing canonical prompt over creating near-duplicates.
- Remove or archive a prompt only when it is obsolete or replaced, preserving useful history where appropriate.
