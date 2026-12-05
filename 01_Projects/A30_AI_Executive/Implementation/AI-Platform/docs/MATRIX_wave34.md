# Wave 3/4 + main-track status (2026-12-03, as of b6017329 + nits)

Two numbers, never merged: built+gated vs live-probed on the deployed build.

## Live PASS (probed on deployed build)
S12, S13 (non-owner), S18, S28, S29, P01, P05, P09 (PEM fix needs re-probe), P18, P26 (non-owner revoke 403),
W11, W12, W15, W19, W20, W16 (Tasks, Memory, Documents), tail paging API, P01/P05/P09/P18 web EN.

## Built + gated, NOT live-counted
- S21: unit-only (cheap low-limit route probe not designed; no TTS bursts in prod).
- W13, W14 (EN): partly by design, label unification shipped (USD); not counted.
- S14, S15 not wired; S16, S17, P25 retry, P26 owner paths, S13 owner paths, owner POST /admin/invites: owner-only, unit-only.
- Op 10 retry path unit-only. Op 15 Android local-only (30 JVM tests).
- 404 stale-conversation: unit-covered; live repro not achieved.

## Fixes shipped since the last probe
readyz async on own executor; voice cap 4 (503 + Retry-After info); PEM private-key refusal; DB close rollback (INTRANS);
approvals filter 44px; install banner hidden on login card; day pill non-interactive on phones.

## Findings (no action without plan, rollback, the owner's OK)
7 tables without tenant RLS: contacts, users, tenants, email_login_codes, invite_codes, mail_deliveries, password_reset_tokens.
P25 retry covers welcome mails only. ADR-0002 backfill decision pending.

## Questions for the owner
"$" vs "دولار" in AR; AR chart bar direction; Levantine wording for AR placeholders; ADR-0002.

## Item 4 live probes (2026-12-03 22:02 +03, deployed build, disposable account qa27, no model tasks, about 40 small requests total)
- 404 stale/unknown conversation: LIVE PASS. GET /conversations/<unknown uuid>/messages returns 404 NOT_FOUND; a malformed id returns 400 VALIDATION_ERROR; unknown task id returns 404. No 500s.
- W14 (API error code to localized text): LIVE PARTIAL. The served bundle (assets/index-ofk74TCB.js) contains the code table. Live API codes NOT_FOUND, VALIDATION_ERROR, RATE_LIMITED each have AR+EN copy; METHOD_NOT_ALLOWED has no entry (generic fallback by design). Not checked in a rendered browser UI.
- S21 route limit table: NOT PROVABLE LIVE. Auth login hits older, stricter limiters first (429 RATE_LIMITED "Too many login attempts for this email" after 10 tries; "Too many authentication attempts" after 7 tries with distinct emails), so the S21 20/min rule is never reached. Finding: those 429 responses carry no Retry-After header. The other S21 routes (chat send, voice) need model or TTS calls: not probed (standing rule).
- S14, S15: not wired to routes, nothing to probe; not counted.
- S16, S17, P25 retry, P26 owner paths, S13 owner paths, owner POST /admin/invites, op 10 retry: owner-only or email-sending; probing needs owner login or elevation (not allowed). Stay "built, unit-only".
- W13: unit scan test only. Op 15 Android: local-only.

## Update 2026-12-03 ~23:10 (deployed 4cc4b379; header above is older)
Wave 5 (13 ops), live probes on prod with disposable qa accounts, one at a time:
- PASS live: S04 (password change: wrong current 403, change 200, other sessions revoked, old password 401, new 200, reverted), S05 (list sessions, current flag), S06 (revoke one session 200, unknown id 404), S07 (logout-all, all sessions 401), P10 pin and P13 expiry (API only: past expiry 422, future saved, unpin and clear OK), P15 (clone to draft, disable to deprecated, repeat disable changed false, enable 200, second enable 409, unknown id 404).
- NOT live-tested: P27 (health fields; owner UI probe pending), W17 (offline indicator), W18 (service-worker update; needs two deploys), W22 (draft autosave), S08 (no route; owner-only role-change route queued), expired memory kept out of a chat prompt (needs a model task, off in prod), W21 (existed before).
Android WebView: root cause was logical-assignment syntax (Chrome 85+) in the web bundle on a WebView 83 device; fixed by build target chrome80 (live). Robo run 4 (Pixel 5 API 30) shows the site rendering. Not a scripted login test.
Owner probes through the owner's session in the site UI (2026-12-03 ~22:32): login, health card, invites list, create and revoke one marked test invite: PASS. Email delivery log retry: not testable (no failed deliveries). Invite tier on registration, S16, P25: not live-tested.

