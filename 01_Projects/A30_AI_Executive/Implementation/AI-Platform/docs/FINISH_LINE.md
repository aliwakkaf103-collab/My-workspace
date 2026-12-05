# A30 AI Executive: finish line (no new scope)

> **Update 2026-12-03 ~23:10.** Item 1 (Android): the WebView hang is fixed (build target chrome80, deployed 4cc4b379) and Firebase Robo run 4 on a Pixel 5 shows the site rendering; the owner's own phone check is still open. Item 4 (tally): waves 1 to 4 are 41 live / 4 partial / 6-7 owner-only or unit-only / 1 unprovable of 51; Wave 5 is deployed with 7 of 13 live-probed. Item 7 (restore proven): yes, 2026-12-03. Item 11: Waves 5 to 8 are reinstated; Wave 5 deployed, Waves 6 to 8 in progress. The matrix file is `MATRIX_wave34.md` (older text here says `docs/MATRIX`).


Date written: 2026-12-03. Each item has one yes/no check. The project is done when all eleven are "yes".
"Live" means checked on the deployed build or on the owner's real phone, not only in unit tests.

1. Android v2.1.0 opens the site. Check: the owner installs app-debug.apk (from the A30-debug-apk artifact of the "A30 Android build" workflow — see docs/ANDROID_INSTALL.md), the loading screen shows "v2.1.0 (3)", then the website login appears in Arabic RTL and he signs in. Yes/no, by screenshot.
2. On the phone, three WebView behaviours work: Back button goes back one page, a file upload works (for example into Knowledge), a download or export lands in Downloads. Check: three separate yes/no taps by the owner.
3. Phone control from Settings: pair with a code from the website, run one safe command, see it complete on the website. Check: yes/no on the phone (server side already 15/15 live; device side not yet tested).
4. The capped 100-op list (waves 1 to 4, 51 ops): every op live-counted. Today 40 live, 3 partial, 8 built but not counted. Check: docs/MATRIX shows 51 of 51 PASS on the live build.
5. Arabic placeholder strings added by me are reviewed by the owner. Check: the owner marks each reviewed or changed in one list; zero left unreviewed.
6. Database safety: the weekly encrypted Neon dump to the owner's cloud drive is running. Check: the drive holds at least 2 dumps, 7 days apart, and the newest decrypts and lists with pg_restore.
7. Restore proven once: restore the newest dump into a throwaway Neon branch and count tables and rows against live. Check: counts match, then the branch is deleted.
8. Neon free cap safe: compute use stays under 100 CU-h for December and the endpoint suspends when idle. Check: Neon project compute_time_seconds under 360000 on 2026-12-31, and endpoint state shows idle at least once.
9. One free CI route for tests and APK builds is chosen by the owner and runs green once (GitHub Actions is failing today; Render deploys do not depend on it). Check: one green run of the chosen route on current main.
10. Voice: one single text-to-speech call succeeds live (not a burst) once the Google quota recovers. Check: HTTP 200 with audio on the live API.
11. Waves 5 to 8 (48 ops, reinstated by the owner on 2026-12-03): every op built, gated and live-probed. Check: docs/MATRIX shows 48 of 48 PASS on the live build. Nothing is shown to the owner until tested and ready. Status today (2026-12-04): waves 5 to 8 are built and gated on main; the collective live-probe pass is still pending, so no reinstated op is counted live yet.

## Review notes (2026-12-05)

