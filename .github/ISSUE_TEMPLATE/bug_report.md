---
name: Bug report
about: Something in A30 does not work
labels: bug
---

**Where** (screen name, web or Android app):

**What happened:**

**What you expected:**

**Steps to reproduce** (numbered):

**Screenshot** (remove passwords, codes, emails and private text first):

**Time it happened** (approx., include timezone):

Do not paste passwords, tokens or verification codes — issues are public and anyone can read them. For a security problem do not open an issue; see SECURITY.md for how to report it privately.

<!--
Review notes (2026-12-05)

Verified live against main (base 68c3855), no claim changed without a checked source:
- "web or Android app" is correct: the platform README documents apps/web
  (React + TypeScript, Arabic RTL) and an Android release build
  (01_Projects/A30_AI_Executive/Implementation/AI-Platform/README.md).
- "see SECURITY.md" is correct: root SECURITY.md exists (HTTP 200) and says
  "Do not report vulnerabilities or exposed secrets in a public issue."
- The "issues are public" wording added above is sourced from SECURITY.md:
  "This repository was made public by owner decision on 2026-12-04. Treat
  every commit, issue and pull request as readable by anyone."
- "how to report it privately" is sourced from SECURITY.md, "Reporting a
  security concern": use GitHub's private vulnerability reporting if enabled,
  otherwise contact the owner through a private channel.
- arCopy.test.ts was read first (per task rules). This template is English-only;
  no Arabic wording decision was needed — the test guards translations.ts
  strings (tanwin ًا, one term per concept), not this file.
- Sibling template .github/ISSUE_TEMPLATE/feature_request.md uses the same
  style (bold field labels, no version field); this pass keeps the bug template
  consistent with it. config.yml has blank_issues_enabled: false, so these
  templates are the only way to open an issue.

Wording-only changes (no factual claim added or removed):
- "Steps" -> "Steps to reproduce" (clarifies the field asks for reproduction steps).
- "Time it happened (approx.)" -> "(approx., include timezone)" (server logs are
  UTC, reporters are usually local time; without a timezone the time is ambiguous).

Not verified / open items:
- The front-matter label "bug" could not be verified live: the GitHub API
  labels endpoint returned 403 rate-limited for unauthenticated requests from
  this environment. "bug" is a GitHub default label and the template already
  declared it, so nothing was changed on this point; the lead can confirm the
  label exists in repo settings.
- The template does not ask for app version / build. No version field was added:
  no version scheme was found in the live sources checked, and inventing one
  could mislead reporters. Owner/lead decision whether to add one.
- No workflow file touched; no CI behaviour changed (text only).
-->
