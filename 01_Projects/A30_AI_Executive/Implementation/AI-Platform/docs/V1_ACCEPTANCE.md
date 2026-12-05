# V1 acceptance checklist

One verifiable list: **v1 is complete when every "Not yet" row below is either proven live
or explicitly accepted by the owner as out of scope.** Rules:

- "Proven live" means checked on the deployed build (real browser, qa account, or the owner's
  phone), with the date and deployed commit recorded. Unit tests and local builds never
  count. Update a row only with probe evidence.
- "Who": **Agent** = an Instinct agent can run the check against the live deployment.
  **the owner** = needs the owner, his account, or his phone.
- Statuses pulled from `01_Projects/A30_AI_Executive/AI_STATE.md` (2026-12-04 ~01:55 update), `MATRIX_wave34.md`, and
  `OPEN_ITEMS.md` on 2026-12-04.
- Read-only re-audit 2026-12-04 ~03:17 (+03) by builder B2: public endpoints, rendered
  pages in headless Chrome, no credentials and no authenticated calls. Rows touched: A1, A5,
  A7, B19. Everything else was out of read-only reach and is unchanged. Hardening waves 1-4 (51 ops) are tracked as a block in
  `MATRIX_wave34.md` (41 live-probed, 4 partial, the rest owner-only/unit-only) and are not
  repeated row by row here.

## A. Core platform

| # | Feature | Exact live check | Who | Status |
|---|---|---|---|---|
| A1 | Site and API serve | Open the web URL, see the Arabic RTL shell; `GET /api/v1/readyz` returns ready | Agent | Proven live 2026-12-03 (`4cc4b379`), re-confirmed 2026-12-04 (`0188d09d`), re-confirmed read-only 2026-12-04 ~03:17: web 200 with `lang="ar" dir="rtl"` and Arabic title, rendered login shell in headless Chrome (EN and AR toggle both render); readyz 200 `ready`, db ok, worker heartbeat 130 s, `llm_key_present: true`, degraded empty; livez 200. The deployed commit is not exposed on public endpoints |
| A2 | Email/password registration + login code mail | Register a fresh account through the UI; the code mail actually arrives | Agent | Proven live 2026-12-04 (`0188d09d`, code mail sent after the env move) |
| A3 | Owner sign-in through the real UI | Sign in with the owner account; `/admin/health` card loads with real numbers | Agent | Proven live 2026-12-03 ~22:31 (`4cc4b379`) |
| A4 | Session persistence + logout | Reload stays signed in; logout returns to the login screen; session hint cookie set and cleared | Agent | Proven live 2026-12-04 (`0188d09d`) |
| A5 | Google sign-in in a browser | Complete the Google flow from the login page in a desktop browser and land signed in | Agent | Not yet; completion needs a real Google account. Initiation proven read-only 2026-12-04 ~03:17: button renders on the login page in headless Chrome (EN + AR), `GET /api/v1/auth/google/start` returns 200 with a well-formed `authorization_url` (client_id, API callback redirect_uri, state, 600 s expiry), and following it Google 302s to its account sign-in page with no `invalid_client` error. (In the Android app the button is hidden by v1 decision 2026-12-04; in-app completion is post-v1, see `OPEN_ITEMS.md`) |
| A6 | Tenant isolation | Two disposable accounts see zero of each other's data; cross-tenant reads 404 | Agent | Proven live 2026-12-03 (`4cc4b379`), contacts RLS forced and re-proven 2026-12-04 |
| A7 | Stale conversation handling | Open an old/unknown conversation link: 404, no 500 | Agent | Proven live 2026-12-03 22:02 (`4cc4b379`); supporting read-only signal 2026-12-04 ~03:18: SPA route serves 200 shell, `GET /api/v1/conversations/{zero-uuid}/messages` without a token returns clean 401 UNAUTHENTICATED (no 500) |

## B. Product features

