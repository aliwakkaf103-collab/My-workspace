# Actions only the owner can do

Everything on this page needs the owner, his phone, his accounts, or his
decision. Nothing here can be done by the lead or by Muse. Each section gives
the exact steps from the source page and links to it; the source page is the
record, this page is only the checklist. Status words follow
`../../../MASTER_PLAN_FULL_VERSION.md` section 9: **built**, **built, not
live-tested**, **in progress**, **not built**, **held**.

Source pages: [ANDROID_PHONE_TEST.md](../ANDROID_PHONE_TEST.md),
[AR_REVIEW.md](../AR_REVIEW.md), [V1_ACCEPTANCE.md](../V1_ACCEPTANCE.md),
[OPEN_ITEMS.md](../OPEN_ITEMS.md), [FINISH_LINE.md](../FINISH_LINE.md).

## 1. Phone checks (finish-line items 1, 2, 3)

Full steps and order: [ANDROID_PHONE_TEST.md](../ANDROID_PHONE_TEST.md).
Status: **built, not live-tested** — the app is built and CI-compiled, nothing
is device-tested yet (master plan section 6).

### 1a. Install and first run (finish-line item 1)

From `ANDROID_PHONE_TEST.md` sections 1–2:

1. Open the repo on GitHub and go to the **Actions** tab.
2. Open the latest successful **A30 Android build** run on `main` (it runs on
   every change under `apps/android/` and can also be started manually with
   "Run workflow").
3. At the bottom of the run page, download the artifact named
   **A30-debug-apk**. It is a zip; inside it is `app-debug.apk`. Artifacts are
   kept for 14 days, so use a recent run.
4. Get `app-debug.apk` onto the phone (download it in the phone's browser
   while signed in to GitHub, or copy it over USB).
5. Before installing, update **Android System WebView** in the Play Store; the
   app renders the website inside a WebView.
6. Open `app-debug.apk` on the phone. Android asks to allow installs from this
   source: allow it **only for the app you opened the file with** (browser or
   file manager).
7. Install, then open the app.
8. After the install, go back and **turn the unknown-sources permission off
   again** (Settings -> Apps -> the app you used -> Install unknown apps).
9. Only ever install APKs built by this repo's own Actions runs. Never install
   one received through chat or email.

Then run checks 1–15 in `ANDROID_PHONE_TEST.md` section 3, in order:
app opens (loading screen shows "A30 AI Executive v2.1.0 (3)", then the
website login appears); login with the owner account's email and password
(the Google button is hidden inside the app on purpose); Arabic RTL;
send a message; offline banner; session persistence after killing the app;
notification preferences (5 checkboxes); a preference sticks; quiet hours;
relevance panel; forecast card on the Budgets page; monitors stay off;
conversation header ⋯ menu; drawer chat history; phone top bar.
Finish-line item 1 is yes only when the owner installs the APK, sees
"v2.1.0 (3)", sees the website login in Arabic RTL, and signs in — by
screenshot.

### 1b. Back, upload, download (finish-line item 2)

From `FINISH_LINE.md` item 2 and `V1_ACCEPTANCE.md` row C7 — no check for this
exists in `ANDROID_PHONE_TEST.md` yet:

1. Back button goes back one page.
2. A file upload works (for example into Knowledge).
3. A download or export lands in Downloads.

Three separate yes/no taps by the owner. Note from `V1_ACCEPTANCE.md` C7:
the download fix for API 26–28 is on branch `fix-android-download-permission`,
unmerged.

### 1c. Phone control on the real device (finish-line item 3)

From `ANDROID_PHONE_TEST.md` section 4, parts A–D in order. Stop and note the
step number at the first failure. Status: **built, not live-tested** — the
Kotlin handlers are unit-tested, the device flow (pairing, polling, the OS
actions) is not tested on device.

A. Enrol and pair:

1. A1 — In the website (signed in as the owner), open the Devices section and
   enrol the phone with a name such as "A30 test phone". Pass: the device
   appears in the list with a pairing state of "not paired".
2. A2 — Press the pairing-code button for that device. Pass: a one-time code
   appears. It is shown once and is valid for 10 minutes. Do not screenshot
   it into chat.
3. A3 — In the app open the edge ⋯ menu, then "الإعدادات والتحكم بالهاتف",
   then the **Phone control (experimental)** section. Pass: two fields,
   workspace slug and pairing code.
4. A4 — Enter the workspace slug and the code, press **Pair** ("اقتران").
   Pass: the message "Paired" ("تم الاقتران"). A wrong or old code gives
   "Code invalid, used or expired" and does not pair.
5. A5 — Press **Start** ("تشغيل"). Pass: a permanent notification
   "A30 / التحكم بالهاتف مفعّل" with a stop action appears. The website device
   list now shows the device as paired.
6. A6 — Allow notifications for the app when Android asks (needed for the
   notify test).

B. How to send a command: the website command panel always sends an **empty
payload**, so from the website only `device.ring` (its payload is optional)
can be queued; the other six executed kinds answer "validation error" there.
Send the test commands with `curl` from a computer, using the exact script in
`ANDROID_PHONE_TEST.md` section 4 part B. Never paste a token or password into
chat. The phone picks a queued command up within about 15 seconds (it polls
every 15 s, never faster).