## Update 2026-12-04 (prod 3150ecc8, qa28, disposable test data deleted)
- PASS live: S08 owner-only role route (non-owner 403 "Owner account only", logged-out 401); command palette (19 options, Ctrl+K); upload progress and cancel (W28); print; session hint cookie set and cleared; logged-out first visit makes one session-state call with 0 console errors; memory import skips key-shaped text (skipped_secrets 1); AR 390 px probe 16 of 16 screens, 34 PASS; validation messages localized AR and EN; login with 0 CSP violations; 11 bad logins on a fake address give 429 with Retry-After, spoofed X-Forwarded-For does not change the result (S21 now has a live count for the login route only); B1 chat create, send, reply, delete via API.
- Built, gated and deployed, NOT live-tested: chat reply fallback, worker task failure path, error-reporting events, invite uses race, documents project tenant check, session-expired notice, boot retry and timeout, per-user limits on chat send and uploads, CF-Connecting-IP bucket (two-network case cannot be proven from one machine), Google button hidden in the app.
- Not live: security response headers (render.yaml ignored by the unmanaged static site; dashboard step in `RENDER_HEADERS_STEP.md`), lang-split (reverted, branch kept), OAuth state cookie (parked), weekly digest and digest i18n, owner paths, on-device login, chat, offline banner and session after app kill.
- Not testable or not countable: cookie-only auto-login (web and API are different sites on onrender.com, so the Bearer tokens in localStorage are the real session); W27 bulk bar, subscriber table and W30 admin cards (qa28 is not admin).

## Update 2026-12-04 13:32 (prod b814d162: surveys off + lang-split re-merged, qa28)
- Lighthouse mobile (1 run each): 06605dfa perf 0.77-0.81 LCP 4.9 s 500 KiB; after surveys-off perf 0.80 LCP 4.9 s 447 KiB; after lang-split perf 0.82 LCP 4.6 s FCP 0.9 s 435 KiB.
- Lang-split revert conflicted with the CSP and error-reporting work (main.tsx, ErrorScreens.tsx, vite.config.ts); re-applied keeping both sides. The original revert reason is not recorded.
- PASS live: EN and AR cold login load only their own dictionary chunk, 0 console errors; W29 language switch in a logged-in session and fresh-session sync; command palette (19 options); offline indicator; draft autosave; quick capture; print; upload progress and cancel; AR 390 px probe; W26 chip URL; P31 shortcuts; W14 login error rendered in AR and EN.
- NOT tested: subscriber table and W30 admin cards (qa28 not admin); W27 bulk bar (probe cannot seed memory items, GET /memory/items is 405 and the seed response gave no ids; probe or UI selector needs a fix); Android WebView with lang-split.

## Update 2026-12-04 13:52 (prod 4b6bbc70, M11 slice 2: spend outlook)
- New read-only `GET /api/v1/usage/outlook`: per provider/model month-to-date, 7-day moving-average projection to month end, share of projected total, top 6 plus "other". Same basis as the forecast (advisory, actual rows only, tenant-scoped). No new flags, secrets or tables.
- PASS live (qa28): API 200 with 2 groups, projected total 0.020439 equals the forecast's projected month end; logged-out 401; table renders on Budgets & Usage in EN and AR (screenshot checked, Western digits, model keys kept LTR); 0 page errors.
- Gate: web 466, API 885 + 845. Tests: outlook math (3), route tenant scoping and estimate-row exclusion, auth, web render (2).
- Caveat: amounts at this tenant's usage level round to $0.00 or $0.01 in the table (2 decimals); the forecast card has the same format.

## Update 2026-12-04 13:58 (v0.1-rc1 smoke, prod code 4b6bbc70, qa28)
- Full probe pack: 75 PASS, 0 FAIL after one re-run. First pack run had one FAIL in w27-bulk-bar ("login form did not close", transient, a re-run alone passed 3 of 3 checks). SKIP: subscriber table and W30 admin cards (qa28 not admin), W27 cancel step (bar has no cancel control).
- Pack: language sync, command palette, offline indicator, draft autosave, quick capture, print, upload progress, AR 390 px, bulk bar, B3 chip and shortcuts, memory CRUD, chat send (one message), spend outlook, axe-core (11 screens).
- Tag `v0.1-rc1` on 6f8f3c8f (a candidate tag only; no GitHub Release published). APK: run 47319994660, artifact A30-debug-apk, expires 2026-12-18 10:53 UTC.

## Review notes (2026-12-05)

