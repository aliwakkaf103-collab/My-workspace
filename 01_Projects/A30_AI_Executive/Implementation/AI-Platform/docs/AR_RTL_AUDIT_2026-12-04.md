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
