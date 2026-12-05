# A30 open items

Single list of open work, newest first by priority. Owner column: Lead = merging agent, Builder = branch agent, the owner = needs his decision or his phone. State comes from `../../AI_STATE.md`; update both together.

## P0, in progress
| # | Item | Owner | Done when |
|---|---|---|---|
| 1 | Android WebView hang: root cause fixed (bundle needed Chrome 85+ syntax, device WebView is 83; build target set to chrome80, live in 4cc4b379). Robo run 4 on a Pixel 5 shows the site rendering. Open: the owner's own phone check (finish line 1 to 3) and a scripted login test | the owner, Lead | the owner confirms login and a chat on his phone |
| 2 | Wave 5 deployed (4cc4b379). 7 of 13 ops live-probed PASS (S04 S05 S06 S07 P10 P13 P15). Not yet live-tested: P27 health UI, W17, W18, W22, S08 (no route). Matrix rows not yet added | Lead | Remaining probes run and MATRIX_wave34.md updated |

## P1
| # | Item | Owner | Done when |
|---|---|---|---|
| 3 | Waves 6 to 8 (35 ops) unassigned (`ops_plan.md`) | Lead | Each op: gated + live-probed + matrix row |
| 4 | Ops built but not live-counted: S14, S15 (not wired), S16, S17, P25 retry, P26 owner, S13 owner, owner POST /admin/invites, op 10 retry | Lead + the owner (owner elevation needed) | Probed live or explicitly accepted as unit-only by the owner |
| 5 | S21: Retry-After + per-route limits shipped on main (route_limits.py + middleware, unit-tested). Open: how to count S21 - unit-only by design, or a cheap low-limit live probe | Lead | Counting decision recorded in ../../AI_STATE.md |
| 6 | W14 rendered-UI check: DONE 2026-12-04 on b814d162 (wrong-password login renders Arabic text in AR and "Invalid credentials" in EN, headless Chrome). Only the one login code was rendered; other codes are in the served table only | Lead | Closed for the login code |
| 7 | GitHub Actions: failures 2026-11-30 to 12-03 were a billing block on the private repo; repo is public since 2026-12-04 and runs are green (Android build, emulator). Open: on-device login run needs QA secrets in GitHub (the owner) | the owner | Optional: secrets added, or accept no on-device login run |
| 8 | Voice TTS: one single live call once Google quota recovers | Lead | HTTP 200 with audio |

## Post-v1
- Owner requirement gaps (2026-12-05, see `../../../REQUIREMENTS_COVERAGE.md`): (a) OR-07 no speed target for the Android app, only a web budget; (b) OR-17 an always-on independent agent that keeps testing the defence is not built, M10 is a proposal and the current auditor is not independent; (c) OR-02 phone calls and speaking for the owner have no feature yet.
- Memory category taxonomy mismatch (found in PG triage 2026-12-05): the E10 freshness service has thresholds for categories "task" and "project", but the PG CHECK constraint allows only preference/fact/project_context/instruction/reference. Lead decision: do not widen the CHECK (no prod Neon migrations without the owner); POST /memory/items returns a clean 422 for them (pinned by test_memory_category_422.py). Open: align the service thresholds with the 5 stored categories or keep them for future use.
- Google OAuth login-CSRF (state not bound to a browser cookie, INFO): parked 2026-12-04. Branch `fix-google-oauth-state-cookie` (f755743b) is not merged. Web and API are different sites on onrender.com, so a state cookie set from the cross-site fetch is dropped (SameSite=Lax) or blocked by Safari ITP and third-party cookie limits (SameSite=None), which would break Google sign-in. Cleaner path: serve web and API from one registrable domain, or move the callback to the web origin.
- Google sign-in inside the Android wrapper: today the flow opens the system browser and the session lands there, not in the app, so the button is hidden in the app's WebView (v1 decision 2026-12-04, `fix-web-google-btn-android`). Proper fix: custom-tab + deep-link back into the app, wiring the unused `WebPolicy.isExternalAuth`.

## Needs the owner
- Review `AR_REVIEW.md` (594 Arabic strings). Questions: "$" vs "دولار", chart bar direction in Arabic, Levantine wording.
- ADR-0002 decision: backfill of existing users' tiers (nothing changes until decided).
- RLS on the 7 flagged tables: RESOLVED 2026-12-04, no approval needed. contacts hardened (migration 0036, live); the 4 pre-auth tables (email_login_codes, invite_codes, mail_deliveries, password_reset_tokens) stay without RLS by design - runtime connects as ai_app_user so no GUC policy fits; they store hashes only and are app-layer controlled (accepted risk, rls-audit-7-tables.md v2); users/tenants deferred pending ADR-0002.
- Approve what to do with the stray zips (below).
- Neon free cap check on 2026-12-31 (compute under 360000 s). Render's old DB is deleted about 2027-01-07.