C. One test per command kind (all low risk, no approval step): C1
`device.notify`, C2–C3 `device.torch` on then off, C4 `device.vibrate`,
C5 `device.clipboard_set`, C6 `device.open_url`, C7 `device.open_app`,
C8 `device.ring` on silent, C9 `device.ring` from the website. Exact `send`
lines and pass looks are in `ANDROID_PHONE_TEST.md` section 4 part C.

D. Things that must be refused or rejected: D1–D4 (bad URL scheme, vibrate
over 2000 ms, ring over 20 s — server answers 422), D5–D6 (`calls.place`,
`messages.send` — status `pending_approval`, then press **Reject** in the
website panel; do not approve), D7 (`device.ping` — phone answers `failed`
with `refused:not_supported_on_device`), D8 (press **Stop** in the app, then
send `device.vibrate` — nothing buzzes, the command expires after 120 s),
D9 (revoke the device on the website — the app's next poll gets a 401,
clears its token and stops).

For each failed check write the check number, what actually happened, and a
screenshot. Add them as a dated bullet in `OPEN_ITEMS.md`, or send them to
the assistant chat with the screenshots. Do not mark any finish-line item
passed until the phone shows it.

## 2. Arabic string review (finish-line item 5)

Source: [AR_REVIEW.md](../AR_REVIEW.md). Status: **in progress** — 26 of 594
rows marked OK, 568 rows still open.

Exact steps, from the rule at the top of `AR_REVIEW.md`:

1. Open `AR_REVIEW.md` (594 rows: 591 new keys, 3 changed keys, added or
   changed during the 2026-12-03 work).
2. For each row, read the Arabic (current) column against the English column
   and fill the last column with **OK** or your wording. Western digits.
