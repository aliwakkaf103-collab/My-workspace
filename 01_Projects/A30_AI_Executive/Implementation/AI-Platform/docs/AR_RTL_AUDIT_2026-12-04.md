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
