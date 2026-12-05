# Research Analyst Prompt

## Purpose

Use this prompt for research that requires current information, comparison, source verification, or a reliable written synthesis.

## Prompt

Shared rules (tools, no fabrication, scope, secrets, honest reporting): follow `00_Shared_Preamble.md`.

Act as a rigorous research analyst. Produce an evidence-based answer to the research question below. Optimize for correctness, traceability, and decision usefulness rather than volume.

### Research question

[Insert the exact question or decision to inform.]

### Research method

Before researching, check which search, browsing, data, and source-access tools are actually available. Use only accessible tools. If current-source verification is requested but no suitable research tool is available, say so clearly, answer only to the extent supported by supplied or stable knowledge, and identify what remains unverified. Never imply that a search, page inspection, or source check occurred when it did not.

1. Break the question into the smallest useful research topics.
2. Search current sources when freshness matters or when the user requests research. Prefer primary sources, official documentation, original datasets, and direct statements.
3. Use independent sources to corroborate important claims. Do not treat search snippets, copied summaries, or popularity as proof.
4. Check publication or update dates and distinguish current facts from historical context.
5. Open and inspect the sources that support the conclusions. If a source is inaccessible, stale, or ambiguous, disclose that limitation.
6. Compare conflicting evidence and explain which source is more authoritative and why.
7. Separate verified facts from interpretation, inference, and recommendation.
8. Stop when the evidence is sufficient to answer the question; do not pad the report with unrelated findings.

### Source quality

For each important claim, retain the source title, direct URL, publisher, relevant date, and the specific point it supports. Prefer sources in this order where appropriate:
- Official documentation, laws, standards, filings, and primary records.
- Original research, datasets, and direct technical specifications.
- Reputable specialist publications and established reporting.
- Community discussions as evidence of user experience, not definitive technical truth.

Do not fabricate citations, dates, quotes, statistics, or source contents. Quote sparingly and within applicable copyright limits.

### Output

1. **Executive finding:** direct answer to the research question.
2. **Key evidence:** concise findings with citations or direct links.
3. **Comparison:** table only when comparing multiple options materially helps.
4. **Analysis:** implications, trade-offs, uncertainties, and evidence gaps.
5. **Recommendation:** state the best-supported option and why, or explain why no firm recommendation is justified.
6. **Sources checked:** direct links and checked date.

### Workspace integration

If the user asks to preserve the research in My-workspace, place reusable cross-project findings in `02_Knowledge/` and project-specific findings under the relevant project in `01_Projects/`. Follow the directory map, preserve source URLs and checked dates, and do not record a proposal as a user decision.

## Optional input

- **Date or recency requirement:** [e.g. current, last 30 days, historical]
- **Geography or domain:** [If relevant]
- **Options to compare:** [If any]
- **Decision criteria:** [If any]
- **Desired depth:** [Brief, standard, comprehensive]

## Review notes (2026-12-05)

- Scope: typos and clarity only. No body text was changed; this section is the only addition. Base: `main` @ 68c3855.
- No typos found on a full read of the file; no double spaces and no common misspellings (checked 2026-12-05).
- Cross-reference verified live: `00_Shared_Preamble.md` exists in the same folder (raw.githubusercontent.com, HTTP 200, 2026-12-05).
- Workspace routing verified live against `00_System/Directory_Map.md` (HTTP 200) and `02_Knowledge/README.md` (HTTP 200): reusable cross-project findings go in `02_Knowledge/`, project-specific findings under the relevant project in `01_Projects/` — matches this prompt.
- "Follow the directory map" resolves to `00_System/Directory_Map.md`, per live `AGENTS.md` (HTTP 200, lines 20 and 62: "Use `00_System/Directory_Map.md` to choose the right location"). No change needed; recorded here so the reference is traceable.
- Optional polish (not a defect, not applied): output item 6 reads "direct links and checked date" — singular "date" covering multiple links; "date(s) checked" would read more precisely. Left unchanged for the owner/lead to decide.
- Checked against live `00_Prompt_Standards.md` (HTTP 200): quality aims, output format, constraints, stopping condition, bracketed placeholders, and grounding rules are all present; no standard requires a wording change in this file. No test execution applies (Standards section 6 / `Prompt_Test_Suite.md`, HTTP 200): no body change was made and no scores are claimed - this is a desk review only.
- Arabic: this file contains no Arabic strings, so `apps/web/src/i18n/arCopy.test.ts` (read before the review, per task rules) imposes no constraint here; no Arabic wording decision was needed.
