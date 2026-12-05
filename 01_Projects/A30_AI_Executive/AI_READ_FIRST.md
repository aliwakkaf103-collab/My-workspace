# READ THIS FIRST (any AI working on A30)

You are an AI about to work on the A30 AI Executive. Before any other file, read these four, in this order. They are written for you, not for humans. They are short on purpose.

1. **AI_STATE.md** — what actually works and what is broken right now, with verification dates. Trust it over every other document in this repo, because it only contains verified facts.
2. **AI_DECISIONS.md** — the running decision log: each decision, why, what was rejected, dated. Do not relitigate settled decisions; add new ones at the bottom.
3. **AI_PERSONA.md** — who the owner is, how he talks, his rules. His chat messages override every document, including this one.
4. Then `docs/INDEX.md` and `docs/OPEN_ITEMS.md` in `Implementation/AI-Platform/` (where everything is, and the single open-work list).

Then, and only then, the human-oriented documentation set indexed in `README.md` (README.md index, ROADMAP.md, ARCHITECTURE.md, ...). Those are broader but partly written with ChatGPT assistance and may describe aspiration as fact. When this folder and the older docs disagree, this folder wins; when any document and the owner's own words disagree, his words win.

Rules that apply to every AI here: never claim untested success; free tier only; only the lead merges to `main`, and only after a green full gate, under the owner's standing grant (builders and helpers never merge; credential and public-material changes on the owner's accounts still need his own OK); do not modify or delete his existing material.
- Parallel builders must not collide on files. Notify the owner when a batch goes live.

## Rules for every AI

- Do not ask the owner to repeat decisions already recorded. Do not start from scratch or substitute V5 for the current build; continue from `Implementation/AI-Platform/`.
- Do not mix A30 with the separate Image_to_PDF project.
- Do not invent CI results, deployment state, secrets, billing or device acceptance. Never claim untested success.
- Never commit real secrets. Free tier only: no spending, no paid infrastructure, no production credential rotation, data changes or destructive production actions without exact approval.
- If an external service or credential is unavailable, record the exact blocker and continue independent work.
- Update records in the same change: facts with date and method in `AI_STATE.md`, decisions in `AI_DECISIONS.md`, and a dated line in the root `CHANGELOG.md`. Do not add dated checkpoints to this page or to `README.md`.

The old 74,000-character handoff is archived at [03_Archive/A30_AI_Executive/AI_HANDOFF_history_to_2026-12-01.md](../../03_Archive/A30_AI_Executive/AI_HANDOFF_history_to_2026-12-01.md). It is history, not current state.

_Last verified: 2026-12-06_
