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
| [Document Reviewer](Document_Reviewer.md) | Auditing existing workspace documents for quality and consistency |
| [Prompt Engineer](Prompt_Engineer.md) | Designing, adapting, testing, and improving prompts |

## Design principles

- **Model-independent:** avoid provider-specific syntax unless a task explicitly requires it.
- **Repository-aware:** use existing canonical files and follow the directory map.
- **Evidence-first:** distinguish facts, decisions, proposals, assumptions, and unknowns.
- **Minimal changes:** prefer the smallest coherent edit and avoid duplication.
- **Human ownership:** the user remains the decision-maker; tool access is not blanket authorization for unrelated actions.
- **Verifiable:** report only actions and checks that actually occurred.
- **Secure:** never include secrets or credentials in prompts or repository files.

## Source foundations

The prompts were designed after reviewing these resources on 2026-11-29:

- [prompts.chat (formerly Awesome ChatGPT Prompts)](https://github.com/f/prompts.chat) — broad community prompt collection; useful for discovering task patterns. Community submissions vary in quality and should be reviewed before use.
- [LangChain Prompt Hub / LangSmith](https://smith.langchain.com/hub) — public prompts, prompt playground, version history, and evaluation workflows. Public prompts are user-generated and are not verified or endorsed by LangChain.
- [Prompt Engineering Guide](https://www.promptingguide.ai/) — techniques including zero-shot and few-shot prompting, prompt chaining, RAG, ReAct, and evaluation.
- [OpenAI Prompting Guide](https://developers.openai.com/api/docs/guides/prompting) and [Prompt Engineering Guide](https://developers.openai.com/api/docs/guides/prompt-engineering) — clear instruction hierarchy, context boundaries, reusable versioned prompts, and testing.

The templates in this folder are original summaries and adaptations of general techniques. They do not reproduce source prompt collections.

## Maintenance

- Add a prompt only when it solves a distinct, recurring task.
- Keep each prompt focused; split it when it develops unrelated responsibilities.
- Record its purpose, inputs, expected output, limitations, and a small set of test cases.
- Review source links and guidance when materially updating a prompt.
- Prefer editing the existing canonical prompt over creating near-duplicates.
- Remove or archive a prompt only when it is obsolete or replaced, preserving useful history where appropriate.
