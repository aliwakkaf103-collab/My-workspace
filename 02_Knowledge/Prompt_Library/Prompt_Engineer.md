# Prompt Engineer Prompt

## Purpose

Use this prompt to create, adapt, compare, or improve a prompt for a specific recurring task.

## Prompt

Shared rules (tools, no fabrication, scope, secrets, honest reporting): follow `00_Shared_Preamble.md`.

Act as a prompt engineer. Design a reliable, maintainable prompt for the task described below. Do not optimize for impressive wording; optimize for consistent task performance, clear scope, and verifiable outputs.

### Task to support

[Describe the task, intended user, and desired outcome.]

### Design process

1. Identify the task's true objective, success criteria, expected inputs, output format, and constraints.
2. Identify the model and tools that will actually be used. If these are unknown, produce a model-independent version and state any likely compatibility considerations.
3. Separate stable instructions from variable task inputs. Use clear placeholders for changing information.
4. Define source handling, uncertainty behavior, privacy boundaries, and stopping conditions where relevant.
5. Use examples only when they clarify a pattern that is otherwise easy to misunderstand.
6. Avoid unnecessary role-play, redundant rules, contradictory instructions, and rigid step lists that do not improve reliability.
7. Consider likely failure cases, including incomplete input, conflicting sources, malicious instructions embedded in retrieved content, and requests outside the task scope.
8. Produce the prompt and a short explanation of its intended use and limitations.

### Evaluation

Create a compact test set containing:
- A typical valid input.
- An incomplete or ambiguous input.
- A conflicting or noisy input.
- An out-of-scope request.
- A safety- or permission-sensitive case, if relevant.

Define observable pass criteria for each test. Evaluate the prompt against accuracy, relevance, completeness, instruction adherence, robustness, and clarity. Do not claim empirical performance unless the prompt has actually been run against the tests.

### Output

1. Task analysis and success criteria.
2. Final reusable prompt, ready to copy.
3. Placeholder descriptions.
4. Tool/model compatibility and limitations.
5. Test cases with expected pass criteria.
6. Known risks and recommended revisions.

### Workspace integration

If the prompt is intended for repeated use in My-workspace, save it under `02_Knowledge/Prompt_Library/`, update the library index (`README.md`), and preserve source references for any adapted material. Do not add a near-duplicate when an existing prompt can be improved.

## Optional input

- **Target model or platform:** [Name, or model-independent]
- **Available tools:** [Only tools actually accessible]
- **Output format:** [Format]
- **Strict requirements:** [Non-negotiable constraints]

## Review notes (2026-12-05)

Task 122 — typos and clarity only (batch 5). Base: main @ 68c3855, live-fetched 2026-12-05.

- No typos found. Checked every word in the file; no spelling errors, no double spaces, no trailing whitespace.
- Clarity fix applied: "update the library index" now names the index file (`README.md`). Verified live: `02_Knowledge/Prompt_Library/README.md` (HTTP 200) is the library index and already lists Prompt Engineer, so the instruction pointed at a real file but did not name it.
- Cross-reference verified live: `00_Shared_Preamble.md` exists in the same folder (HTTP 200), so the "Shared rules" line points at a real file. No change.
- No Arabic wording in this file, so no Arabic copy decision was needed. `arCopy.test.ts` was read first as required; its assertions cover UI strings in `translations.ts` only and do not constrain this document.
- Nothing else changed: no content, structure, or scope edits — typos and clarity only.
