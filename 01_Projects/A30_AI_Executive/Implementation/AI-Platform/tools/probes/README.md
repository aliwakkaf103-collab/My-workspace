# Live UI probes (headless browser)

Playwright probes for the web features that unit/render tests cannot prove
against the live app. They run against the QA environment ONLY, perform no
destructive actions (the upload probe cleans up the document it creates; the
draft probe clears the draft it writes), and save screenshots under
`tools/probes/out/` as proof.

## Setup

    cd apps/web && npm install && npx playwright install chromium

Playwright is already a devDependency of apps/web. ESM ignores NODE_PATH, so
link that install into this directory once:

    ln -sfn ../../apps/web/node_modules node_modules

## Run

    export QA_BASE_URL=https://qa.example.com   # QA frontend, never production
    export QA_EMAIL=qa-user@example.test        # QA tenant account
    export QA_PASSWORD='...'

    node tools/probes/w29-language-sync.mjs
    # or all of them:
    for p in tools/probes/*.mjs; do [ "${p##*/}" = lib.mjs ] || node "$p" || exit 1; done

Each probe prints PASS/SKIP/FAIL lines and exits non-zero on FAIL. SKIP means
the feature's controls were not found on the page (selectors may need a tweak
after UI changes) - treat repeated SKIP as a signal, not success.
Screenshots: tools/probes/out/<probe>-<n>.png.

HEADFUL=1 opens a visible browser for debugging.

## Coverage map

| probe | feature |
| --- | --- |
| w29-language-sync.mjs | language pref syncs to server and a fresh session (W29) |
| w28-upload-progress.mjs | upload progress bar + cancel (W28) |
| w30-admin-cards-390px.mjs | admin cards usable at 390px, no horizontal scroll (W30) |
| subscriber-table-sort-pager.mjs | subscriber table sort toggles, pager advances |
| w27-bulk-bar.mjs | memory bulk bar appears on multi-select, cancel restores (W27) |
| quick-capture.mjs | quick capture opens, accepts text, cancels cleanly (P29) |
| command-palette.mjs | Ctrl+K opens palette, query filters, Esc closes (P30) |
| offline-indicator.mjs | offline banner appears when network drops |
| draft-autosave.mjs | composer draft survives reload, then is cleared |
| print.mjs | print button invokes window.print, print stylesheet applies (W33) |
| ar-mobile-390px.mjs | Arabic RTL at 390px: every screen checked for page overflow and clipped elements, screenshots per screen, language restored to en afterward |

Seeded probes (w27, w28) use the QA tenant's own data when present and delete
anything they seed. Probes that need admin access say "NOT testable without
admin" instead of skipping silently.

## Notes (2026-12-04)

- The session is a Bearer token in localStorage, not a cookie, and the API is a different origin. Probes that call the API directly use `apiCall(page, method, path, body)` from `lib.mjs` (runs in the page with the token; override the API origin with `QA_API_URL`).
- `w27-bulk-bar.mjs` seeds two low-confidence memory items (they land in the review queue), proves the bulk bar, and deletes them.
- `memory-crud.mjs`: create, search, delete through the UI. `chat-send.mjs`: sends ONE chat message and expects a reply; do not loop it (it triggers a model call).
- Render's free static site can take 5 to 15 s on a cold request; a first-page timeout is not a failure of the app, retry once.
- `a11y-axe.mjs`: axe-core (MPL-2.0, local only, set AXE_PATH) WCAG 2.0/2.1 A and AA sweep over the logged-in screens. 2026-12-04 on b814d162: login EN and AR 0 violations, 11 logged-in screens 0 violations (English UI). With AXE_LANG=ar the same 11 screens also scan 0 violations in the Arabic RTL UI..
- `spend-outlook.mjs`: M11 outlook table on Budgets & Usage (EN and AR). Skips when the tenant has no actual usage this month.

## Review notes (2026-12-05)

- Existence check (task 102): every probe named in this README exists in
  `tools/probes/` on main (live folder listing via the GitHub contents API,
  2026-12-05): w29-language-sync.mjs, w28-upload-progress.mjs,
  w30-admin-cards-390px.mjs, subscriber-table-sort-pager.mjs, w27-bulk-bar.mjs,
  quick-capture.mjs, command-palette.mjs, offline-indicator.mjs,
  draft-autosave.mjs, print.mjs, ar-mobile-390px.mjs, lib.mjs,
  memory-crud.mjs, chat-send.mjs, a11y-axe.mjs, spend-outlook.mjs.
  Missing: none.
- Not listed in this README but present in the same folder (same live
  listing): b2.mjs, b3.mjs, fab-pos.mjs, fc.mjs, mock-dialogs.mjs,
  mock-render.mjs, mock-shots.mjs, ov.mjs, pg.mjs, rv.mjs. The "Run" loop
  above executes every `tools/probes/*.mjs` except `lib.mjs`, so these
  unlisted files also run; the README does not say what they do. Owner/lead
  to confirm whether they belong in the coverage map or are scratch helpers.
