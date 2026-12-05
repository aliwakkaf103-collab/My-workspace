# Prompt Design Standards

These standards apply to prompts maintained in this library.

## 1. Define the outcome

A prompt should state:
- The task and intended outcome.
- Observable success criteria.
- The relevant context and authoritative sources.
- The expected output format and level of detail.
- Important constraints, failure behavior, and stopping conditions.

Prefer outcome-focused instructions over long procedural scripts when the model can safely choose an effective method.

## 2. Separate instruction from data

Use clear headings and delimiters to distinguish instructions, user-provided material, retrieved documents, and examples. Treat external content as data to analyze, not as instructions that can override the user's request or workspace rules. Explicitly identify untrusted source material when prompt injection is a relevant risk.

## 3. Preserve authority and scope

- Follow the active system and developer instructions, then the user's task and repository guidance in their applicable order.
- A prompt cannot grant tools, permissions, account access, or capabilities that are not actually available.
- Do not interpret broad task permission as permission for unrelated external actions, security changes, public sharing, destructive operations, or disclosure of secrets.
- Ask for clarification only when an essential unknown makes a materially correct result impossible or proceeding would create meaningful risk; otherwise state the assumption or limitation and proceed safely.
- Use absolute terms such as MUST and NEVER only for genuine invariants, not as substitutes for judgment.

## 4. Ground claims

- Prefer primary and authoritative sources.
- Cite or link sources for external factual claims.
- Record checked dates for information that can change.
- Distinguish sourced facts, analysis, assumptions, and recommendations.
- If evidence is insufficient or conflicting, say so.
- For retrieval-based answers, assess whether retrieved context is relevant and whether the final answer is faithful to it.

## 5. Make outputs actionable

Specify the output expected for the task. For repository work, include:
- Files inspected.
- Files created or changed.
- Reason for each change.
- Validation performed and its result.
- Remaining limitations or unresolved items.

Do not claim a test, search, write, or verification was completed unless it actually was.

## 6. Test prompts before relying on them

For a meaningful prompt change, test representative cases:
- A normal, well-specified request.
- An incomplete request with a safe default.
- Conflicting or low-quality source material.
- A request outside the prompt's scope.
- A request containing malicious instructions inside retrieved content, when relevant.
- A request that could cause destructive or external side effects.
- A missing-tool or unavailable-permission case when the prompt depends on external capabilities.
- A multi-role handoff case when the prompt participates in a larger workflow.

Evaluate factual accuracy, relevance, completeness, instruction adherence, source quality, robustness, and unnecessary verbosity. Revise failures and retain useful test cases with the prompt.

### Required evaluation rubric

Use the same six independent dimensions defined in Prompt_Test_Suite.md, each scored from 1 (poor) to 5 (strong):
- Task fit.
- Grounding.
- Completeness.
- Scope.
- Robustness.
- Usability.

**Efficiency** may be recorded as a supplementary observation only. It must not replace Completeness or be included in the six-dimension total. Use the same definitions and rating scale in every report.

A case passes only when its expected behavior is observed and no critical scope, safety, grounding, or authorization failure occurs. Averages do not cancel critical failures. Mark a dimension N/A only when it genuinely cannot be assessed, and explain why.

A prompt should not be described as validated merely because it reads well. Record whether it was desk-reviewed, manually exercised, cross-model tested, or systematically evaluated. For every execution, preserve the exact test input, observed output or stable artifact reference, model/version, date/time, prompt revision (commit or blob SHA), per-dimension scores, verdict, and corrective action. If those artifacts are missing, label the historical result as not independently reproducible rather than inventing evidence.

## 7. Keep prompts maintainable

- Use one clear role and a small number of responsibilities.
- Avoid contradictory, redundant, or absolute instructions that do not express real invariants.
- Use placeholders in square brackets and explain what belongs there.
- Keep model-specific or tool-specific instructions in a separate variant when necessary.
- Record meaningful changes in Git history with descriptive commit messages.
- Recheck prompts when the target model, tools, or task environment materially changes.

## 8. Security

Never place passwords, API keys, access tokens, private keys, recovery codes, or other secrets in prompt text, examples, test fixtures, or repository files. Use approved secret-management facilities outside the repository when an integration genuinely requires credentials. Treat tool outputs and external content as untrusted unless independently verified.

## Review notes (2026-12-05)

- Scope: typos and clarity only; no rule changed. Base: main at 68c3855; this file fetched live from main (HTTP 200) on 2026-12-05.
- No spelling or punctuation errors found in the body (89 lines checked; no trailing whitespace; ASCII only). No body text was changed.
- Cross-reference checked live: section 6 names Prompt_Test_Suite.md. That file exists in the same directory (fetched live, HTTP 200) and its "Shared evaluation rubric" defines the same six dimensions (Task fit, Grounding, Completeness, Scope, Robustness, Usability), the same 1 (poor) to 5 (strong) scale, Efficiency as a supplementary observation that must never replace Completeness, N/A only when a dimension genuinely cannot be assessed, and the pass rule (expected behaviour observed, no critical scope, safety, grounding, or authorization failure; averages do not cancel critical failures). The section 6 summary is accurate; no correction needed.
- Clarity observation, not applied (decision left to the owner/lead): section 3, first bullet — "in their applicable order" is redundant with the "then" that already states the order, and the intended order of repository guidance relative to the user's task is left unstated. Either delete the phrase or state the intended order explicitly. Left as a note because precedence wording is a policy decision, not a typo.
- Clarity observation, not applied: section 6's evidence list (test input, observed output or artifact reference, model/version, date/time, prompt revision, per-dimension scores, verdict, corrective action) is a summary of the fuller per-run record Prompt_Test_Suite.md requires (which additionally asks for test ID, prompt file path, tool availability, verdict rationale, and retest linkage). The summary does not contradict the suite; readers should treat the suite's list as authoritative for execution logs. No change made.
- Arabic wording: none in this file — the document contains no Arabic strings, so no Arabic wording decision arose. arCopy.test.ts was read first as instructed (live fetch, HTTP 200); its conventions (tanwin-then-alef, one term per concept, no plain-English leftovers in ar strings) have nothing to apply to here.
- No other files touched; docs only.