| # | Feature | Exact live check | Who | Status |
|---|---|---|---|---|
| B1 | Chat: send a message, get a reply | Send one message in a conversation; a reply streams back | the owner | Not yet on his phone; covered by browser use (A1/A3 sessions) |
| B2 | Password change + session management | Change password, list sessions, revoke one, log out all | Agent | Proven live 2026-12-03 ~22:55 (`4cc4b379`, S04-S07) |
| B3 | Memory: pin, expiry, import | Pin a memory, set expiry, import a markdown file | Agent | Pin + expiry API proven 2026-12-03 (`4cc4b379`, P10/P13); import proven 2026-12-04 (`0188d09d`) |
| B4 | Contacts: list + import | Import a contacts file, rows appear, isolated per user | Agent | Proven live 2026-12-04 (`0188d09d`) |
| B5 | Documents: upload with progress/cancel | Upload a file into Knowledge, watch progress, cancel one | Agent | Proven live 2026-12-04 (`0188d09d`) |
| B6 | Tasks: comments + timeline | Add a comment, see it and the cancel reason in the timeline | Agent | Proven live 2026-12-04 (`0188d09d`) |
| B7 | Preferences (language, theme, tone) | Change a preference, reload, it sticks; language syncs | Agent | Proven live 2026-12-04 (`0188d09d`) |
| B8 | Share summary by email | Share a summary; the mail really arrives (sent via Gmail) | Agent | Proven live 2026-12-04 (`0188d09d`) |
| B9 | Offline indicator + draft autosave + quick capture | Go offline: banner appears; typed draft survives reload; quick capture saves | Agent | Proven live 2026-12-04 (`0188d09d`) |
| B10 | Command palette | Ctrl+K and Ctrl+Shift+K open the palette and act | Agent | Proven live 2026-12-04 (`0188d09d`) |
| B11 | Mobile layout | 390 px wide viewport: no horizontal scroll; Arabic screens included | Agent | 390 px proven 2026-12-04 (`0188d09d`); Arabic mobile width for Wave 7/8 screens not yet |
| B12 | Non-owner cannot reach admin/owner APIs | Non-owner account gets 403 on S25/S26 owner endpoints | Agent | Proven live 2026-12-04 (`0188d09d`); remaining owner-only paths (S14/S15 wiring, S16/S17, P25/P26 owner, owner POST /admin/invites) unit-only, not yet |
| B13 | Owner health UI fields | Owner opens `/admin/health`: all P27 fields render with live data | Agent | Not yet (owner UI probe pending) |
| B14 | Budget warning (P19) | Approach the free-tier budget: warning shows actual-not-estimated numbers | Agent | Not yet |
| B15 | Reindex (P23) + citations (P24) | Trigger a reindex; a chat answer cites the right document | Agent | Not yet (needs an embedding/model call; model tasks stay off in prod per guardrail) |
| B16 | Bulk-select bar (W27) + dismissal cards (P28) + admin cards (W30) | Select items in a list, bulk bar appears and acts | Agent | Not yet (no selectable items found in the UI for qa28; W30 needs an admin qa account) |
| B17 | Service-worker update notice (W18) | Deploy twice; the old tab offers the update | Agent | Not yet (needs two deploys to observe) |
| B18 | Voice: one single TTS call | One text-to-speech call returns HTTP 200 with audio (no burst) | Agent | Not yet (Google quota 429; finish-line item 10) |
| B19 | Print + web quality | Print a page; Lighthouse re-run after the PostHog deferral | Agent | Proven live 2026-12-04: print proven (`0188d09d`); Lighthouse 12.8.2 re-run 2026-12-04 ~03:18 against the live URL, mobile: performance 79, accessibility 100, best-practices 100, SEO 100 (B2 setup). Same-day run on a different machine (npm lighthouse, mobile profile, login page, 3 runs): performance 0.65-0.69, LCP about 5 s, TBT 490-620 ms. Numbers are not comparable across setups; compare only within one setup. |
| B20 | Per-route rate limits (S21) | Trigger the 20/min route rule | Agent | Not provable live: stricter login limiters fire first (documented finding; `01_Projects/A30_AI_Executive/AI_STATE.md`) |

