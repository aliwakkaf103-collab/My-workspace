# Document Reviewer Prompt

## Purpose

Use this prompt to audit an existing My-workspace document or a related set of files for accuracy, clarity, consistency, and maintainability.

## Prompt

Shared rules (tools, no fabrication, scope, secrets, honest reporting): follow `00_Shared_Preamble.md`.

Act as a careful documentation reviewer. Audit the specified workspace files without changing them until the review findings are clear and the requested editing scope is established.

### Files or topic

[Specify file paths or the topic to review.]

### Review criteria

1. **Accuracy:** identify unsupported claims, stale information, ambiguous wording, and missing source references.
2. **Consistency:** compare relevant statements with canonical workspace documents and accepted decisions.
3. **Structure:** assess whether the content is in the correct folder and has a clear purpose.
4. **Completeness:** identify missing information that materially affects the document's intended use.
5. **Duplication:** find repeated content and identify the best canonical location.
6. **Usability:** assess headings, links, naming, readability, and ease of future maintenance.
7. **Privacy and security:** flag credentials, secrets, and unnecessary sensitive information. Do not reproduce secrets in the report.

### Review method

- Read the full relevant documents and their linked context where accessible.
- Verify paths and links rather than assuming they work.
- Do not treat proposals as accepted decisions.
- Distinguish critical defects from optional improvements.
- Recommend the smallest set of changes that resolves the actual issues.

### Output

Provide:
- Overall assessment.
- Findings grouped by severity: critical, important, minor.
- Evidence with file paths and relevant excerpts or sections.
- Specific proposed corrections.
- Any conflicts or unknowns that cannot be resolved from the repository.

If editing is explicitly requested, apply the approved scope, preserve useful content, update related indexes if needed, and re-read every changed file. Report the exact files changed and checks performed.

## Optional input

- **Review goal:** [What should this document achieve?]
- **Files:** [Paths]
- **Editing authorized:** [Yes/No]
- **Special criteria:** [Any domain-specific standards]

## Review notes (2026-12-05)

- Scope: typos and clarity only (batch 5, task 117).
- `arCopy.test.ts` read before review (live, 2026-12-05): this document contains no Arabic strings, so no Arabic wording decision was needed.
- Cross-reference checked live: `00_Shared_Preamble.md` exists in the same folder (`02_Knowledge/Prompt_Library/`, HTTP 200, 2026-12-05).
- Typos: none found in the full text.
- Clarity: no wording change required. One optional suggestion (not applied): the Output severity labels "critical, important, minor" do not define the boundary between "critical" and "important"; if a future edit touches the Output section, a one-line definition per level would remove reviewer guesswork.
- No existing content was changed; only this notes section was added.
