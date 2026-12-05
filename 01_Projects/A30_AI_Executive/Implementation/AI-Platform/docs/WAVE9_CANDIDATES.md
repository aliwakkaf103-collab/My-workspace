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
3. The stray zips in `Implementation/AI-Platform/`: move to `07_Archive/`, yes or no.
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
