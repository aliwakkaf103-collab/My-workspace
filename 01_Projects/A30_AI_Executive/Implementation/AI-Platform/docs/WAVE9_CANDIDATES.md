# Wave 9 candidates: next 8 items for A30 v1, by Monday evening (2026-12-07)

> **Written:** 2026-12-04 ~12:20 (+03) by builder B3, from `FINISH_LINE.md`, `OPEN_ITEMS.md`,
> `V1_ACCEPTANCE.md` and `POST_V1_PLAN.md`. A proposal for the lead and the owner. Nothing starts
> without their pick. Free tier only, no paid resources.
> **Sizes:** XS under 2 h, S half a day, M about a day, L 2+ days (one builder).
> **Risk** is the chance the item slips or breaks something live, not how hard it is.
> **Rule used for ordering:** v1 counts as done when the "Not yet" rows of
> `V1_ACCEPTANCE.md` are proven live or accepted by the owner. So the list puts first what closes
> those rows and what needs the owner's hands, because his phone and his decisions are the
> slowest path. New features come after, or not at all.

| # | Item | Closes | Size | Risk | Needs |
|---|---|---|---|---|---|
| 1 | the owner's phone test, plus merge the Android download fix | C1-C7, finish line 1-2 | S (the owner), XS (merge) | Medium | the owner, a fresh green APK |
| 2 | Collective live-probe pass for Waves 5-8 | finish line 11 (48 ops) | L | Medium | Lead, owner and admin QA accounts |
| 3 | Live-probe the backlog of built-but-uncounted ops | B13, B14, B16, `OPEN_ITEMS` #4, #5 | M | Low | Agent, one owner elevation |
| 4 | the owner decision pack (one message, five answers) | finish line 5, ADR-0002, hygiene | XS (the owner), S (me) | Low | the owner |
| 5 | Run new SQL on real Postgres in CI | prevents a repeat of the `LIKE` and RLS failures | S | Low | None |
| 6 | Verify backups, weekly digest and the single TTS call | D2, D4, B18, finish line 6, 10 | S | Low | the owner for the digest secrets, Google quota |
| 7 | Phone control end to end (M1) | finish line 3 | M | High | the owner's phone |
| 8 | Switch monitors on in prod, staged | M8 follow-through | S | Medium | Lead, the owner's OK on alert noise |

## 1. The owner's phone test, plus merge the Android download fix

- **Why first:** C1-C7 are all "Not yet" and only the owner can close them. `ANDROID_INSTALL.md` and
  `ANDROID_PHONE_TEST.md` are the short path. The longest wait is the owner's time, so start it today.
- **Do:** lead confirms the latest `A30 Android build` run is green and the `A30-debug-apk`
  artifact is inside its 14 days. Merge `fix-android-download-permission` (API 26-28 downloads)
  before he tests, so check 7 in C7 does not fail for a known reason. The owner runs the numbered
  list and sends screenshots of any failure.
- **Size:** S for the owner, XS for the merge. **Risk:** medium. A WebView problem on the real
  Galaxy A30 (WebView 83) may still appear. Robo run 4 on a Pixel 5 is not the same device.
- **Not proven:** that the artifact exists today, and GitHub or onrender access from Syria.

## 2. Collective live-probe pass for Waves 5-8 (48 ops)

- **Why:** finish line 11 needs 48 of 48 PASS on the live build, and "no reinstated op is
  counted live yet". It is the largest block of unproven scope, so it is the main risk to
  the Monday claim.
- **Do:** one batch, one matrix. Use `MATRIX_wave34.md`. Each op gets a PASS, or a named gap.
  Ops that need owner rights go to item 3's elevation. Nothing is shown to the owner until tested.
- **Size:** L. **Risk:** medium. Probes on Neon will expose the same class of bug as the
  `LIKE`-on-jsonb failure (item 5), so budget time for small fixes.
- **Cut line:** if time runs out Monday, report counted-live and unit-only separately.
  Never round up.