## Repo hygiene (proposed, nothing deleted)
Stray archives at `Implementation/AI-Platform/`: `7x1last.zip`, `7x7.zip`, `7x8.zip`, `7x9.zip`, `7x10.zip`, `A30_AI_Executive_Developer_Package_v5.zip`. Proposal for the owner: move them to `03_Archive/A30_AI_Executive/` in a later commit with a one-line note each. Not done, needs his OK. The lead is merging; do not move code files meanwhile.

## Done recently (see ../../AI_STATE.md for evidence)
Neon migration and restore proof; RLS live probe; owner-session live probes; 404 stale conversation; readiness and worker backoff; weekly Neon backup verification scheduled and run (../scripts/neon_backup.py: read-only pg_dump -Fc, AES-256 encrypted, size/table-count/sha256 printed, decrypt path verified).


## Live-proven 2026-12-04 (prod f2e6578e, qa28)
- s08 owner-only 403, logged-out 401; login and wrong-password error; memory import skips key-shaped text; B1 chat send and reply (API); AR 390 px probe 16 of 16 screens (34 PASS); command palette; CSP meta with 0 browser violations; prod alembic head 0036_contacts_rls; emulator cold start, 0 FATAL, language button fixed.
- Deployed but unit-only: chat reply fallback, worker task failure path, error reporting events, invite uses race, documents project tenant check, session expiry notice, boot retry and timeout, Google button hidden in the app.
- Not live: security response headers (../render.yaml ignored; dashboard step in `RENDER_HEADERS_STEP.md`, the owner, optional), lang-split (re-merged and live in b814d162; EN and AR cold login and EN to AR toggle probed on prod), weekly digest, owner paths.

## Added 2026-12-05
| # | Item | Owner | Done when |
|---|---|---|---|
| 9 | Standing backlog of 100+ tasks, worked as execution, inspection (batches of 25) and publish (batches of 50 with a rollback point). See `BACKLOG_PROCESS.md` | Lead + fronts | Never idle |
| 10 | Android hardening (log redaction, cleartext, download cap) is merged and CI-green; run it on a real device with a fresh APK | Lead + owner phone | Device login and one chat message pass |
| 11 | Memory "Load more" (B041) and immutable asset headers (B042): check on the emulator and in production | Lead | Smoke step or probe recorded |
| 12 | Smoke write checks: split the document check from the task check; the task check may start a model run, so it stays off in production | Lead | Documents-only flag lands |
| 13 | Account self-delete and cold-start patch stay held until the owner decides after the handover | Lead | Real purge tested on a throwaway account first |
| 14 | Outside AI branches (`muse/<topic>`): review as patches, never merge blindly | Lead | Each branch verified or rejected |

## Review notes (2026-12-05)

Task 39 (branch muse/open-items-currency): each open item compared live against 01_Projects/A30_AI_Executive/AI_STATE.md and docs/PROJECT_STATUS.md, both fetched HTTP 200 from raw.githubusercontent.com on 2026-12-05. apps/web/src/i18n/arCopy.test.ts was read first; this note adds no Arabic wording, so its tanwin-then-alef rule and the sfStep2 rule were not triggered. No content lines were changed: no clear typos were found, and every fact, number and date stays as written unless a checked source below says otherwise.

