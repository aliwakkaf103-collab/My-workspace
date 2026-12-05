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
| `07_Archive/` | Inactive or superseded material | `A30_AI_Executive/` (old handoff history, repository history bundle, one-time migration workflow); `a30-gitlab-ci-archived-2026-12-05.yml` (root GitLab CI, archived because GitLab pipelines are blocked for the owner) |
| `chat-samples/` | A30-built demo chat-assistant pages (one self-contained HTML page per business, built from public sites only; served through GitHub Pages) | `index.html`, one `.html` per business; see its [README](../chat-samples/README.md) |

## Placement guidance

- If a document belongs to one specific project, place it under that project in `01_Projects/`.
- If information is useful across multiple projects, place it in `02_Knowledge/`.
- Reusable AI prompts and prompt design standards belong in `02_Knowledge/Prompt_Library/`.
- If it describes a decision that should remain traceable, record it in `06_Decisions/`.
- If it is no longer active but should be retained, move it to `07_Archive/`.

## Change this map

Update this document whenever a top-level folder is added, renamed, or repurposed.

## Review notes (2026-12-05)

### Workspace reorganization pass (branch `reorg/2026-12-05-workspace-navigation`)

- Added `chat-samples/` to the table with its purpose (previously reported as unmapped below); its purpose is now documented in `chat-samples/README.md`.
- Noted the archival of the root `.gitlab-ci.yml` to `07_Archive/a30-gitlab-ci-archived-2026-12-05.yml`. Grounds: `01_Projects/A30_AI_Executive/AI_STATE.md` records that GitLab pipelines are blocked for the owner (phone verification; Syria not in GitLab's country list) and that the local gate `scripts/pre_push_gate.sh` is the standing check. Nothing in the repo references `.gitlab-ci.yml` (grep, 2026-12-05), and GitHub Actions ignores it.

### Earlier notes from 2026-12-05

- Verified live on `main` (2026-12-05): every folder named in the table above exists — `00_System/`, `.github/workflows/`, `01_Projects/`, `01_Projects/A30_AI_Executive/`, `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`, `01_Projects/Image_to_PDF/`, `02_Knowledge/`, `02_Knowledge/Prompt_Library/`, `03_Learning/`, `04_Content/`, `05_Automations/`, `06_Decisions/`, `07_Archive/`. No listed folder is missing. Source: GitHub tree page for each path on `main` (HTTP 200).
- Earlier note, now resolved: `chat-samples/` was reported as a new top-level folder with no stated purpose. Its purpose is documented in `chat-samples/README.md` and it is now in the table above.
- No other new top-level folders: the live root listing shows only the folders in the table plus `chat-samples/`.
- Reserved folders `03_Learning/`, `04_Content/`, `05_Automations/`, `06_Decisions/` each contain only a `README.md`, matching "Reserved, no content yet". Source: live tree pages for each path (HTTP 200).
- `07_Archive/A30_AI_Executive/` still holds the old handoff history, the status/deployment log to 2026-12-01, the one-time migration workflow, and `Repository_History/`, matching the map's examples. Source: live tree page `07_Archive/A30_AI_Executive` on `main` (HTTP 200).

_Last verified: 2026-12-05_