## 3. Live-probe the backlog of built-but-uncounted ops

- **Covers:** B13 (`/admin/health` fields), B14 (budget warning, after the lead's
  `budget_warnings.py` Postgres fix), B16 (bulk bar, dismissal cards, admin cards), and the
  `OPEN_ITEMS` #4 list (S14-S17, P25, P26, S13, `POST /admin/invites`, op 10 retry). Also the
  S21 counting decision (#5): unit-only by design, or one cheap low-limit probe.
- **Size:** M. **Risk:** low. The only gate is one owner elevation, and a qa admin account
  for W30.
- **Not coverable:** B15 (needs a model call, off in prod by guardrail) and B17 (needs two
  deploys). Ask the owner to accept those two as out of scope for v1.

## 4. The owner decision pack

One short message with five answers, Arabic, voice-friendly:
1. `AR_REVIEW.md` (594 strings): "$" vs "دولار", chart bar direction, Levantine wording.
   Also the `w8*` MSA placeholders: convert to Levantine, yes or no (`ar-w8-confirm-list.md`).
2. ADR-0002: backfill of existing users' tiers, now or later.
3. The stray zips in `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`: move to `07_Archive/`, yes or no.
4. B15 and B17: accept as out of scope for v1.
5. CI route (finish line 9): keep GitHub Actions on the public repo. It is green, so this is
   probably only a yes.
- **Size:** XS for the owner, S to prepare. **Risk:** low. Finish line 5 stays "no" until he answers.

## 5. Run new SQL on real Postgres in CI

- **Why:** on 2026-12-04 `payload LIKE ?` passed SQLite and failed on Postgres
  (`monitors._notify`), and the dry-run script needed tenant context under RLS. The same bug
  was latent in `budget_warnings.py`. The static guard `test_n_jsonb_like_guard.py` covers
  one pattern only.
- **Do:** the `postgres-rls-integration` job already starts Postgres 16 with the runtime
  role. Add a small test module there that runs the notification dedupe, quiet-hours, budget
  warning and monitor queries against it as `ai_app_user` with a tenant GUC set.
- **Size:** S. **Risk:** low. It adds CI minutes and may find more bugs, which is the point.

## 6. Verify backups, weekly digest and the single TTS call

- **Do:** D2 (a second weekly dump lands and decrypts), D4 (digest mail arrives; the
  workflow is dispatch-only until the owner adds secrets), B18 (one TTS call returns 200 once the
  Google quota recovers), D5 stays a 2026-12-31 check.
- **Size:** S in total, mostly waiting. **Risk:** low. The digest needs the owner to add secrets
  in GitHub; if he does not, mark D4 accepted as unwired.

## 7. Phone control end to end (M1 in `POST_V1_PLAN.md`)

- **Why it is on the list at all:** finish line 3 is part of the eleven. Server side is 15 of
  15 live. The device side is untested, and the server allowlist gap in
  `device_command_policy.py` is documented in `android-phone-control.md`.
- **Do:** close the allowlist gap, pair from Settings, run `device.notify` first (safest),
  then `open_app` and `torch`.
- **Size:** M. **Risk:** high. It depends on the owner's phone, Android 10+ background limits and
  battery savers on a low-RAM Galaxy A30. Do this after item 1 passes, not in parallel.
- **Cut line:** if the phone is not available Monday, report finish line 3 as open.

## 8. Switch monitors on in prod, staged

- **State:** stuck-task, site-down and backup monitors exist, off by default
  (`A30_MONITORS_ENABLED`). Quiet hours, per-type mutes and the relevance panel are built. The
  dry-run mode needs its Postgres run first.
- **Do:** Postgres run of the dry-run, then enable for the owner's tenant only, with one
  monitored URL, watch for a day, then decide. Alert fatigue is the failure mode.
- **Size:** S. **Risk:** medium. Free-tier compute for a watcher, and noise. Easy to turn
  back off by unsetting the flag. Skip for Monday if items 1 to 4 are not done.

## Deliberately not on the list

Kept for after Monday, to protect the date: Google sign-in inside the Android app (M2, hidden
in v1 on purpose), Google OAuth state cookie (needs web and API on one registrable domain),
research with web search (M5), Skill Foundry (M6), multi-agent registry follow-ups (M7),
Telegram (M9), and the security response headers step (`RENDER_HEADERS_STEP.md`, optional,
the owner's dashboard). All are in `POST_V1_PLAN.md` or `OPEN_ITEMS.md` already.

## What I could not check

I read the docs, not the live site, so every "Not yet" status is as of the 2026-12-04 docs and
may already have moved. The sizes are builder estimates, not measurements.

## Review notes (2026-12-05)

Clarity pass by Muse (branch `muse/wave9-candidates-review`). Checked live against
main on 2026-12-05: `AI_STATE.md` (`01_Projects/A30_AI_Executive/AI_STATE.md`),
`docs/V1_ACCEPTANCE.md`, `docs/OPEN_ITEMS.md`, `docs/FINISH_LINE.md`,
`docs/MATRIX_wave34.md`, `docs/AR_REVIEW.md`, `docs/ar-w8-confirm-list.md`,
`docs/android-phone-control.md`, `docs/RENDER_HEADERS_STEP.md`,
`apps/api/app/device_command_policy.py`, `apps/api/app/services/monitors.py`,
`apps/api/app/services/budget_warnings.py`, `tests/integration/test_postgres_new_sql.py`,
`.github/workflows/a30-source-validation.yml`,
`.github/workflows/a30-weekly-digest.yml`, and the GitHub API (main head
`9402a78c`; task-stated base `68c3855` is behind it). No body text above was
changed: facts, numbers and dates stay as written unless a checked source says
otherwise, and each such case names its source below. No Arabic wording was
changed; `apps/web/src/i18n/arCopy.test.ts` was read first (tanwin-then-alef "ًا", never alef-then-tanwin "اً"; `sfStep2` has no "(manifest)").

Status per candidate (done = a checked source confirms it; otherwise still open):

- **1. Owner's phone test + Android download fix — still open.** C1–C7 are still
  "Not yet" (`V1_ACCEPTANCE.md`, 2026-12-04) and the owner's phone check is still
  open (`AI_STATE.md`, 2026-12-05 ~03:30). The merge is still pending: branch
  `fix-android-download-permission` still exists at `99c5199`, no merge commit
  appears in the last 30 main commits, and `V1_ACCEPTANCE.md` C7 still says
  "unmerged". One part has moved since this file was written: a fresh artifact
  does exist — `MATRIX_wave34.md` (2026-12-04 13:58) records APK run 47319994660,
  artifact `A30-debug-apk`, expiring 2026-12-18 10:53 UTC — so the "not proven:
  that the artifact exists today" line is out of date, but the test itself is not.
- **2. Collective live-probe pass, Waves 5–8 (48 ops) — still open.** No collective
  pass exists in `MATRIX_wave34.md` (latest update 2026-12-04 13:58); Wave 5 is
  7 of 13 live-probed and Waves 6–8 (35 ops) are "not assigned"
  (`AI_STATE.md`, 2026-12-05 ~03:30). Note a wording tension for the lead:
  `FINISH_LINE.md` item 11 (2026-12-04) says Waves 5–8 are "built and gated on
  main", while `AI_STATE.md` says Waves 6–8 are not assigned; either way no
  reinstated op is counted live yet, which is what this item needs.
- **3. Backlog of built-but-uncounted ops — still open, partly moved.**
  B13 and B14 are still "Not yet" (`V1_ACCEPTANCE.md`); S14/S15 are still not
  wired and S16/S17, P25 retry, P26 owner paths, S13 owner paths, owner
  `POST /admin/invites` and op 10 retry are still unit-only/owner-only
  (`MATRIX_wave34.md`). Two moves: (a) B16 bulk bar (W27) now has a live PASS in
  the v0.1-rc1 smoke pack, 75 PASS / 0 FAIL (`MATRIX_wave34.md`, 2026-12-04
  13:58, prod `4b6bbc70`) — but P28 dismissal cards and W30 admin cards are
  still SKIP (qa28 is not admin), so B16 as a whole is not done; (b) the S21
  counting decision (`OPEN_ITEMS.md` #5) is still open, though the login route
  now has a live count (`MATRIX_wave34.md`, 2026-12-04: 11 bad logins give 429
  with Retry-After). The `budget_warnings.py` Postgres fix this item depends on
  is confirmed live: `apps/api/app/services/budget_warnings.py` line 49 uses
  `CAST(payload AS TEXT) LIKE ?`, the Postgres-safe form. B15 and B17 still
  need the owner's out-of-scope acceptance (see item 4).
- **4. Owner decision pack — still open.** No evidence the one message was sent
  or any of the five answers given: the owner column in `docs/AR_REVIEW.md` is
  blank on all 599 rows (591 new + 3 changed keys, matching the "594 strings"
  in this file); ADR-0002 is still pending (`MATRIX_wave34.md` findings); the
  stray zips are still "Not done, needs his OK" (`OPEN_ITEMS.md`); B15/B17
  acceptance is still open. Supporting fact only: GitHub Actions green runs
  exist (e.g. 47220015977, 47319994660), but no record was found of the owner
  choosing GitHub Actions as the CI route, so question 5 is still unanswered.
  The `w8*` MSA placeholders (question 1) are still unconfirmed too:
  `docs/ar-w8-confirm-list.md` says "Nothing is applied yet" (49 keys).
- **5. Run new SQL on real Postgres in CI — done.** The work this item proposes
  already exists on main: `tests/integration/test_postgres_new_sql.py`
  (224 lines, dated 2026-12-04) runs notification dedupe (stuck-tasks, site-down
  and backup monitors), the quiet-hours flag, and the budget-warning
  once-per-month check on real PostgreSQL, and its header says it runs in the
  `postgres-rls-integration` CI job when `TEST_POSTGRES_URL` is set. That job
  exists in `.github/workflows/a30-source-validation.yml` (repo root, line 221): Postgres 16
  (`pgvector/pgvector:pg16`), runtime role `ai_app_user`, and it runs
  `unittest discover -s tests/integration`. Caveat: this review verified the
  module and the job wiring live, not a green run of the job itself.
- **6. Backups, weekly digest, single TTS call — still open.** D2 is still "Not
  yet verified end-to-end" (`V1_ACCEPTANCE.md`); no second dump landing was
  found. D4 is still unwired: `.github/workflows/a30-weekly-digest.yml` (repo root) is
  `workflow_dispatch` only, its schedule commented out until the secrets exist.
  B18 is still "Not yet" (Google quota 429). D5 stays a 2026-12-31 check.
- **7. Phone control end to end (M1) — still open, one step done.** The "close
  the allowlist gap" step is done: `apps/api/app/device_command_policy.py`
  (live) lists `device.open_app`, `device.notify` and `device.torch` in
  `COMMAND_ALLOWLIST`, and `docs/android-phone-control.md` says "Server side —
  Closed." What remains is the device side: pairing from Settings and running
  `device.notify`, `open_app` and `torch` on the owner's phone, which is still
  untested (`AI_STATE.md`; `android-phone-control.md`: "NOT tested on a device").
  The cut line in this file still stands.
- **8. Switch monitors on in prod, staged — still open, premise confirmed.**
  The monitors exist and are off by default, as stated: `apps/api/app/services/monitors.py`
  (live, 176 lines) opens "Off unless the worker flag `A30_MONITORS_ENABLED` is
  set", with stuck-task and site-down watchers plus the backup check, quiet-hours
  handling and per-type mutes. The dry-run Postgres run is covered in part by
  the item-5 module above (it exercises `check_stuck_tasks`, `check_sites` and
  `check_backup` on real Postgres). The staged prod enablement itself has not
  happened.

Deliberately-not-on-the-list section: unchanged and still accurate —
M2/M5/M6/M7/M9 remain post-v1 (`POST_V1_PLAN.md`), and the security response
headers step is still not live (`RENDER_HEADERS_STEP.md`: "not set as of
2026-12-04"; `OPEN_ITEMS.md` 2026-12-04 live-proven list agrees).

Open items for the lead: (a) reconcile the `FINISH_LINE.md` "Waves 5–8 built and
gated" line with `AI_STATE.md` "Waves 6–8 not assigned"; (b) confirm a green
run of the `postgres-rls-integration` job now that item 5's module exists;
(c) the owner decision pack (item 4) is the blocker for finish-line item 5,
ADR-0002, B15/B17 and the stray zips — nothing in this review answers it.

Second pass — links and paths only (2026-12-05, task 158, branch `muse/links-wave9`).
Checked live against main at `3211453d` ("MUSE_TASKS: batch 7 (179-228)"; parent
`2648f4ec`). Every path below was fetched raw (HTTP 200) or listed with
`git ls-tree -r HEAD` on a shallow clone of main at that HEAD. Paths are resolved
against this doc's own location (`.../Implementation/AI-Platform/docs/`) unless
stated otherwise.

Fixes in this pass: item 4 question 3 now names the full repo-relative folder
path (the short form resolved from neither the repo root nor this doc's
location); the two workflow paths in the notes above now say "(repo root)".

- Body bare filenames, all exist in `docs/`: `FINISH_LINE.md`, `OPEN_ITEMS.md`,
  `V1_ACCEPTANCE.md`, `POST_V1_PLAN.md`, `ANDROID_INSTALL.md`,
  `ANDROID_PHONE_TEST.md`, `MATRIX_wave34.md`, `AR_REVIEW.md`,
  `ar-w8-confirm-list.md`, `android-phone-control.md`, `RENDER_HEADERS_STEP.md`.
- Bare module filenames in the body are filenames, not paths, and each exists at
  its full platform-relative path: `budget_warnings.py` at
  `apps/api/app/services/budget_warnings.py`, `device_command_policy.py` at
  `apps/api/app/device_command_policy.py`, `test_n_jsonb_like_guard.py` at
  `tests/unit/test_n_jsonb_like_guard.py`, `test_postgres_new_sql.py` at
  `tests/integration/test_postgres_new_sql.py`, `monitors.py` at
  `apps/api/app/services/monitors.py`.
- Workflows are at the repo root, not under `Implementation/AI-Platform/`:
  `.github/workflows/a30-source-validation.yml` (the `postgres-rls-integration`
  job is at line 221; Postgres 16 `pgvector/pgvector:pg16`, runtime role
  `ai_app_user`) and `.github/workflows/a30-weekly-digest.yml`
  (`workflow_dispatch` only, schedule commented out).
- `07_Archive/` exists at the repo root (`07_Archive/README.md` and
  `07_Archive/A30_AI_Executive/...`); there is no `07_Archive/` under
  `Implementation/AI-Platform/`.
- Branch `fix-android-download-permission` exists (tree page 200).
- `AI_STATE.md` is at `01_Projects/A30_AI_Executive/AI_STATE.md`, as the notes
  above already state.

Open / cannot decide from the repo tree alone:

- (a) Item 4, question 3 ("the stray zips"): no `*.zip` file exists anywhere in
  the tree at HEAD `3211453d` (`git ls-tree -r HEAD` matches zero `.zip`
  paths), so the premise cannot be confirmed from the repo; the folder named in
  the question is fixed above to its full repo-relative path. Whether zips exist
  outside the repo (local disk, a release asset) is for the owner/lead.
- (b) The `A30-debug-apk` artifact and the `A30 Android build` run are GitHub
  Actions artifacts/runs, not repo paths — not verifiable from the tree.
- (c) `monitors._notify` is a code symbol, not a path; not checked as a path.
