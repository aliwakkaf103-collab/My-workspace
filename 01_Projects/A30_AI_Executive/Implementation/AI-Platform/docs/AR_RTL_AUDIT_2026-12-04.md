# Arabic / RTL audit, round 1 (branch b7/ar-rtl-audit, base origin/main 3144ee7e)

Method: `scripts/ar_copy_audit.py` (read-only, prints findings) over translations.ts, plus a CSS and built-bundle scan for what Android WebView 83 ignores. Not a visual audit: no screenshots in this round.

## Fixed on this branch
1. Eastern-Arabic digits in `sfStep1`, `sfStep2`, `sfStep3` (skill foundry steps) changed to Western digits (project rule).
2. Android WebView 83 spacing loss: the build lowers `inset` and `inset-inline-*` but leaves `padding-inline`, `margin-inline` and `padding-block` untouched in the output CSS (21 + 7 + 2 uses in the built bundle). Chrome 83 ignores them, so those rules lost their padding/margin. Rewritten in global.css to `-inline-start/-inline-end` and `-block-start/-block-end` longhands (Chrome 69+, still direction-aware). 12 declarations.
3. `100dvh` (Chrome 108) now has a `100vh` line before it.
4. New guard test `src/styles/oldWebView.test.ts` so the shorthands cannot come back.

