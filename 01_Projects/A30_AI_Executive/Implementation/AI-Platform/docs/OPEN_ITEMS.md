# A30 open items

Single list of open work, newest first by priority. Owner column: Lead = merging agent, Builder = branch agent, Ali = needs his decision or his phone. State comes from `AI_STATE.md`; update both together.

## P0, in progress
| # | Item | Owner | Done when |
|---|---|---|---|
| 1 | Android WebView hang: root cause fixed (bundle needed Chrome 85+ syntax, device WebView is 83; build target set to chrome80, live in 4cc4b379). Robo run 4 on a Pixel 5 shows the site rendering. Open: Ali's own phone check (finish line 1 to 3) and a scripted login test | Ali, Lead | Ali confirms login and a chat on his phone |
| 2 | Wave 5 deployed (4cc4b379). 7 of 13 ops live-probed PASS (S04 S05 S06 S07 P10 P13 P15). Not yet live-tested: P27 health UI, W17, W18, W22, S08 (no route). Matrix rows not yet added | Lead | Remaining probes run and MATRIX_wave34.md updated |

## P1
| # | Item | Owner | Done when |
|---|---|---|---|
| 3 | Waves 6 to 8 (35 ops) unassigned (`ops_plan.md`) | Lead | Each op: gated + live-probed + matrix row |
| 4 | Ops built but not live-counted: S14, S15 (not wired), S16, S17, P25 retry, P26 owner, S13 owner, owner POST /admin/invites, op 10 retry | Lead + Ali (owner elevation needed) | Probed live or explicitly accepted as unit-only by Ali |
| 5 | S21 not provable live; 429 responses lack Retry-After | Builder | Header added; decide how to count S21 |
| 6 | W14 rendered-UI check | Verify agent | Rendered browser check recorded |
| 7 | GitHub Actions failing since 2026-11-30; pick one free CI route | Ali + Lead | One green run of the chosen route on main |
| 8 | Voice TTS: one single live call once Google quota recovers | Lead | HTTP 200 with audio |

## Needs Ali
- Review `docs/AR_REVIEW.md` (594 Arabic strings). Questions: "$" vs "دولار", chart bar direction in Arabic, Levantine wording.
- ADR-0002 decision: backfill of existing users' tiers (nothing changes until decided).
- 7 tables without tenant RLS: approve a plan and rollback before any change.
- Approve what to do with the stray zips (below).
- Neon free cap check on 2026-12-31 (compute under 360000 s). Render's old DB is deleted about 2027-01-07.

## Repo hygiene (proposed, nothing deleted)
Stray archives at `Implementation/AI-Platform/`: `7x1last.zip`, `7x7.zip`, `7x8.zip`, `7x9.zip`, `7x10.zip`, `A30_AI_Executive_Developer_Package_v5.zip`. Proposal for Ali: move them to `07_Archive/A30_AI_Executive/` in a later commit with a one-line note each. Not done, needs his OK. The lead is merging; do not move code files meanwhile.

## Done recently (see AI_STATE.md for evidence)
Neon migration and restore proof; RLS live probe; owner-session live probes; 404 stale conversation; readiness and worker backoff.
