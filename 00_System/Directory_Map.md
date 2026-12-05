# Directory Map

One map of the whole workspace. Update it in the same change that adds, renames or removes a folder.

| Path | Purpose | Start at |
|---|---|---|
| `AGENTS.md` | The one routing file for any AI or contributor | itself |
| `README.md` | Front door for a human reader | itself |
| `00_System/Start_Here_Prompt.md` | Ready-to-paste message (Arabic and English) that points any person or AI to AGENTS.md and the change log | |
| `CHANGELOG.md` | Dated log of changes, newest first; add a line with every change | |
| `SECURITY.md`, `CONTRIBUTING.md` | Security policy; how to propose a change (GitHub reads these two at the root) | |
| `00_System/` | Workspace-wide facts and rules | `Identity.md`, `Preferences.md`, `Rules.md`, `Build_Lessons.md` |
| `01_Projects/` | One folder per project | `README.md` (project register) |
| `01_Projects/A30_AI_Executive/` | A30 project records: entry docs (`AI_READ_FIRST.md`, `AI_STATE.md`, `AI_DECISIONS.md`, `AI_PERSONA.md`), design docs, roadmap, `LONG_TERM_VISION.md` (owner dream, not a plan) | `AI_READ_FIRST.md` |
| `01_Projects/A30_AI_Executive/Implementation/AI-Platform/` | A30 application code (API, web, worker, Android, migrations, infra, tests) and its code-level docs | its `README.md`, `docs/INDEX.md` |
| `01_Projects/Image_to_PDF/` | Android Image-to-PDF app with build notes | `README.md` |
| `02_Knowledge/` | Reusable knowledge that belongs to no single project | `README.md` |
| `02_Knowledge/Prompt_Library/` | Reusable prompts and prompt standards | `README.md` |
| `03_Archive/` | Superseded or inactive material, kept for history: old A30 handoff, repository history bundle, the Muse helper queue and chat, the archived GitLab CI file, moved review notes | `README.md` |
| `chat-samples/` | Demo chat-assistant pages, one per business, built from public sites only; served through GitHub Pages and pinned by tests, so the folder stays at the root | `README.md` |
| `.github/workflows/` | CI for A30 and Image_to_PDF. Not content. | |

## Placement

- Belongs to one project: put it in that project's folder.
- Useful across projects: `02_Knowledge/`.
- A decision: record it where it applies (A30 decisions are in `01_Projects/A30_AI_Executive/AI_DECISIONS.md`; workspace rules are in `00_System/Rules.md`).
- No longer active: `03_Archive/`, with a note on where its replacement lives.
- A new area (learning, content, automations): create its folder when the first real file exists, number it after the last one, and add it to this map.
