# Probe Scripts Guide

Playwright probes in `tools/probes/` for the web features that unit and render tests cannot prove against the live app. There are 26 files: the shared helper `lib.mjs` and 25 probe scripts. Each probe prints `PASS` / `SKIP` / `FAIL` lines, saves screenshots under `tools/probes/out/`, and exits non-zero on any failure. `SKIP` means the feature's controls were not found on the page — treat repeated SKIP as a signal, not success. Source: `tools/probes/README.md` and the scripts themselves.

## Setup (once)

```bash
cd apps/web && npm install && npx playwright install chromium
ln -sfn ../../apps/web/node_modules tools/probes/node_modules
```

Playwright is a devDependency of `apps/web`. ESM ignores `NODE_PATH`, so the symlink is how the probes resolve `playwright`. Source: `tools/probes/README.md`; `tools/probes/lib.mjs` (header comment).

## Running safely

```bash
export QA_BASE_URL=https://qa.example.com   # QA frontend, never production
export QA_EMAIL=qa-user@example.test        # QA tenant account
export QA_PASSWORD='...'
node tools/probes/w29-language-sync.mjs
```

Run all of them (skipping the helper):

```bash
for p in tools/probes/*.mjs; do [ "${p##*/}" = lib.mjs ] || node "$p" || exit 1; done
```

Safety rules, from `tools/probes/README.md` and the code:

- **QA environment only, never production.** The default base URL in `lib.mjs` is `http://127.0.0.1:5173` (local dev server); set `QA_BASE_URL` to the QA frontend. The API origin defaults to `http://127.0.0.1:8000/api/v1` for local runs and the Render API otherwise; override it with `QA_API_URL`.
- **Use a QA tenant account.** The probes log in with `QA_EMAIL` / `QA_PASSWORD` (setting names only — never put a real password in a file or a shared message). Probes that need admin access print `NOT testable without admin` instead of failing silently.
- **No destructive actions.** The upload probe deletes the document it creates; the draft probe clears the draft it writes; the bulk-bar probe deletes the memory items it seeds. The one exception to be careful with is `chat-send.mjs`: it sends one chat message and waits for a reply, which triggers a model call — run it once, do not loop it.
- **Cold starts are not failures.** The free Render static site can take 5–15 seconds on a cold request; the login helper waits and reloads once before giving up.
- `HEADFUL=1` opens a visible browser for debugging. `CHROME_PATH` can point at another Chromium binary. Screenshots land in `tools/probes/out/` (git-ignored, with `node_modules`, per `tools/probes/.gitignore`).

## Shared helper

### lib.mjs

Not a probe. Exports `launch()`, `newContext()`, `login()`, `gotoScreen()`, `switchLang()`, `firstVisible()`, `apiCall()`, `apiBase()`, `shot()`, `pass()` / `skip()` / `fail()` / `check()`, `done()`, and `base()`. Login is cookie-form based (fill `#auth-email` / `#auth-password`, click the localized sign-in button, wait for the form to detach). Direct API calls run inside the page using the Bearer token from localStorage (`a30_access_token`), with one retry because the free API can drop the first request while waking. `gotoScreen()` clicks a nav button by name (English and Arabic). Source: `tools/probes/lib.mjs`.

## Live probes (need QA login)

### a11y-axe.mjs

Accessibility sweep with axe-core (WCAG 2.0/2.1 A and AA) over the logged-in screens, in English and, with `AXE_LANG=ar`, in the Arabic RTL UI. Fails if any screen reports violations. Needs axe-core installed locally; set its location with `AXE_PATH`. Source: `tools/probes/a11y-axe.mjs`; `tools/probes/README.md`.

### ar-mobile-390px.mjs

Arabic RTL at 390 px: switches the UI to Arabic, visits every screen, and checks each for horizontal page overflow and clipped elements, taking a screenshot per screen. Restores English afterward. Source: `tools/probes/ar-mobile-390px.mjs`.

### chat-send.mjs

Sends one chat message in Conversations and waits up to 90 seconds for an assistant reply (or a localized fallback), then checks the message appears in the log and that no page errors occurred. Triggers a real model call — run once, never in a loop. Source: `tools/probes/chat-send.mjs`.

### command-palette.mjs

Opens the command palette with Ctrl+Shift+K, checks it lists commands on open, and checks Escape closes it. Source: `tools/probes/command-palette.mjs`.

### draft-autosave.mjs

Writes a composer draft in Conversations, reloads the page, checks the draft survived, then clears the draft it wrote. Source: `tools/probes/draft-autosave.mjs`.

### memory-crud.mjs

Creates a memory item through the UI, checks it appears in the list, checks the search box keeps matching items visible and hides non-matching ones, deletes the item through the confirm dialog, and verifies via the API that it is gone. Source: `tools/probes/memory-crud.mjs`.

### offline-indicator.mjs

Drops the network in the browser context, checks the offline banner appears, reconnects, and checks the banner clears. Source: `tools/probes/offline-indicator.mjs`.

### print.mjs

On the Memory screen, clicks the print button, checks `window.print` was invoked, and captures a screenshot with the print stylesheet applied. Source: `tools/probes/print.mjs`.

### quick-capture.mjs

Opens quick capture, checks the input appears, types text, and checks Escape dismisses it without saving. Source: `tools/probes/quick-capture.mjs`.

### spend-outlook.mjs

Checks the M11 outlook table on Budgets & Usage has at least one provider/model row with dollar amounts in Western digits, then switches to Arabic and checks the heading is Arabic. Skips when the tenant has no actual usage this month. Source: `tools/probes/spend-outlook.mjs`.

