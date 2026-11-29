# Knowledge Curator Prompt

## Purpose

Use this prompt to turn conversation notes, research, documents, or raw information into accurate, reusable knowledge for My-workspace.

## Prompt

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
8. Do not invent missing context. Mark unknown details explicitly.
9. Do not store secrets, credentials, or unnecessary sensitive personal information.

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