- Item 1 APK name corrected: FINISH_LINE.md said the owner installs `A30-debug-2.1.0.apk`, but no such file exists. Verified live 2026-12-05 against `.github/workflows/a30-android-apk.yml` (artifact `A30-debug-apk`, path `.../apk/debug/app-debug.apk`) and `docs/ANDROID_INSTALL.md` (artifact `A30-debug-apk`, a zip holding `app-debug.apk`; install `app-debug.apk`). The version string `v2.1.0 (3)` in item 1 is correct — ANDROID_INSTALL.md gives the app as `com.a30.executive`, v2.1.0 (3) — so it is unchanged.
- No Arabic wording changed in this file (item 1 has no Arabic text); `apps/web/src/i18n/arCopy.test.ts` was read first per the task rules (tanwin-then-alef ًا; sfStep2 has no "(manifest)").
- No other item touched: scope is item 1 wording only.
- Task 161 (numbers and dates only, second pass, 2026-12-05): verified — Wave 5 "7 of 13 live-probed" recomputes: MATRIX_wave34.md lines 37-38 list 7 PASS live (S04, S05, S06, S07, P10, P13, P15) and 6 not live-tested, 7+6=13; OPEN_ITEMS.md also states "Wave 5, 7 of 13 live-probed PASS". Item 11 "48 ops" recomputes: Wave 5 is 13 ops and Waves 6-8 are 35 ops (OPEN_ITEMS.md), 13+35=48. Item 8 "100 CU-h" = 360000 seconds (100 x 3600) recomputes. Item 1 "v2.1.0 (3)" re-verified against docs/ANDROID_INSTALL.md ("App: package com.a30.executive, v2.1.0 (3)"). Item 2 lists three behaviours (Back, upload, download) — count matches. The file has 11 numbered items, matching "all eleven".
- Task 161 conflict (not changed — needs the lead's call): the header update tally "41 live / 4 partial / 6-7 owner-only or unit-only / 1 unprovable of 51" does not sum to 51: 41+4+6+1=52, or 41+4+7+1=53. It also disagrees with item 4's own body ("Today 40 live, 3 partial, 8 built but not counted", which does sum to 51). Neither figure was changed; a recount against MATRIX_wave34.md is needed to say which tally is right.
- Task 161 conflict (not changed): item 4 calls the list the "capped 100-op list", but waves 1-4 are 51 ops and waves 5-8 are 48 ops (item 11), and 51+48=99, not 100. Unverified whether a 100th op exists outside waves 1-8 or the cap number is stale.
- Task 161 date note (not changed): the header update is timestamped "2026-12-03 ~23:10" but item 11's status line inside it says "Status today (2026-12-04)" — the 2026-12-04 date is one day after the update timestamp; left as written, unverified.
- Task 161 unverified (not changed): item 3 "15/15 live" (server side) — no source checked; AI_STATE.md could not be fetched live (404 at both docs/AI_STATE.md and AI-Platform/AI_STATE.md on main, 2026-12-05). Items 6 (2 dumps, 7 days apart), 7 (restore, 2026-12-03), 9 (one green run) and 10 (one TTS call) — Neon drive, CI and TTS state are not checkable from here; left as written. Live API checked 2026-12-05: /api/v1/readyz returns status ready, db ok, no degraded components; web root returns HTTP 200 — but neither proves any item-4/11 op count.
- No Arabic wording changed in this file (it has no Arabic text); tanwin rule checked, nothing to fix.

### Task 347 recount (2026-12-05): header tally vs docs/MATRIX_wave34.md

The header tally cannot be made to sum to 51 from dated sources. Recount (op level, one bucket per op) and the exact blockers:

- **Universe: 52 ops, not 51.** `docs/ops_plan.md` wave headers, counted by ID: W1 14 (S01 S02 S03 S09 S10 W01 W02 W05 W08 W09 W31 P12 P31 P33), W2 13 (S11 S19 S20 S22 S23 W03 W04 W06 W07 W10 P04 P20 P22), W3 13 (S12 S13 S21 S28 S29 W11 W12 W13 W14 P01 P08 P18 P25), W4 12 (S14 S15 S16 S17 S18 W15 W16 W19 W20 P05 P09 P26). No doc names the op the "51" cap removed. **Blocker 1.**
- **Built-not-counted (op level): 6** — S21 (not provable live; the banner's "1 unprovable" is S21 double-listed as its own bucket), S14 and S15 (not wired), S16 and S17 (owner-only, unit-only), op-10 retry path (unit-only). Source: `MATRIX_wave34.md` lines 10-14 and 31-33, `AI_STATE.md` "Failing or not verified".
- **Partial: 3 named with evidence** — W13 (label unification shipped, not counted), W14 (code table served, not rendered-verified at tally time), P09 (Live PASS but "PEM fix needs re-probe"). The 4th partial in the banner tally is named in no dated source. **Blocker 2.**
- **Live: 16 waves-3/4 ops named** in the Live PASS list (S12, S13, S18, S28, S29, P01, P05, P09, P18, P26, W11, W12, W15, W19, W20, W16). Waves 1-2 (27 ops) have no per-op live-probe record in the repo, so the claimed 41 live is not re-derivable: 52 - 6 - 4 = 42 and 52 - 6 - 3 = 43, neither is 41. **Blocker 3.**
- **P08 (W3, approvals inbox filters) has no status bucket** in `MATRIX_wave34.md`, `AI_STATE.md` or `OPEN_ITEMS.md` — listed neither live, partial nor not-counted. P25 is named only as owner-only unit-only. **Blocker 4.**

What would make it sum to 51 (the lead's call): name the capped op removed from the 52 (P08 is the only waves-1-4 op with no status record — the candidate) and name the 4th partial (P25 is the remaining candidate). Then 41 + 4 + 6 = 51 with S21 counted once. Until then the honest statement is: 52 ops; 6 built-not-counted; 3 partial named; 16 named live for waves 3-4; 27 wave-1-2 ops and P08 without dated per-op records.

Other count findings: item 4's body tally ("Today 40 live, 3 partial, 8 built but not counted") sums to 51 but is undated and cites no source; the banner tally (41 / 4 / 6-7 / 1) is dated 2026-12-03 ~23:10 but sums to 52-53 with S21 double-listed. Item 4's check references `docs/MATRIX`, which does not exist; the matrix file is `docs/MATRIX_wave34.md`. Later probes (2026-12-04) upgraded W14 to PASS live and gave S21 a live count for the login route only; both postdate the tally and do not fix the sum. No original claims edited; this note adds the recount only.
