# Knowledge

This section stores reusable knowledge that may support multiple projects or areas of work.

## What belongs here

- Research notes and topic summaries
- Technical and conceptual explanations
- Guides, references, and useful resources
- General ideas that are not yet confirmed projects
- Lessons learned that may be reused elsewhere
- Reusable prompts and prompt design standards

## What does not belong here

- Project-specific plans and progress: place these under `../01_Projects/`.
- Learning exercises and study notes: place these under `../03_Learning/`.
- Important decisions and their rationale: place these under `../06_Decisions/`.

## Prompt Library

The [Prompt Library](Prompt_Library/README.md) contains model-independent prompts for workspace assistance, research, knowledge curation, document review, and prompt engineering. Read its standards before creating or substantially changing reusable prompts.

## Suggested structure

Create a subfolder or file only when real content requires it. Avoid creating empty categories in advance.

Possible organization:

- `Research/` — researched topics and summaries
- `Technical/` — reusable technical knowledge
- `Ideas/` — uncommitted ideas and concepts
- `Resources/` — useful links, tools, and references
- `Prompt_Library/` — reusable prompts and their design standards

## Writing guidelines

- Give each note a clear, specific title.
- Record the source and date when relevant.
- Separate verified facts from interpretations and open questions.
- Prefer concise summaries with links to original sources.
- Do not store passwords, API keys, tokens, or other secrets.

## Review notes (2026-12-05)

- Fixed: the three sibling-folder paths in "What does not belong here" now carry the `../` prefix (`../01_Projects/`, `../03_Learning/`, `../06_Decisions/`). As written they resolved inside `02_Knowledge/`, where those folders do not exist. Targets verified live at the repo root on 2026-12-05: each folder's `README.md` fetched via raw.githubusercontent.com returned HTTP 200.
- Verified: the Prompt Library link `Prompt_Library/README.md` returns HTTP 200 live; the `02_Knowledge/` directory listing confirms `Prompt_Library/` exists.
- Checked, no change: the suggested subfolders `Research/`, `Technical/`, `Ideas/`, `Resources/` do not exist yet. That matches the file's own rule ("Create a subfolder or file only when real content requires it"), so nothing was added.
- Typo pass: no typos found. No Arabic strings in this file, so the `arCopy.test.ts` Arabic-copy rules (read before this pass) do not apply here.

## Index

- [Ideas backlog and prompt sources](Ideas_Backlog.md)
- [Prompt Library](Prompt_Library/README.md)
