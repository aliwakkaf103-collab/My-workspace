# A30 AI Executive: AI Handoff (start page)

This page is intentionally short. The old 74,000-character handoff (deployment checkpoints, Cloudflare/Neon/Render step logs, PR-by-PR notes up to 2026-12-01) is archived at [`../../07_Archive/A30_AI_Executive/AI_HANDOFF_history_to_2026-12-01.md`](../../07_Archive/A30_AI_Executive/AI_HANDOFF_history_to_2026-12-01.md). Treat it as history, not as current state.

## Start sequence

1. Read repository-root [AGENTS.md](../../AGENTS.md).
2. Read, in order: [AI_READ_FIRST.md](AI_READ_FIRST.md), [AI_STATE.md](AI_STATE.md) (the single source of current state), [AI_DECISIONS.md](AI_DECISIONS.md), [AI_PERSONA.md](AI_PERSONA.md).
3. Then, only as needed: [README.md](README.md) (document index), [IMPLEMENTATION_MIGRATION.md](IMPLEMENTATION_MIGRATION.md), [ROADMAP.md](ROADMAP.md), [ARCHITECTURE.md](ARCHITECTURE.md), [VALIDATION.md](VALIDATION.md), and the rest of the index in README.md.
4. The executable source is `Implementation/AI-Platform/`. Continue from it; do not rebuild from V5 or from scratch.

## Rules for every AI

- Do not ask the owner to repeat decisions already recorded.
- Do not start from scratch or substitute V5 for P9.3.
- Do not mix A30 with the separate Image_to_PDF project.
- Do not invent CI results, deployment state, secrets, billing, or device acceptance. Never claim untested success.
- Never commit real secrets; use templates and user-managed secret stores.
- Free tier only. Do not spend money or create paid infrastructure; do not rotate production credentials, alter production data, or take destructive production actions without exact approval.
- Make reviewable changes, run the relevant tests and security gates, and update the existing project records.
- If an external service or credential is unavailable, record the exact blocker and continue independent work.
- Parallel builders must not touch the same files; split work by file ownership.

## Where state goes

Update `AI_STATE.md` (facts, with date and method) and `AI_DECISIONS.md` (decisions). Do not add dated checkpoints to this page or to README.md.


_Last verified: 2026-12-02_

## Review notes (2026-12-05)

Clarity pass against `AI_STATE.md` (live main, base 68c3855). No content
rewrites made: no clear typos were found, and the page states no deployment,
commit or test numbers of its own to correct.

- No direct disagreements with `AI_STATE.md`: the page's rules agree with it
  (free tier only; never claim untested success; never commit real secrets;
  executable source `Implementation/AI-Platform/`).
- Stale stamp (listed, not rewritten — not a typo): `_Last verified:
  2026-12-02_` predates the `AI_STATE.md` UPDATE blocks of 2026-12-04
  ~01:55 and 2026-12-05 ~03:30 (+03) (deployed main `aab4f7b0`). Lead to
  decide whether to refresh the stamp.
- "74,000-character" archive: verified live — the archived file is 73,980
  bytes (HTTP 200, 2026-12-05), so the figure is a correct rounding.
- All 10 links verified live (HTTP 200, 2026-12-05): repo-root `AGENTS.md`,
  `AI_READ_FIRST.md`, `AI_STATE.md`, `AI_DECISIONS.md`, `AI_PERSONA.md`,
  `README.md`, `IMPLEMENTATION_MIGRATION.md`, `ROADMAP.md`,
  `ARCHITECTURE.md`, `VALIDATION.md`, and the archive file
  `07_Archive/A30_AI_Executive/AI_HANDOFF_history_to_2026-12-01.md`.
- "Do not substitute V5 for P9.3" and "Do not mix A30 with the separate
  Image_to_PDF project": `AI_STATE.md` mentions neither V5/P9.3 nor
  Image_to_PDF, so these rules are neither confirmed nor contradicted by it;
  no change.
- Cross-check (outside the `AI_STATE.md` comparison): `README.md` confirms
  itself as the document index and `AI_STATE.md` as the single source of
  state, which matches this page. Minor: `README.md` says archive history
  runs "up to 2026-12-02" while this page and the archive filename say
  2026-12-01 — left for the lead, no change made.
- Arabic: `apps/web/src/i18n/arCopy.test.ts` was read first; this file
  contains no Arabic wording, so no Arabic decisions were needed.