Task 69 (matrix-wave34-review): status-label vocabulary check against
built / gated / live-tested. No content rewritten; facts, numbers and dates
unchanged. Source checked: this file live at base 68c3855 (identical to main);
`apps/web/src/i18n/arCopy.test.ts` read first — no Arabic wording was added,
so the tanwin-then-alef (ًا) and sfStep2 "(manifest)" rules do not arise here.

Labels that fit the vocabulary (with variant spellings):
- live-tested: "Live PASS", "LIVE PASS", "PASS live", bare "PASS"
  (lines 5, 28, 37, 40, 43, 51, 56, 61).
- built + gated, not live-tested: "Built + gated, NOT live-counted" (line 9),
  "Built, gated and deployed, NOT live-tested" (line 44),
  "built, unit-only" (line 32).
- not live-tested: "NOT live-tested" (line 38), "NOT tested" (line 52),
  "Not live" (line 45).

Odd labels — outside the three-term vocabulary, or variant spellings of one state:
1. "LIVE PARTIAL" — W14 (line 29): partial live coverage; a fourth state
   with no agreed name.
2. "NOT PROVABLE LIVE" — S21 route limit table (line 30): cannot be probed
   live; distinct from "not live-tested".
3. "unit-only" / "unit-covered" — S21, S16/S17/P25/P26/S13 owner paths,
   op 10 retry (lines 10, 12, 13, 32); "unit-covered" for the 404
   stale-conversation row (line 14). A test-scope label, not a build/gate
   state; two spellings.
4. "not counted" / "NOT live-counted" — W13/W14 (line 11), S14/S15 (line 31):
   a counting decision, not a status.
5. "not wired" — S14, S15 (lines 12, 31): a build state distinct from "built".
6. "local-only" — Op 15 Android (line 13): 30 JVM tests, local only.
7. "partly by design" — W13, W14 (EN) (line 11).
8. "Not live" row (line 45) mixes a status with lifecycle states:
   "reverted, branch kept" (lang-split) and "parked" (OAuth state cookie).
9. "Not testable or not countable" — cookie-only auto-login, W27 bulk bar,
   subscriber table, W30 admin cards (line 46); "not testable" also for the
   email delivery log retry (line 40).
10. "SKIP" — subscriber table, W30 admin cards, W27 cancel step (line 61).
11. "Gate:" counts (line 58) — a gate tally, not a per-row status label.
12. "(live)" parenthetical — Android WebView chrome80 fix (line 39):
    an informal live marker.
13. "existed before" — W21 (line 38): not a status label.
14. Spelling/casing variants of the same state: "Live PASS" vs "LIVE PASS" vs
    "PASS live" vs bare "PASS" ("75 PASS", line 61; "34 PASS" in the AR 390 px
    probe, line 43); "NOT live-tested" vs "NOT tested"; lowercase "s08"
    (line 43) vs "S08" elsewhere.

Suggestion for the lead (not applied): one spelling per state —
live-tested / live-partial / not-live-tested / not-provable-live /
built-gated / unit-only / not-wired / local-only / not-counted /
parked / reverted.

### Task 196 (p3-matrix-wave34): numbers-and-dates second pass

Base main 3211453d. No numbers, facts or dates in the body were changed.
`apps/web/src/i18n/arCopy.test.ts` was read first — no Arabic wording was
added, so the tanwin-then-alef (ًا) and sfStep2 "(manifest)" rules do not
arise here.

#### Sums recomputed — check out
- Line 21: "7 tables" — 7 names listed (contacts, users, tenants,
  email_login_codes, invite_codes, mail_deliveries,
  password_reset_tokens). 7 = 7.
- Line 36: "Wave 5 (13 ops)" — 13 recomputed from
  `docs/PROBE_wave5_8_2026-12-04.md`: S04, S05, S06, S07, S08, P10, P13,
  P15, P27, W17, W18, W22, W21. Also matches
  `docs/counts-reconciliation.md` ("Waves 5-8: 13+13+12+10 = 48";
  52 + 48 = 100).
