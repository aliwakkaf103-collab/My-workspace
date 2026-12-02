# Directory Map

This file describes the intended purpose of each top-level folder. Create folders when they are needed; empty folders do not require placeholder files.

| Path | Purpose | Examples |
|---|---|---|
| `00_System/` | Workspace-wide instructions and structure | Rules, directory map, identity, preferences, build lessons |
| `.github/workflows/` | CI/CD pipelines (A30 validation, tests, uptime monitor, PostHog check; Image_to_PDF Android build). Not content. | `a30-source-validation.yml`, `image-to-pdf-android.yml` |
| `01_Projects/` | Active and completed projects | Project briefs, plans, progress notes |
| `01_Projects/A30_AI_Executive/` | A30 project records: AI entry docs (`AI_READ_FIRST.md`, `AI_STATE.md`, `AI_DECISIONS.md`, `AI_PERSONA.md`), design docs, roadmap | Start at `AI_READ_FIRST.md` |
| `01_Projects/A30_AI_Executive/Implementation/AI-Platform/` | A30 application code tree (API, web, migrations, infra, tests, docs). Under active development; not workspace documentation. | `apps/`, `migrations/`, `tests/`, `infra/`, `docs/` |
| `01_Projects/Image_to_PDF/` | Android Image-to-PDF app (Kotlin/Compose) with build notes | `AndroidApp/`, `BUILD.md` |
| `02_Knowledge/` | Reusable reference material | Research notes, concepts, guides |
| `02_Knowledge/Prompt_Library/` | Reusable prompts and prompt design standards | Workspace, research, knowledge, projects, decisions, learning, content, automation, document review, data analysis, information extraction, prompt engineering |
| `03_Learning/` | Reserved, no content yet | |
| `04_Content/` | Reserved, no content yet | |
| `05_Automations/` | Reserved, no content yet | |
| `06_Decisions/` | Reserved, no content yet (A30 decisions live in `01_Projects/A30_AI_Executive/AI_DECISIONS.md`) | |
| `07_Archive/` | Inactive or superseded material | `A30_AI_Executive/` (old handoff history, repository history bundle, one-time migration workflow) |

## Placement guidance

- If a document belongs to one specific project, place it under that project in `01_Projects/`.
- If information is useful across multiple projects, place it in `02_Knowledge/`.
- Reusable AI prompts and prompt design standards belong in `02_Knowledge/Prompt_Library/`.
- If it describes a decision that should remain traceable, record it in `06_Decisions/`.
- If it is no longer active but should be retained, move it to `07_Archive/`.

## Change this map

Update this document whenever a top-level folder is added, renamed, or repurposed.

_Last verified: 2026-12-02_
