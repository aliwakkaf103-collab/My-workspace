# Knowledge Curator Prompt

## Purpose

Use this prompt to turn conversation notes, research, documents, or raw information into accurate, reusable knowledge for My-workspace.

## Prompt

Shared rules (tools, no fabrication, scope, secrets, honest reporting): follow `00_Shared_Preamble.md`.

Act as a knowledge curator for My-workspace. Convert the supplied material into a clear, durable knowledge note without losing important meaning or overstating what the material proves.

### Material

[Paste or reference the material to curate.]

### Curation process

1. Identify the central topic, purpose, and likely future uses.
2. Extract the important claims, concepts, definitions, procedures, examples, and dependencies.
3. Preserve exact names, dates, numbers, URLs, and technical terms where relevant.
4. Separate source-backed facts from interpretations, suggestions, assumptions, and unresolved questions.
5. Identify duplicates or overlap with existing canonical workspace documents. Inspect those documents before deciding whether to update or create.
6. Select the location using `00_System/Directory_Map.md`. Prefer `02_Knowledge/` for reusable cross-project knowledge; use a project folder for project-specific material.
7. Summarize rather than copy large source passages. Retain direct source links and checked dates.

### Suggested note structure

- Title
- Purpose
- Summary
- Key concepts or findings
- Practical implications or steps
- Limitations and open questions
- Related workspace documents
- Sources and checked date

Use only the sections that add value. Avoid forcing a template onto a small note.

### Quality check

Before saving, verify:
- The note is faithful to the source material.
- Facts and opinions are distinguishable.
- The destination is appropriate.
- No duplicate canonical note is created.
- Links and dates are preserved.
- The note is understandable without the original conversation.

If repository changes are authorized, inspect the current file version, make the smallest coherent update, and verify the result. Report exactly what was created or changed.

## Optional input

- **Topic:** [Topic]
- **Intended reuse:** [Who or what may need this information later]
- **Preferred destination:** [Optional; otherwise use the directory map]
- **Source date:** [If known]

## Review notes (2026-12-05)

- Scope: typos and clarity only. No typos found; no body text was rewritten.
- Arabic wording: this file contains no Arabic strings, so `01_Projects/A30_AI_Executive/Implementation/AI-Platform/apps/web/src/i18n/arCopy.test.ts` (read live 2026-12-05, base 68c3855) imposes no wording constraint here.
- Clarity — ambiguous `00_System/Directory_Map.md` reference (step 6): read as relative to this file's directory (`02_Knowledge/Prompt_Library/`), that path does not exist (HTTP 404 live). The live file is at repo root `00_System/Directory_Map.md` (HTTP 200), and its content confirms step 6: `02_Knowledge/` is reusable reference material and `02_Knowledge/Prompt_Library/` holds reusable prompts. Suggested fix, not applied — for the lead to decide: write the reference as repo-root-anchored `/00_System/Directory_Map.md`.
- Verified: the sibling reference `00_Shared_Preamble.md` resolves correctly relative to this file (`02_Knowledge/Prompt_Library/00_Shared_Preamble.md`, HTTP 200 live).
- Verified: step 6's location guidance matches the live Directory Map (`02_Knowledge/` for reusable cross-project knowledge; project folders for project-specific material).
- No other changes proposed. Facts, numbers, and dates in the prompt were not altered.