- Lines 43, 51: "command palette (19 options)" — confirmed by
  `docs/PROBE_wave5_8_2026-12-04.md` line 166 ("palette lists
  19 commands").
- Lines 5-6 Live PASS list: 18 entries, no total claimed — nothing to
  recompute.
- Line 57: "API 885 + 845" — no total stated in the file; 885 + 845 =
  1730 if summed, but the "+" reads as two separate suites, so no sum
  is asserted and none was added.

#### Numbers verified against code (live, main 3211453d)
- Line 17 "voice cap 4": `apps/api/app/main.py:3558` —
  VOICE_MAX_CONCURRENT default "4". Confirmed.
- Line 30 "S21 20/min rule": `apps/api/app/route_limits.py:31` —
  auth_login POST /api/v1/auth/session, 20 per 60 s sliding window.
  Confirmed.
- Line 30 "after 10 tries" (per-email login limiter):
  `apps/api/app/rate_limit.py:57-59` — login_email_limiter default
  10/min. Confirmed.
- Line 1 "as of b6017329", lines 40/43/49/60 prod codes 4cc4b379,
  3150ecc8, b814d162, 4b6bbc70, tag commit 6f8f3c8f: all six commits exist
  on the repo (HTTP 200 on their commit pages). The tag `v0.1-rc1`
  itself was not verified (no tag listing checked).

#### Conflicts and open items (not changed — lead to confirm)
1. Line 13 "Op 15 Android local-only (30 JVM tests)": does not
   reconcile. At the file's own as-of commit b6017329 only one JVM test
   file existed (AuthAndShizukuUnitTest.kt, 1 @Test); the other three
   test files 404 there. At current main the suite is 15 @Test in 4
   files (AuthAndShizukuUnitTest 1, ManifestTest 2, NetworkErrorsTest 5,
   WebPolicyTest 7; no parameterized tests). "30" matches neither.
   Source of "30" unknown — possibly a local run or a different suite.
2. Line 21 "7 tables without tenant RLS" (dated 2026-12-03): now stale.
   `docs/rls-audit-7-tables.md` records contacts as LIVE via migration
   0036 (merged, main bc179dd7); the other six remain without RLS
   (four by design, users/tenants deferred). Current count is 6, not 7.
   Historical 2026-12-03 claim left as written; needs a dated update,
   not an edit of the old line.
3. Line 30 "after 7 tries with distinct emails": code default is
   20/min (auth_rate_limiter, `rate_limit.py:48-50`), not 7. The "7" is
   a dated probe observation (2026-12-03 22:02) — possibly a prod env
   var (AUTH_RATE_LIMIT_PER_MINUTE) differs from the default. Needs the
   lead to confirm which value prod runs.
4. Line 30 "those 429 responses carry no Retry-After header": current
   code sets Retry-After on both limiters (`main.py:395-402`, ~750) and
   a handler backfills it for 429s (`main.py:305`). The 2026-12-03
   finding may predate that fix; needs a live re-probe to confirm
   Retry-After is now present. Note line 43's 2026-12-04 probe already
   reports "429 with Retry-After" — the two findings contradict each
   other across the two dates.
5. Line 18 "approvals filter 44px": a CSS value with no source named in
   the file; not verified against web code (file path not located in
   this pass). Unsourced, not changed.
6. Line 56 "projected total 0.020439 equals the forecast's projected
   month end": equality claim with no source named (no forecast value
   quoted). Not verifiable from docs; needs the forecast card as the
   source.
7. Line 57 "Gate: web 466, API 885 + 845": gate-run counts with no run
   id or date named; "885 + 845" is ambiguous (two API suites, or one
   total?). Not verifiable from docs.
8. Line 61 "75 PASS, 0 FAIL" and line 43 "16 of 16 screens, 34 PASS":
   probe-run counts; no independent recompute possible from docs (the
   pack list on line 62 names 14 areas, not 75 checks — checks are not
   areas, so no contradiction, just no second source).
9. Line 63 "APK: run 47319994660 ... expires 2026-12-18 10:53 UTC":
   run id not verifiable from docs (needs the Actions run page);
   expiry date is stated.
10. Line 1 title date "(2026-12-03, as of b6017329 + nits)": the file's
    updates run to 2026-12-04 13:58, so the title as-of date no longer
    covers the content. Dated per-section headers carry the real dates;
    title refresh is the lead's call.

### Task 246 (p4-matrix-wave34): structure-and-terms fourth pass

Base HEAD 51f45025. No facts, numbers or dates changed.
`apps/web/src/i18n/arCopy.test.ts` was read first — no Arabic wording was
added, so the tanwin-then-alef (ًا) and sfStep2 "(manifest)" rules do not
arise here (no اً anywhere in the file; "manifest" occurs only inside the
quoted rule in the task 69 / task 196 notes above).

#### Structure checked
- Headings: 13 top-level headings (plus the Review-notes subheadings), no exact duplicates. The "Update 2026-12-04"
  headings differ by time/subject (bare, 13:32, 13:52, 13:58) and are dated
  sections, not duplicates. No contradictory headings.
