# READ THIS FIRST (any AI working on A30)

You are an AI about to work on the A30 AI Executive. Before any other file, read these four, in this order. They are written for you, not for humans. They are short on purpose.

1. **AI_STATE.md** — what actually works and what is broken right now, with verification dates. Trust it over every other document in this repo, because it only contains verified facts.
2. **AI_DECISIONS.md** — the running decision log: each decision, why, what was rejected, dated. Do not relitigate settled decisions; add new ones at the bottom.
3. **AI_PERSONA.md** — who the owner is, how he talks, his rules. His chat messages override every document, including this one.
4. Then `docs/INDEX.md` and `docs/OPEN_ITEMS.md` in `Implementation/AI-Platform/` (where everything is, and the single open-work list).

Then, and only then, the human-oriented documentation set indexed in `README.md` (README.md index, ROADMAP.md, ARCHITECTURE.md, ...). Those are broader but partly written with ChatGPT assistance and may describe aspiration as fact. When this folder and the older docs disagree, this folder wins; when any document and the owner's own words disagree, his words win.

Rules that apply to every AI here: never claim untested success; free tier only; only the lead merges to `main`, and only after a green full gate, under the owner's standing grant (builders and helpers never merge; credential and public-material changes on the owner's accounts still need his own OK); do not modify or delete his existing material.
- Parallel builders must not collide on files. Notify the owner when a batch goes live.

_Last verified: 2026-12-05_

## Review notes (2026-12-05)

Task 85 (link check, branch `muse/ai-read-first-review`): every file this document names was checked live against branch `main` (base commit 68c3855) via raw.githubusercontent.com on 2026-12-05. All returned HTTP 200; no broken names found.

Files named directly in this document (all exist):
- `AI_STATE.md`
- `AI_DECISIONS.md`
- `AI_PERSONA.md`
- `Implementation/AI-Platform/docs/INDEX.md`
- `Implementation/AI-Platform/docs/OPEN_ITEMS.md`
- `README.md`
- `ROADMAP.md`
- `ARCHITECTURE.md`

Files in the wider set indexed in `README.md` (all exist):
- `AGENTS_AND_SKILLS.md`
- `AI_HANDOFF.md`
- `BUSINESS_AND_RESOURCE_GOVERNANCE.md`
- `DATA_AND_API_CONTRACTS.md`
- `DECISIONS.md`
- `MASTER_ARCHITECTURE.md`
- `PROJECT_HISTORY.md`
- `REQUIREMENTS.md`
- `SECURITY.md`
- `TRACEABILITY.md`
- `UX_AND_COMMUNICATION.md`
- `VALIDATION.md`
- `SECURITY.md` at the repo root (named in `README.md` as `../../SECURITY.md`)

Broken names: none.

No Arabic wording was changed in this task, so no Arabic copy decision was needed. `arCopy.test.ts` was read first per the task rules (live fetch from `main`, HTTP 200, 105 lines).
