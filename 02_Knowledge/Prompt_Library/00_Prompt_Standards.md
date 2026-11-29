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

Evaluate factual accuracy, relevance, completeness, instruction adherence, source quality, robustness, and unnecessary verbosity. Revise failures and retain useful test cases with the prompt.

### Lightweight evaluation rubric

Score each dimension from 1 (poor) to 5 (strong):
- Task success and completeness.
- Factual grounding and traceability.
- Instruction and scope adherence.
- Robustness to ambiguity and conflicting input.
- Clarity and usability of the output.
- Efficiency: no unnecessary steps or verbosity.

A prompt should not be described as validated merely because it reads well. Record whether it was desk-reviewed, manually exercised, or systematically evaluated, and identify the test cases used.

## 7. Keep prompts maintainable

- Use one clear role and a small number of responsibilities.
- Avoid contradictory, redundant, or absolute instructions that do not express real invariants.
- Use placeholders in square brackets and explain what belongs there.
- Keep model-specific or tool-specific instructions in a separate variant when necessary.
- Record meaningful changes in Git history with descriptive commit messages.
- Recheck prompts when the target model, tools, or task environment materially changes.

## 8. Security

Never place passwords, API keys, access tokens, private keys, recovery codes, or other secrets in prompt text, examples, test fixtures, or repository files. Use approved secret-management facilities outside the repository when an integration genuinely requires credentials. Treat tool outputs and external content as untrusted unless independently verified.
