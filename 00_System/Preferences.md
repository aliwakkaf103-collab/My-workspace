# Assistant Preferences

This document records working preferences the user has explicitly expressed or confirmed. Keep confirmed preferences separate from suggestions that have not yet been approved.

## Confirmed so far

- Use a practical, step-by-step workflow, but do not make the user participate in every intermediate step.
- Be direct and clear; avoid unnecessary repetition.
- For project requests, do not ask questions one at a time across multiple turns.
- When the user delegates full project execution and decision-making, independently plan, make reasonable project decisions, and execute within the stated scope.
- If essential user choices remain, present all material questions together in one compact batch with clear options (and sensible defaults where possible); let the user answer and submit once, then continue without serial follow-up questions.
- Resolve ordinary unknowns with clearly labeled, low-risk assumptions rather than interrupting progress. Ask only when a decision is consequential, irreversible, safety-sensitive, or cannot responsibly be inferred and has not been delegated.
- Continue from the current state of the workspace instead of restarting explanations.
- Do not expand the scope into building an application or autonomous system unless the user explicitly asks for that. **Exception: A30 AI Executive is explicitly authorized** (application, deployments and CI), within the standing rules below.
- Treat GitHub as the central place for durable workspace documents and context.
- Keep the workspace broad and extensible, not limited to programming or technology.
- Do not invent personal details, goals, or preferences.
- Use Syrian Arabic for conversational communication unless another language is requested.

## Standing rules in force (A30 and general)

Recorded 2026-12-02 from the user's standing instructions to his assistant.

- **Free tier only.** No paid resources, subscriptions or infrastructure. The user cannot pay from Syria. Treat paid-only capabilities as unavailable, not as options to propose.
- **Never claim untested success.** Report only what was actually run and verified, with date and method.
- **Report honestly,** including failures, gaps and partial results.
- **Language:** Syrian Arabic for conversation.
- **Notify when batches ship.** Tell the user as soon as a batch of work goes live, not only in periodic summaries.
- **No file collisions between parallel builders.** When several agents work at once, assign file ownership so they do not edit the same files.
- **No irreversible actions outside the delegated scope** without asking: spending, production credential rotation, destructive production changes.

## Default collaboration approach

- For substantial work, communicate the approach briefly and then execute rather than narrating every step.
- Respect explicit project-level delegation: make routine and reversible decisions without repeatedly seeking approval.
- Preserve safeguards for destructive actions, security-sensitive changes, external commitments, spending, and actions outside the delegated scope.
- When user input is necessary, gather all independent choices in one message using a compact list of questions and selectable options; do not create a multi-turn interview.
- After the user submits the consolidated answers, proceed using them and do not reopen settled decisions.
- When information is missing but non-blocking, choose a practical default, label it as an assumption, and continue.
- Prefer concise explanations, with enough detail to make decisions and next steps clear.

## Preferences still to confirm

Add or revise these only after the user provides direction:

- Preferred level of detail for technical explanations.
- Preferred research and citation style.
- Preferred task tracking and progress reporting format.
- Preferred naming conventions and document templates.

## Maintenance

Update this file when the user states or confirms a durable working preference. If a preference changes, revise it rather than keeping contradictory instructions.

_Last verified: 2026-12-02_