- Tables: the file contains no Markdown tables (no `|` rows), so there are
  no broken cell counts to fix.
- Title date "(2026-12-03, as of b6017329 + nits)" vs updates running to
  2026-12-04 13:58 — already flagged by task 196 item 10 as the lead's
  call; left unchanged.

#### Terms checked against GLOSSARY_AR_EN.md
- "command palette" (lines 43, 51, 62), "Gate:" (line 57), "APK"
  (line 63), "memory items" (line 52), "tenant", "Documents" (line 7) —
  all match the glossary.
- "Budgets & Usage" (line 56): the EN label matches live
  `apps/web/src/i18n/translations.ts:1390`
  (`navBudgets: "Budgets & Usage"`) exactly. No Arabic UI label is quoted
  anywhere in this file, so no Arabic term needed fixing.
- Line 25 "$ vs دولار in AR": "دولار" is an open question for the owner;
  the glossary has no Dollar entry, so it is not a deviation. Left as
  written.
- Observation, not this file's fix: glossary "Budget = ميزانية" vs live AR
  `navBudgets: "الميزانيات والاستخدام"`
  (`apps/web/src/i18n/translations.ts:402`) — plural, plus cost. If the
  glossary is meant to track live labels it needs its own update; out of
  scope here (this task touches only MATRIX_wave34.md).

#### Mechanical fixes applied
- Line 43: "s08" → "S08" (canonical uppercase;
  `docs/PROBE_wave5_8_2026-12-04.md` uses S08 throughout).
- Line 51: "w29" → "W29" (canonical uppercase;
  `apps/web/src/i18n/I18nContext.tsx:6`,
  `docs/PROBE_wave5_8_2026-12-04.md`, `docs/ops_plan.md` all use W29).

#### Judgement calls (not changed)
1. "op 10" (line 32) vs "Op 10" (line 13): within this file the
   capitalised form appears on line 13 (and "Op 15", lines 13, 33), but
   repo-wide the lowercase form dominates (`docs/OPEN_ITEMS.md:15`,
   `docs/counts-reconciliation.md:17`). Which house style wins is the
   lead's call; left as written.
2. "w27-bulk-bar" (line 61) left lowercase: it is the literal probe
   script filename `tools/probes/w27-bulk-bar.mjs`
   (`tools/probes/README.md:43`).
3. Status-label spelling variants ("Live PASS" vs "LIVE PASS" vs
   "PASS live" vs bare "PASS"; "NOT live-tested" vs "NOT tested") —
   catalogued by task 69 item 14; unifying them is a lead wording
   decision, not a mechanical fix. Left as written.
4. None of the do-not-fix items (P9 vs P9.1 verdict, ten vs 50-domain
   matrix, traceability path prefix, root README items 1-7,
   endpoint-count drift) appear in this file.

### Task 348 (2026-12-05): PASS rows without a dated live-probe source

Every PASS claim in this file was checked for a dated live-probe source (a probe date, deployed commit, or probe account named in this file or another doc).

**Dated — PASS with a source:** every PASS row in the dated update sections: 2026-12-03 22:02 (404 probes, W14 partial, S21); 2026-12-03 ~23:10 (S04, S05, S06, S07, P10, P13, P15, and the owner-session probes); 2026-12-04 (S08, command palette, W28 upload, print, session-hint cookie, memory import, AR 390 px, 429 Retry-After giving S21 a login-route count, B1 chat); 2026-12-04 13:32 (W29, offline indicator, draft autosave, quick capture, W26, P31, W14 rendered AR/EN); 2026-12-04 13:52 (usage outlook); 2026-12-04 13:58 (v0.1-rc1 pack, 75 PASS on prod 4b6bbc70, qa28).

**Marked [no dated live-probe source]:** all 18 rows of the header "Live PASS (probed on deployed build)" list at the top of this file: S12, S13 (non-owner), S18, S28, S29, P01, P05, P09, P18, P26 (non-owner revoke 403), W11, W12, W15, W19, W20, W16 (Tasks, Memory, Documents), "tail paging API", "P01/P05/P09/P18 web EN". Their only date is the file header "(2026-12-03, as of b6017329 + nits)" — a file-level date, not a per-row probe source: no probe date, request log, deployed-commit-plus-account citation, or probe doc names any of these rows. Searched `docs/` for wave-3/4 probe records by op ID; the only probe doc is `PROBE_wave5_8_2026-12-04.md` (waves 5-8). P09's row already carries its own caveat ("PEM fix needs re-probe"). Rows are marked here rather than edited in place to keep the original list verbatim.