- Current, confirmed in both comparison sources: items 1 (Android WebView hang; owner phone check and scripted login test still open), 2 (Wave 5, 7 of 13 live-probed PASS), 3 (Waves 6-8, 35 ops, unassigned), 4 (S14/S15 not wired; S16/S17/P25/P26/S13/owner POST /admin/invites/op 10 retry unit-only), 7 (GitHub Actions green after going public 2026-12-04; on-device login run still needs QA secrets), 8 (Voice TTS, one live call still to prove), 10 (Android hardening CI-green, no device run), 11 (memory "Load more" B041 and immutable headers B042, no emulator check yet), 13 (account self-delete and cold-start patch held, not deployed), 14 (muse/<topic> branches reviewed as patches, never merged blindly). Sources: AI_STATE.md update 2026-12-05 ~03:30 and PROJECT_STATUS.md (live build aab4f7b0; Known gaps; Backlog and counters).
- Current, confirmed in AI_STATE.md: item 9 (standing backlog 100+ tasks; batches of 25/50) also matches PROJECT_STATUS.md "Backlog and counters"; item 12 (smoke write checks opt-in, not run against production) matches the AI_STATE.md 2026-12-05 update.
- Item 5 (S21): still open. AI_STATE.md records that observed 429 responses carry no Retry-After header because older login limiters trigger first; that does not contradict the shipped-code claim in this file, and no counting decision is recorded in either comparison source. Left as written.
- Item 6 (W14): discrepancy, left as written for the lead to reconcile. This file records DONE 2026-12-04 on b814d162 with the wrong-password login rendered in AR and EN. AI_STATE.md (update 2026-12-04 ~01:55 block) still calls W14 partial, "not checked in a rendered UI", and its 2026-12-05 update block does not mention W14, so it does not supersede that line. PROJECT_STATUS.md does not mention W14.
- RLS ("Needs the owner"): this file matches the newer AI_STATE.md block (2026-12-04 ~01:55): contacts hardened, migration 0036, live; the 4 pre-auth tables without RLS by design; users/tenants deferred pending ADR-0002. Note for the lead: AI_STATE.md's older "Failing or not verified" bullet still lists contacts among the 7 tables with no tenant RLS; that is AI_STATE.md's own stale line, not this file's.
- "Live-proven 2026-12-04 (prod f2e6578e, qa28)": commit f2e6578e is not named in AI_STATE.md or PROJECT_STATUS.md, which name 4cc4b379, 0188d09d, aab4f7b0 and 6100afc2. Left as written; lead to confirm provenance.
- Item 2, "Matrix rows not yet added": neither comparison source says whether MATRIX_wave34.md rows were added since. Left as written; unverified, not marked stale.
- Not covered by either comparison source, left as written: the two Post-v1 Google items (OAuth login-CSRF branch fix-google-oauth-state-cookie; Android sign-in custom-tab fix), the AR_REVIEW.md review (594 strings), the stray-zips proposal, and the "Done recently" weekly Neon backup line. A GitHub API check of the stray-zip files was rate-limited, so their presence was not verified live.
- Deploy-commit note: this file cites 4cc4b379-era commits as provenance of fixes (historical, still true). Current deployed commit per both comparison sources is now aab4f7b0, rollback point 6100afc2. No change made; provenance is historical, not a current-deploy claim.
- Neon dates: the 2026-12-31 free-cap check is still ahead (today 2026-12-05) and the Render old-DB deletion about 2027-01-07 matches AI_STATE.md. Both left as written.

Task 159 (branch muse/links-open-items): links-and-paths second pass on HEAD 3211453d ("MUSE_TASKS: batch 7 (179-228)", 2026-12-05 11:16 +03), verified by raw.githubusercontent.com fetches (200 = exists, 404 = does not). All relative paths resolved against this file's own folder, docs/.

- Fixed (plainly wrong as written): bare `AI_STATE.md` (3 places: intro, item 5, "Done recently") to `../../AI_STATE.md`; `docs/AR_REVIEW.md` to `AR_REVIEW.md`; `docs/rls-audit-7-tables.md` to `rls-audit-7-tables.md`; `scripts/neon_backup.py` to `../scripts/neon_backup.py`; bare `render.yaml` to `../render.yaml`. Each target fetched HTTP 200; each as-written form fetched 404 (docs/AI_STATE.md, docs/docs/AR_REVIEW.md, docs/docs/rls-audit-7-tables.md, docs/scripts/neon_backup.py, docs/render.yaml).
- Verified correct as written (same-dir bare names, HTTP 200 in docs/): `ops_plan.md`, `MATRIX_wave34.md`, `RENDER_HEADERS_STEP.md`, `BACKLOG_PROCESS.md`.
- Verified existing elsewhere: `route_limits.py` at Implementation/AI-Platform/apps/api/app/route_limits.py (HTTP 200); branches `fix-google-oauth-state-cookie` and `fix-web-google-btn-android` both return 200 on their GitHub tree pages.
- Cannot decide, left as written: the stray-zips line. All six named zips return 404 at 01_Projects/A30_AI_Executive/Implementation/AI-Platform/ on this HEAD, and the proposed destination folder 01_Projects/A30_AI_Executive/03_Archive/A30_AI_Executive/ also 404s (GitHub tree page). Either the zips were already moved or deleted, or the hygiene section is stale; lead to confirm before the proposal is acted on. The folder paths `Implementation/AI-Platform/` and `03_Archive/A30_AI_Executive/` are shorthand relative to 01_Projects/A30_AI_Executive/, not to this file's folder.
- Not paths: `WebPolicy.isExternalAuth` is a code symbol (not verified - GitHub code search needs sign-in, no file path given to fetch); `muse/<topic>` is a branch pattern; `onrender.com` is a bare domain, not a checkable URL. The task-39 note above is a historical record and was left untouched; its `docs/PROJECT_STATUS.md` and `apps/web/src/i18n/arCopy.test.ts` shorthand paths are relative to the AI-Platform root (both fetch 200 there), not to docs/.
- No Arabic wording added or changed, so the tanwin-then-alef rule was not triggered. No facts, numbers or dates changed.