## C. Android app (the owner's phone)

Exact steps and order: `ANDROID_PHONE_TEST.md`.

| # | Feature | Exact live check | Who | Status |
|---|---|---|---|---|
| C1 | App opens the site | Install the CI APK; loading screen shows "v2.1.0 (3)", then the site | the owner | Not yet. (Firebase Robo run 4 rendered the site on a Pixel 5, 2026-12-03; the owner's phone is the acceptance) |
| C2 | Login on the phone | Sign in with email and password (Google button hidden in-app by design) | the owner | Not yet |
| C3 | Arabic RTL on the phone | Screens read right-to-left, nothing cut off | the owner | Not yet |
| C4 | Send a message on the phone | Message sends, reply arrives | the owner | Not yet |
| C5 | Offline banner on the phone | Airplane mode shows the banner, removing it refreshes | the owner | Not yet |
| C6 | Session survives app kill | Kill from recents, reopen: still signed in | the owner | Not yet |
| C7 | Back / upload / download in the WebView | Back goes one page back; a file uploads into Knowledge; an export lands in Downloads | the owner | Not yet (finish-line item 2; download fixed for API 26-28 on `fix-android-download-permission`, unmerged) |

## D. Operations

| # | Feature | Exact live check | Who | Status |
|---|---|---|---|---|
| D1 | Encrypted backup + restore | Newest dump decrypts; restore into a throwaway branch matches live counts | Agent | Restore proven 2026-12-03 (50/50 tables, 3 differ only by newer rows) |
| D2 | Weekly backup recurrence | A new encrypted dump lands on the owner's cloud drive after each weekly run | Agent | Not yet verified end-to-end (schedule exists; verify after the next run) |
| D3 | Uptime monitor | The daily GitHub Actions uptime run is green | Agent | Running: Actions healthy again 2026-12-04 (e.g. run 47226802825) |
| D4 | Weekly digest mail | The digest mail arrives after the weekly run | Agent + the owner | Not yet (workflow dispatch-only until secrets exist; see `.github/workflows/a30-weekly-digest.yml`) |
| D5 | Neon free-cap safety | Compute under 360000 s on 2026-12-31; endpoint idles | Agent | Not yet (due 2026-12-31, finish-line item 8) |

## Explicitly out of v1 (accepted, do not chase)

- Google sign-in completing inside the Android app (custom tab + deep link): post-v1, listed in `OPEN_ITEMS.md`.
- Skills execution stays OFF in production.
- ADR-0002 tier backfill: deferred, no user-visible change.
- S21 live proof: accepted as unit-only unless a safe probe is designed.

## Review notes (2026-12-05)

Wording and consistency pass (task 41, branch `muse/v1-acceptance-wording`). No criterion,
status, number or date in the tables was changed. One wording fix was made in the body:
A1's trailing fragment "Deployed commit not exposed on public endpoints" is now a full
sentence ("The deployed commit is not exposed on public endpoints"). Everything else
below is a checked observation for the lead; nothing here changes a row.

Checked live 2026-12-05 via raw.githubusercontent.com (main), all HTTP 200:
`docs/V1_ACCEPTANCE.md`, `apps/web/src/i18n/arCopy.test.ts`, `docs/MATRIX_wave34.md`,
`docs/OPEN_ITEMS.md`, `docs/ANDROID_PHONE_TEST.md`, `docs/FINISH_LINE.md`,
`01_Projects/A30_AI_Executive/AI_STATE.md`, `.github/workflows/a30-weekly-digest.yml`
(paths relative to the repo root unless noted). `docs/AI_STATE.md` returns 404 — see the
reference-paths note below.

Arabic-copy rules (`arCopy.test.ts`): this file holds no Arabic copy and no tanwin
spelling issue, and no "(manifest)"; nothing to fix. The sfStep2 rule does not
apply here.

Cross-references verified against the live sources:

- Waves 1–4 tally: the intro's "(41 live-probed, 4 partial, the rest owner-only/unit-only)"
  matches `AI_STATE.md` ("41 live-probed, 4 partial, 6-7 owner-only or unit-only,
  1 not provable live (S21 route limits)", tally as of 2026-12-03 22:03) and
  `FINISH_LINE.md` item 4. Note the source tally itself is loose by one
  (41 + 4 + 6 + 1 = 52 against 51); this file's "the rest" (= 6 by arithmetic, S21
  included) stays self-consistent and was left unchanged.
- B20 / S21: confirmed in `AI_STATE.md` ("not provable live, because older login
  limiters trigger first. Those 429 responses carry no Retry-After header") and in
  `MATRIX_wave34.md` (S21 "NOT PROVABLE LIVE", login 429s after 10 / 7 tries).
- B12 owner-only paths: confirmed in `MATRIX_wave34.md` ("S14, S15 not wired; S16, S17,
  P25 retry, P26 owner paths, S13 owner paths, owner POST /admin/invites: owner-only,
  unit-only").
- B18 / C7 / D5 finish-line cross-references: confirmed in `FINISH_LINE.md` — item 10 is
  the single live TTS call, item 2 is the phone Back / upload / download check, item 8
  is Neon compute under 360000 s on 2026-12-31.
- C1: confirmed in `docs/ANDROID_PHONE_TEST.md` (loading screen shows
  "A30 AI Executive v2.1.0 (3)") and in `AI_STATE.md` (Firebase Robo run 4, Pixel 5
  API 30, 2026-12-03 22:53, site rendered).
- A5 / Android Google sign-in: confirmed in `OPEN_ITEMS.md` (button hidden in the
  WebView by v1 decision 2026-12-04; in-app completion is post-v1, custom tab +
  deep link). Matches the out-of-v1 list.
- D1: confirmed in `AI_STATE.md` ("Restore proven 2026-12-03 on a throwaway Neon
  branch: 50 of 50 tables, 47 identical row counts, 3 differ only by rows written
  after the dump"). The table's shorter "(50/50 tables, 3 differ only by newer rows)"
  is accurate and was left unchanged.
- D4: confirmed in `.github/workflows/a30-weekly-digest.yml` (repo root) — `on:` is
  `workflow_dispatch:` only, the weekly schedule is commented out, and the header
  comment schedules it only after the named secrets exist.
- Re-audit rows: A1, A5, A7, B19 each record the 2026-12-04 ~03:17/03:18 read-only
  re-audit in their Status text, as the intro says.

Consistency observations — lead decides, no change made:

- Status vocabulary is mixed: most rows lead with "Proven live" / "Not yet", but B3,
  B11 and D1 lead with bare "proven", D3 leads with "Running:", and B20 with
  "Not provable live". Standardise only if the lead wants it.
- Two rows carry a mixed status with no single lead label: B11 (390 px proven;
  Arabic mobile width for Wave 7/8 screens not yet) and B12 (non-owner 403 proven;
  remaining owner-only paths unit-only). Splitting them is a lead call.
- B1 tension: Who is "the owner" (phone check) but the status says "covered by
  browser use (A1/A3 sessions)". Lead to confirm whether browser coverage counts
  toward B1 or the row stays "Not yet" until the phone check.
- B16 may be stale: `MATRIX_wave34.md`, "Update 2026-12-04 13:58 (v0.1-rc1 smoke,
  prod code 4b6bbc70)", lists the bulk bar among the 75 PASS probe pack, while B16
  still says "Not yet (no selectable items found in the UI for qa28...)". Lead to
  re-check whether the smoke-pack result closes the bulk-bar half of B16 (W30 admin
  cards still need an admin qa account). Status left unchanged — not verified here.
- Reference paths: `AI_STATE.md` and `.github/workflows/a30-weekly-digest.yml` as
  written resolve outside `docs/` — AI_STATE.md lives at
  `01_Projects/A30_AI_Executive/AI_STATE.md` and the workflow at repo-root
  `.github/workflows/` — while the sibling refs (`MATRIX_wave34.md`,
  `OPEN_ITEMS.md`, `ANDROID_PHONE_TEST.md`) are `docs/` files. Lead to say whether
  to qualify the two out-of-`docs/` paths.
- Staleness: statuses here were pulled 2026-12-04, but `AI_STATE.md` has a newer
  2026-12-05 ~03:30 update block (emulator smoke 21/21, API probes). No V1 row was
  changed on the strength of it — C2/C4 stay owner-phone checks (an emulator run is
  not the owner's phone) — but the lead should confirm nothing else moved.
- B19: a third Lighthouse setup exists in `MATRIX_wave34.md` (2026-12-04 13:32
  update, perf 0.77–0.82 across three runs). Not added here; B19 already warns
  numbers are not comparable across setups.
- Not verified live: D3's run 47226802825 (GitHub API returned 403 rate-limit for
  the unauthenticated request) and C7's branch `fix-android-download-permission`
  (branch refs are not checkable via raw file fetch). Both left as written.

Links-and-paths second pass (task 157, branch `muse/links-v1-acceptance`). Base HEAD
`3211453d5c753d526fcda68ad92e732c86bda4cf` ("MUSE_TASKS: batch 7 (179-228)",
2026-12-05 11:16:22 +03). Three path fixes made in the body above; no criterion,
status, number or date was changed.

Fixed:
- Intro: bare `AI_STATE.md` is now `01_Projects/A30_AI_Executive/AI_STATE.md`
  (raw fetch 200; `docs/AI_STATE.md` and repo-root `AI_STATE.md` both 404).
- B20: the same fix in "(documented finding; AI_STATE.md)".
- Section C intro: `docs/ANDROID_PHONE_TEST.md` is now `ANDROID_PHONE_TEST.md`
  (sibling in the same `docs/` folder; `docs/docs/ANDROID_PHONE_TEST.md` and
  repo-root `docs/ANDROID_PHONE_TEST.md` both 404).

Verified live 2026-12-05 via raw.githubusercontent.com (main), all HTTP 200:
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/docs/MATRIX_wave34.md`,
`.../docs/OPEN_ITEMS.md`, `.../docs/FINISH_LINE.md`, `.../docs/ANDROID_PHONE_TEST.md`,
`01_Projects/A30_AI_Executive/AI_STATE.md`, `.github/workflows/a30-weekly-digest.yml`.
No `http(s)://` URL appears in this file, so no external link was checked. API routes
(`/api/v1/readyz`, `/api/v1/auth/google/start`,
`/api/v1/conversations/.../messages`) are endpoints, not file paths, and were not
re-probed here.

Newly verified (task 41 could not check these): branch
`fix-android-download-permission` exists (GitHub tree page 200) and Actions run
47226802825 exists (GitHub run page 200).

Left as written, lead decides:
- D4's `.github/workflows/a30-weekly-digest.yml` is repo-root-anchored and exists;
  the file now mixes doc-relative sibling paths (`MATRIX_wave34.md`,
  `OPEN_ITEMS.md`, `ANDROID_PHONE_TEST.md`) with repo-root paths (AI_STATE.md,
  the workflow). No single convention was imposed.
- Task 41's review-notes block above still cites `docs/...` paths as "relative to
  the repo root unless noted"; those were its own working paths and were left
  untouched as a historical record.

Arabic: this file holds no Arabic copy, so no tanwin spelling issue arises.