### subscriber-table-sort-pager.mjs

On the subscriber screen (admin only — prints `NOT testable without admin` when the nav button is missing), checks the sort toggle changes the row order and the pager advances to a different first row. Source: `tools/probes/subscriber-table-sort-pager.mjs`.

### w27-bulk-bar.mjs

Memory bulk bar: uses existing memory items when present, otherwise seeds two low-confidence items through the API (they land in the review queue), checks the bulk bar appears on multi-select, and deletes anything it seeded. Source: `tools/probes/w27-bulk-bar.mjs`.

### w28-upload-progress.mjs

Uploads a document in Documents/Knowledge, checks a progress indicator appears, cancels the upload, and checks the progress is dismissed. Cleans up the document it created. Source: `tools/probes/w28-upload-progress.mjs`.

### w29-language-sync.mjs

Language preference sync: switches language in one session, checks the page direction changed, opens a fresh session with the same account, and checks the fresh session shows the same language (proving the preference reached the server). Restores the original language at the end. Source: `tools/probes/w29-language-sync.mjs`.

### w30-admin-cards-390px.mjs

Admin cards at 390 px: checks there is no horizontal scroll and that cards use the narrow layout. Needs admin access; prints `NOT testable without admin` otherwise. Source: `tools/probes/w30-admin-cards-390px.mjs`.

### b2.mjs

A bundle of small checks: per-route `document.title` differs (W31); no Arabic-Indic digits on the Tasks screen (W23); a task filter changes the URL (W26); the 404 page for a bogus route (W32); the `/status` page (P32); and Shift+Slash (or `?`) opens the shortcut overlay (P31). Source: `tools/probes/b2.mjs`.

### b3.mjs

Tasks filter chips (W26): clicking a filter chip puts `status` in the URL, and after a reload the chip is still active. Also checks `?` opens the shortcut overlay and Escape closes it (P31). Source: `tools/probes/b3.mjs`.

### fab-pos.mjs

At phone size (393×751), reports where the floating Remember button (`.w8-fab`) sits and checks it sits above the bottom tabs on the home screen; also logs its position on Conversations. Source: `tools/probes/fab-pos.mjs`.

### fc.mjs

Forecast card: opens Budgets & Usage and checks the `.forecast-card` is visible, printing its first 300 characters. Source: `tools/probes/fc.mjs`.

### ov.mjs

Agent oversight: opens My Space, opens the Agents section, and checks the `[data-testid="agent-oversight"]` panel is visible. Source: `tools/probes/ov.mjs`.

### rv.mjs

Notification relevance: opens My Space, opens the Notifications section, checks the `[data-testid="notification-relevance"]` panel is visible, and checks whether a "loading preferences" message is still showing after 4 seconds. Source: `tools/probes/rv.mjs`.

## Mocked probes (no credentials, no live backend)

These answer every `/api/v1` request inside Playwright with canned data, so they run against a local build with no login and no network to production. They use placeholder tokens in localStorage, not real credentials.

### mock-dialogs.mjs

Dialog/drawer behaviour in Arabic and English at 390 px: the dialog is visible with `aria-modal=true`, focus starts inside, 25 Tab presses stay inside, Escape closes it, focus returns to the opener, and the drawer opens from the right edge in RTL. Source: `tools/probes/mock-dialogs.mjs`.

### mock-render.mjs

Rendered Arabic/English pass at 390 and 1280 px with the mocked API. Modes: `empty` (default), `error` (API returns 500), `offline`. Per screen it checks horizontal overflow, page errors, `html dir`/`lang`, and Latin words leaking into Arabic text, and takes screenshots. Run it against a local build:

```bash
(cd apps/web && npx vite build --outDir /tmp/mockdist); (cd /tmp/mockdist && python3 -m http.server 4173 &)
QA_BASE_URL=http://127.0.0.1:4173 node tools/probes/mock-render.mjs [empty|error|offline]
```

Source: `tools/probes/mock-render.mjs` (header comment).

### mock-shots.mjs

Screenshots of chosen screens with the mocked API at 390 px, for visual review. Usage: `CHROME_PATH=/path/to/chrome node tools/probes/mock-shots.mjs <outdir> [lang] [screen indexes, comma]` — defaults to `/tmp/shots`, Arabic, screens `1,3,9,10`. Source: `tools/probes/mock-shots.mjs`.

## Not a QA probe

### pg.mjs

Checks the public GitHub Pages chat-samples index (`https://aliwakkaf103-collab.github.io/My-workspace/chat-samples/`): lists every linked sample page, loads each, and logs its HTTP status, title, length, and page errors. It does not log in and does not touch the app; it is a link checker for the published samples. Source: `tools/probes/pg.mjs`.

## Review notes (2026-12-05)

- The probes were read, not run, in this worktree: no probe was executed here, so no PASS/FAIL result is claimed. The `tools/probes/README.md` coverage map lists 17 probes; this page also covers the 9 files the README does not list (`b2`, `b3`, `fab-pos`, `fc`, `mock-dialogs`, `mock-render`, `mock-shots`, `ov`, `pg`, `rv`) because the README's "run all" loop executes every `*.mjs` except `lib.mjs`, including them.
- Small mismatch to flag: `tools/probes/README.md` says the palette opens with Ctrl+K, but `command-palette.mjs` opens it with Ctrl+Shift+K. The page follows the script.
- `pg.mjs` points at a public GitHub Pages URL; whether that site is still live was not checked here.
- `w28-upload-progress.mjs` seeds a project when uploads need one; the README says the probe cleans up the document it creates, and that claim was not re-verified by running it.
