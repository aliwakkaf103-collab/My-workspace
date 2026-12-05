# A30 AI Executive: AI Handoff (start page)

This page is intentionally short. The old 74,000-character handoff (deployment checkpoints, Cloudflare/Neon/Render step logs, PR-by-PR notes up to 2026-12-01) is archived at [`../../03_Archive/A30_AI_Executive/AI_HANDOFF_history_to_2026-12-01.md`](../../03_Archive/A30_AI_Executive/AI_HANDOFF_history_to_2026-12-01.md). Treat it as history, not as current state.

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