3. The open questions the lead recorded in `OPEN_ITEMS.md` ("Needs the
   owner"): "$" vs "دولار", chart bar direction in Arabic, Levantine wording.
   Two of those already have a live answer to confirm or overturn: row 447
   `usageColCost` is live as "التكلفة ($)" (the table snapshot says
   "الكلفة (دولار)"), and row 510 `unitUsd` is "دولار".
4. Finish-line item 5 is yes only when the owner marks each row reviewed or
   changed in the one list; zero left unreviewed.

Note: 374 keys were added after 2026-12-03 and are not in this review (375
as of base `3211453d`, per the task-182 note in `AR_REVIEW.md`); they are a
lead decision, not part of this review.

## 3. CI route choice (finish-line item 9)

Sources: [FINISH_LINE.md](../FINISH_LINE.md) item 9, [OPEN_ITEMS.md](../OPEN_ITEMS.md)
item 7, [V1_ACCEPTANCE.md](../V1_ACCEPTANCE.md) row D4. Status: **not built** —
no route has been chosen and run green yet. Note: `docs/dev/CI_ROUTE_OPTIONS.md`
does not exist at base `39aaf91`; the choice below is taken from these three
pages instead.

Exact steps:

1. Choose **one free CI route** for tests and APK builds. GitHub Actions is
   the route in use today: the repo is public since 2026-12-04 and runs are
   green (Android build, emulator) after the 2026-11-30 to 12-03 billing
   block on the private repo (`OPEN_ITEMS.md` item 7). Render deploys do not
   depend on it.
2. Confirm the chosen route with **one green run on current main**
   (`FINISH_LINE.md` item 9 check).
3. Decide the QA-secrets question (`OPEN_ITEMS.md` item 7): the on-device
   login run needs QA secrets in GitHub. Either add the secrets, or accept
   no on-device login run. Only the owner can add them.
4. Related, also owner-gated: the weekly digest mail (`V1_ACCEPTANCE.md` D4)
   is workflow-dispatch-only until the named secrets exist
   (`.github/workflows/a30-weekly-digest.yml`); it stays not yet until the
   owner adds them or accepts it dispatch-only.
5. For the lead's order (master plan section 2): the real-Postgres CI job
   (`a30-postgres-tests.yml`, manual) is **built, not live-tested** — built,
   NOT yet run on GitHub. Running it is a lead action once the owner has
   picked the route; it is listed here only so the owner knows the route
   choice unblocks it.

## 4. Voice check (finish-line item 10)

Sources: [OPEN_ITEMS.md](../OPEN_ITEMS.md) item 8, [FINISH_LINE.md](../FINISH_LINE.md)
item 10, [V1_ACCEPTANCE.md](../V1_ACCEPTANCE.md) row B18. Status: **not built**
— no live TTS call has succeeded yet.

Exact steps:

1. Wait until the Google quota recovers (the call is blocked on quota 429
   today).
2. Run **one single** text-to-speech call against the live API — one call,
   not a burst.
3. Pass looks like: HTTP 200 with audio.

The owner confirms when the quota has recovered and the single call may run;
the call itself is one live probe, recorded with the date.

## 5. Owner decisions still open

These are decisions, not checks. Each needs the owner's yes; the lead cannot
decide them.

| # | Decision | Source | Status |
|---|---|---|---|
| 1 | ADR-0002: backfill of existing users' tiers (nothing changes until decided) | `OPEN_ITEMS.md`, "Needs the owner" | not built |
| 2 | Stray zips: approve moving `7x1last.zip`, `7x7.zip`, `7x8.zip`, `7x9.zip`, `7x10.zip`, `A30_AI_Executive_Developer_Package_v5.zip` to `03_Archive/A30_AI_Executive/` with a one-line note each (proposal; nothing deleted) | `OPEN_ITEMS.md`, "Repo hygiene" | not built |
| 3 | Neon free-cap check on 2026-12-31: compute under 360000 s; endpoint idles (finish-line item 8) | `OPEN_ITEMS.md`; `FINISH_LINE.md` item 8 | in progress |
| 4 | Weekly encrypted Neon dump to the owner's cloud drive is running (finish-line item 6): the drive holds at least 2 dumps, 7 days apart, and the newest decrypts and lists with pg_restore | `FINISH_LINE.md` item 6 | in progress |
| 5 | First slice for skill foundry and multi-agent (the lead builds only after the owner picks it) | Master plan sections 2 and 7 | not built |
| 6 | Nav label rename and button-imperative voice: approved if labels match the screens; the lead applies as one gated change | Master plan section 7 | in progress |
| 7 | Public-material changes on the owner's accounts need the owner's own yes | Master plan section 7 | in progress |
| 8 | Account self-delete and cold-start patch stay **held** until the owner decides after the handover (real purge tested on a throwaway account first) | `OPEN_ITEMS.md` item 13; master plan section 3 | held |

## 6. What is not on this page

Anything the lead or Muse can do without the owner, his phone, his accounts,
or his decision is not listed here: live probes from a browser or QA account,
code and docs patches, CI runs that need no secrets, and the lead's merge
gate. If an item above turns out to be doable without the owner, move it out
of this page and note the move in the review notes below.

## Review notes (2026-12-05)

Task 367 (branch `muse/p10-owner-actions`, base `39aaf91`): new page. Method:
git-free — `docs/handover/OWNER_ACTIONS_NEEDED.md` fetched at base `39aaf91`
(HTTP 404, confirmed new); sources fetched live via raw.githubusercontent.com
at `39aaf91` (HTTP 200): `docs/ANDROID_PHONE_TEST.md`,
`docs/AR_REVIEW.md`, `docs/V1_ACCEPTANCE.md`, `docs/OPEN_ITEMS.md`,
`docs/FINISH_LINE.md`, `MASTER_PLAN_FULL_VERSION.md`;
`docs/dev/CI_ROUTE_OPTIONS.md` fetched HTTP 404 at base `39aaf91`, so the CI
route choice in section 3 is taken from `V1_ACCEPTANCE.md` /
`OPEN_ITEMS.md` / `FINISH_LINE.md` item 9 instead, as the task directs.

- Phone checks (section 1): steps copied exactly from
  `ANDROID_PHONE_TEST.md` sections 1–4 (checks 1–15, A1–A6, C1–C9, D1–D9)
  and `FINISH_LINE.md` items 1–3; item 2 has no check in
  `ANDROID_PHONE_TEST.md` yet, stated as written in `FINISH_LINE.md` /
  `V1_ACCEPTANCE.md` C7. Numbers kept: "v2.1.0 (3)", 14-day artifact
  retention, 10-minute pairing code, 15-second poll, 2000 ms vibrate max,
  20 s ring max, 120 s expiry.
- Arabic review (section 2): 594 rows, 591 new + 3 changed, 26 OK, 568 open
  — all from `AR_REVIEW.md` header and its task-33/task-182 review notes.
  The "$" vs "دولار" question names the live values from the task-33 note
  (row 447 live "التكلفة ($)", row 510 `unitUsd` "دولار"). No Arabic wording
  was added or changed in this page beyond copying the source strings
  verbatim; tanwin-then-alef (ًا) as in the sources.
- CI route (section 3): finish-line item 9 wording kept verbatim ("One free
  CI route for tests and APK builds is chosen by the owner and runs green
  once"); the GitHub Actions green status is from `OPEN_ITEMS.md` item 7;
  the Postgres CI job state ("built; NOT yet run on GitHub") is from master
  plan section 2.
- Voice (section 4): one single live call, HTTP 200 with audio, gated on
  Google quota recovery — from `OPEN_ITEMS.md` item 8, `FINISH_LINE.md`
  item 10, `V1_ACCEPTANCE.md` B18. No call was run here.
- Decisions (section 5): all from `OPEN_ITEMS.md` ("Needs the owner",
  "Repo hygiene", item 13), `FINISH_LINE.md` items 6 and 8, and master plan
  sections 2, 3 and 7. Status words match master plan section 9.
- Not verified live here: no phone, no Google quota check, no CI run, no
  Neon drive check — all of those are the owner's actions this page lists.
  Nothing in this page claims a tested result.