## Audit results (no change made, the owner's or lead's call)
- Key parity ar/en: 941 / 941, no placeholder mismatches, no empty values.
- Identical in both languages: `ruleMitre` (MITRE), `langEnglish` ("English (LTR)"). Both intentional.
- Latin text inside Arabic that is not a proper noun (candidates for wording, not touched because Arabic copy belongs to the owner's wording pass):
  - Skill foundry validation errors `sfErr*` and `sfStep2`, `sfDroppedTools`, `sfEgressDenied`: raw identifiers like permissions, egress_allowlist, manifest, Docker socket. Developer-facing, acceptable if the foundry stays an advanced screen.
  - `promptPlaceholder` ("Planner"), `workspaceSlug` ("slug"), `lockdownHowDisable` (production, staging), `auditFilterAction` (auth.login example), `memoryExpiresOn` etc. only contain placeholders or code examples: fine.
  - `qaPreviewBanner` contains `?qa={mode}` which can reorder in RTL; dev/QA only. Wrap in an LTR span if it ever shows to the owner.
- `youPrefix` and `draftPrefix` end with a space on purpose.

## Not covered by the Chrome 83 fix (finding)
- Flexbox `gap` is Chrome 84+. There are 118 inline `gap:` uses in tsx and 73 `gap:` in the built CSS (grid gap works on 83; flex gap does not). On the Android 83 emulator, rows laid out with flex gap collapse to no spacing. Not fixed here: a safe fix means per-component work (margins on children). Worth a decision before the Saturday handover: either state the emulator as unsupported for spacing polish, or test on a newer WebView.
- `:has()` in one rule (hides the PWA install banner on the login card) is progressive: on Chrome 83 the banner shows on the login card. Cosmetic.

## Next in this front
Rendered AR pass at 390 and 1280 px (needs the lead's qa session or the QA preview `?qa=` mode, which uses local data), screen by screen.


**Update:** the later finding supersedes the `100vh` fallback above: in the Chrome 83 WebView every `vh`/`dvh` unit measures 0px. The app now uses a `--vh` shim and fixed anchoring and has no vh units. Smoke steps 3b, 5b, 6a guard it.

## Review notes (2026-12-05)

Accuracy re-check of every finding above against live `main` (task base 68c3855; live HEAD at check time 9402a78c, 2026-12-05 10:41 +03 — main has advanced past the task base, so all checks below are against live HEAD, fetched via raw.githubusercontent.com). Method: `scripts/ar_copy_audit.py` run locally against the live `translations.ts`, plus grep over the live CSS, `translations.ts`, `tools/android-smoke/smoke.mjs`, and all 121 tsx files under `apps/web/src/`. No build or test run (the lead verifies). Status per finding:

### Fixed on this branch — verified still fixed
1. **Eastern-Arabic digits in `sfStep1/2/3` — FIXED, still holds.** Live `translations.ts` ar: `sfStep1` "1. صف المهارة", `sfStep2` "2. راجع ملف التعريف", `sfStep3` "3. تشغيل تجريبي واختبار ونشر" — Western digits, no Eastern-Arabic digits. Audit script run live: `eastern_digits: 0`.
2. **Inline logical shorthands rewritten to longhands — FIXED, still holds.** No `padding-inline:` / `margin-inline:` / `padding-block:` / `margin-block:` shorthand in any of the four shipped CSS files (`global.css`, `tokens.css`, `wave8.css`, `wave-ar-mobile.css`); longhands (`padding-inline-start/end`, `margin-inline-start/end`, `padding-block-start/end`) used throughout. Note: the "12 declarations" count from the audit no longer matches — `global.css` alone now carries 30+ such longhands, so later edits added more; the fix itself (no shorthands) is what was re-verified, not the count. `inset-inline: 0` (`global.css:842`) and `inset-block: 0` (`global.css:786`) remain, but esbuild lowers those (per the guard test's own comment); no one-sided `inset-inline-start/end` declarations exist in any of the four files (only a comment at `global.css:1704`).
3. **`100dvh` fallback — SUPERSEDED, as the Update says, and the superseding fix is in place.** No `dvh` in any of the four CSS files. Heights use `calc(var(--vh, 1vh) * N)` and `var(--app-h, ...)`; `apps/web/src/viewportHeight.ts` (live) sets `--vh` and `--app-h` in px from `window.innerHeight` and documents that `100vh` computes to 0 in the Android WebView shell. Precision note: the Update's "has no vh units" is slightly overstated — literal `1vh` still appears as the fallback inside `calc(var(--vh, 1vh) * ...)` (15 `vh` matches in `global.css`, all inside those fallbacks or the `vh-short` class name). Harmless only while the JS shim runs; if `viewportHeight.ts` fails to run, the fallback is 0 on Chrome 83. The lead's call whether that fallback should be a px value instead.
4. **Guard test `src/styles/oldWebView.test.ts` — FIXED, still present.** File exists live; its three checks (no logical shorthands, `dvh` paired with a `vh` fallback, no one-sided `inset-inline-start/end`) would pass against the current CSS — verified by grep over all four imported files, not by running the test suite.

### Audit results — re-checked
- **Key parity: was 941 / 941, now 968 / 968.** The count grew by 27 keys since the audit; parity still holds. Audit script run live against current `translations.ts`: `missing_in_ar: 0`, `missing_in_en: 0`, `placeholder_mismatch: 0`, `empty: 0`, `keys ar=968 en=968`. (Original 941 figure left as written; the new count is the checked source, `translations.ts` at live HEAD.)
- **Identical in both languages — unchanged, still intentional:** `ruleMitre` ("MITRE") and `langEnglish` ("English (LTR)") are the only two `same_as_en` hits in the live script run.
- **Latin text inside Arabic:**
  - `sfStep2` — FIXED since the audit: ar is now "2. راجع ملف التعريف", no Latin at all; guarded by `apps/web/src/i18n/arCopy.test.ts` ("sfStep2 drops the English word manifest"). The audit's candidate entry for `sfStep2` is closed.
  - `promptPlaceholder` — FIXED since the audit: ar now names "المخطّط", no "Planner"; guarded by `arCopy.test.ts`.
  - `workspaceSlug` — FIXED since the audit: ar is now "معرّف مساحة العمل", no Latin; guarded by `arCopy.test.ts`.
  - `sfErr*` validation errors — STILL OPEN as worded: raw identifiers remain in live ar strings (`egress_allowlist` in `sfErrBAD_EGRESS`, `allowed_tools` in `sfErrTOOLS_TYPE`, `permissions` in `sfErrPERMISSIONS_TYPE`, `max_cost_usd` in `sfErrBAD_COST`, `budget_limits` in `sfErrBUDGET_TYPE`, `execution_policy` in `sfErrEXEC_POLICY_TYPE`, `steps` in `sfErrBAD_STEPS`). The audit's own judgement stands — acceptable if the foundry stays an advanced screen; owner's/lead's call, unchanged.
  - `sfDroppedTools`, `sfEgressDenied` — UNCHANGED as described: the only Latin is the `{tools}` / `{host}` placeholder tokens, not prose.
  - `lockdownHowDisable` (production, staging), `auditFilterAction` (`auth.login` example), `memoryExpiresOn` (`{date}` placeholder) — UNCHANGED, still as the audit describes them; fine per the audit.
  - `qaPreviewBanner` — STILL OPEN: still contains `?qa={mode}` in both languages; the LTR-span wrap was not done. Dev/QA only, as the audit says. (The audit script flags it under `latin`: `QA`, `qa`, `mode`.)
  - Note on the script's live `latin: 41` total: most hits are placeholder tokens (`{tools}`, `{host}`, `{items}`, `{date}`, `{field}`) or allow-listed brands (MITRE, Docker, IP, CIDR, CSRF) — not prose leftovers. The named candidates above are the ones that matter.
- **`youPrefix` / `draftPrefix` trailing space — unchanged, still intentional.** Live script run: `spacing` flags exactly those two keys; both ar values still end with a space ("أنت: ", "مسودة: ").

### Not covered by the Chrome 83 fix — re-checked
- **Flexbox `gap` — STILL OPEN, essentially unchanged.** Live count over all 121 tsx files under `apps/web/src/`: 119 inline `gap:` uses in 37 files (audit said 118 — one more, within noise of later edits). Spot-checked: these are real flex rows, e.g. `components/ui.tsx` (`display: "flex"` + `gap: 8`), and `wave8.css` has 7 `gap:` uses including flex contexts (`.w8-fullpage-actions`, `.w8-status`, `.w8-onb-step`, `.w8-row` are `display: flex`/`inline-flex` with `gap`). The built-bundle count (73) could not be re-verified — no build is run for this task. The audit's decision point stands: per-component margin work, or state the emulator as unsupported for spacing polish, or test on a newer WebView.
- **`:has()` — CLOSED, fixed a different way.** No `:has(` in any of the four shipped CSS files (it is gone entirely). The PWA install banner no longer relies on a `:has()` rule to stay off the login card: `apps/web/src/pwa/InstallPrompt.tsx:22` (live) gates it in JS — "Only offer install once signed in: on the login/register screen the fixed banner covers the form buttons." So on Chrome 83 the banner does not show on the login card at all; the cosmetic caveat no longer applies.

### Next in this front — still open
- **Rendered AR pass at 390 and 1280 px — STILL OPEN.** No evidence in the repo of screenshots or a completed rendered pass. Partial support exists: `tools/android-smoke/smoke.mjs` (live) has step `6c Arabic pass of the 5 screens` (line 443), and the `vh` guards the Update names — steps 3b (line 167, "login card vertically centered (vh-independent layout)"), 5b (line 213, "drawer fills the viewport height"), 6a (line 253, "conversation layout") — all exist live, with 6a also probing `100vh`/`100dvh` units directly (line 279). The rendered pass itself still needs the lead's QA session or the `?qa=` preview mode.

### Numbers-and-dates second pass (2026-12-05 11:23 +03, task 184)

Scope: every count, date and percentage in this file, re-checked against live `main`
fetched 2026-12-05 11:23 +03 (latest known commit `3211453d`, "MUSE_TASKS: batch 7
(179-228)", per the lead's 11:16 MUSE_CHAT.md review; the fetched tree has no embedded
hash, so the commit is recorded as latest-known, not re-derived). Method:
`scripts/ar_copy_audit.py` run locally against the live `translations.ts`, plus grep over
the live CSS, `translations.ts`, `tools/android-smoke/smoke.mjs` and all tsx files under
`apps/web/src/`; the audit-base figure was recomputed from `translations.ts` at commit
`3144ee7e` and the 10:41 figure from `translations.ts` at `9402a78c`, both fetched by SHA
via raw.githubusercontent.com. No build or test run. No percentages appear anywhere in
this file. No UI string was removed or altered.

#### Recomputed counts (live now)
- **Key parity: 969 / 969** (was 968 / 968 at the 10:41 check, HEAD `9402a78c`).
  Audit script run live: `missing_in_ar: 0`, `missing_in_en: 0`,
  `placeholder_mismatch: 0`, `empty: 0`, `keys ar=969 en=969`, `same_as_en: 2`
  (`ruleMitre`, `langEnglish`), `latin: 41`, `eastern_digits: 0`, `spacing: 2`
  (`youPrefix`, `draftPrefix`). Net change since the 10:41 check: +1 key, added
  `copyFailedMsg`, 0 removed. Net change since the audit base `3144ee7e`: +28
  (28 added, 0 removed) — the audit's original **941 / 941 was recomputed from the
  audit-base commit and is correct**; the first-pass note "grew by 27" (941 → 968)
  is arithmetically correct, and the growth is now 28 (941 → 969).
- **tsx files: 124** under `apps/web/src/` (was 121 at the 10:41 check — 3 files
  added since). Inline `gap:` uses in tsx: **119 in 37 files — unchanged** since the
  10:41 check. Audit-time figure was 118; the drift (+1) is from later edits.
- **Logical longhands: 33**, all in `global.css` (first pass said "30+"). Logical
  shorthands (`padding-inline:` / `margin-inline:` / `padding-block:` /
  `margin-block:`): **0** in all four shipped CSS files — the fix still holds.
- **`vh` matches in `global.css`: 15 — unchanged.** All 15 verified line by line:
  7 are `calc(var(--vh, 1vh) * …)` fallbacks (lines 41, 279, 370, 1099, 1395, 1428,
  1890), 1 is the comment at 1427, 7 are the `vh-short` class name (lines 2650–2656).
- **`dvh`: 0 in the four CSS files — unchanged.** The only 2 `dvh` matches under
  `src/styles/` are inside `oldWebView.test.ts` itself (test-code strings, lines 40
  and 45), not shipped CSS.
- **`:has(`: 0 in the four CSS files — unchanged.**
- **`latin: 41` — unchanged** since the 10:41 check (same 41 hits, same keys).
- **`sfStep1/2/3` ar values unchanged**: "1. صف المهارة", "2. راجع ملف التعريف",
  "3. تشغيل تجريبي واختبار ونشر" (Western digits, `translations.ts` lines 819–821).

#### Corrections to the first-pass review notes above
- **Guard test has FOUR checks, not three.** `oldWebView.test.ts` contains four
  `it(` blocks: (1) reads non-empty CSS, (2) no logical shorthands, (3) `dvh`
  paired with a `vh` fallback, (4) no one-sided `inset-inline-start/end`. The first
  pass counted only the three CSS-rule checks and missed the non-empty-read check.
- **Line numbers shifted since 10:41:** `inset-block: 0` is now `global.css:823`
  (was 786); `inset-inline: 0` is now `global.css:879` (was 842). Both still exist
  and are still lowered by esbuild per the test's comment.
- **`global.css:1704` is no longer "only a comment".** Line 1704 is now a real
  declaration, `inset-block-start: 8px` (the `.skip-link` rule, added since the
  10:41 check); the comment mentioning `inset-inline-start` moved to line 1742.
  This is a block-axis one-sided inset, not the inline-axis form the guard test
  bans, so the test still passes — but the first-pass claim about line 1704 is stale.
  No `inset-inline-start/end` declaration exists in any of the four CSS files
  (only that comment at 1742).

#### Unchanged since the 10:41 check (re-verified, same values)
- Smoke steps: 3b line 167, 5b line 213, 6a line 253, unit probe line 279,
  6c line 443 in `tools/android-smoke/smoke.mjs` (560 lines). Step 6c's "5 screens"
  is exact: the `screens` array lists 5 entries (dashboard, conversations, tasks,
  memory, documents).
- `wave8.css` `gap:` uses: **7 — unchanged.**
- `viewportHeight.ts` exists live; `sfStep` values, `latin: 41`, `same_as_en: 2`,
  `eastern_digits: 0`, `spacing: 2` all as above.

#### Audit-time figures (2026-12-04, branch b7/ar-rtl-audit, base 3144ee7e) — no live source, kept as-of
- **Built-bundle counts cannot be re-verified without a build (none run for this
  task):** "21 + 7 + 2 uses" of the logical shorthands in the built bundle
  (arithmetic: 21 + 7 + 2 = **30**, correct) and "73 `gap:` in the built CSS".
  Both stand only as audit-time figures from the 2026-12-04 audit; do not quote
  them as current.
- **"12 declarations" rewritten** is audit-time; the live count is 33 longhands
  (see above) because later edits added more. The fix (no shorthands) is what was
  re-verified, not the count.

#### Dates and version numbers
- Audit date **2026-12-04 was a Friday**; "the Saturday handover" in the audit is
  therefore **Saturday 2026-12-05** (verified with `date`).
- **390 and 1280 px** are the planned widths for the rendered AR pass, not measured
  claims — no source needed, still open (no rendered pass found in the repo).
- Chrome version numbers, sources: flex `gap` is Chrome **84+** (July 2020,
  caniuse); `dvh` is Chrome **108+** (caniuse/MDN baseline); CSS logical-property
  longhands are Chrome **69+** and the shorthands Chrome **87+** (MDN baseline
  data) — consistent with the audit's "Chrome 69+" for the longhands and with the
  guard test's own "(Chrome 87+)" label for the shorthands. "Chrome 83 ignores
  them" (the shorthands) follows from 87 > 83. No conflict.

#### Conflicts with other docs (live count is now 969, these still say 968)
- `docs/AR_REVIEW.md:622` — "live `ar` holds 968 keys".
- `docs/AR_ERROR_COPY.md:4` and `:150` — "968 مفتاحًا" / "كل مفتاح عربي (968)".
- `docs/AR_EN_PARITY.md:16` and `:18` — "968 ar keys / 968 en keys" and "zero
  `اً` violations in all 968 ar values" (dated 2026-12-05).
  All three were correct at the 10:41 check (968) and are now one key behind live
  (`copyFailedMsg` added since). They need a refresh to 969, or an as-of date;
  not changed here — this task touches this file only.
- No other doc states a conflicting gap count, Chrome version, or date for the
  claims in this file. Other docs agree on Chrome 83 as the emulator WebView
  (e.g. `docs/release/V0_1_KNOWN_LIMITS.md:34`, `docs/POST_V1_PLAN.md:129`).

#### Open
- Refresh the three 968-key docs above to 969 (owner/lead's call; out of scope here).
- The built-bundle figures (30 shorthand uses, 73 `gap:`) stay unverified until a
  build is run; the lead verifies.
- The new `inset-block-start: 8px` (skip-link, `global.css:1704`) is outside the
  guard test's inline-axis ban — lead's call whether the test should also cover
  one-sided block-axis insets.
