# Backlog B111-B140 (proposed batch, 2026-12-05)

The master list B001-B110 lives with the lead. This file carries the next proposed batch, grounded in findings from the 2026-12-05 audit pass (B029, B048, B052, B053, B057, B060-B063, B065, B069, B070, B087, B090). The lead reviews, renumbers if needed, and merges items into the master list.

Standing rule (owner's standing order): the backlog keeps 100 or more open items at all times. When a lane runs low, add real tasks instead of idling. Every item needs a lane, an acceptance check, and a risk note.

## Tests and CI (lead)

- [ ] B111 Coverage tooling: add `@vitest/coverage-v8` to apps/web and `pytest-cov` to the API test env, add `coverage` scripts, and wire a CI step that uploads the summary as an artifact.
  - Acceptance: CI run posts a coverage summary artifact for web and API; no gate threshold at first (informational only).
  - Risk: new dev dependencies and extra CI minutes on the free tier.
  - Evidence: B090 found no coverage provider installed (`node_modules/@vitest` has only mocker + spy; no `pytest-cov`). Baseline: web 124 files / 571 tests, API 1947 tests collected. Implementation notes: `docs/COVERAGE_CI.md`.
- [ ] B112 Live cookie-flags assertion: CI job logs in with the QA secrets and asserts `Secure`, `HttpOnly`, and `SameSite` on `ai_access_token`, `ai_refresh_token`, and `ai_csrf_token`.
  - Acceptance: pytest or curl-based CI step fails if any attribute regresses; runs against the deployed API.
  - Risk: uses `A30_QA_EMAIL`/`A30_QA_PASSWORD` repo secrets; must not print tokens.
  - Evidence: B063 verified the code path (`_set_auth_cookies`, `effective_cookie_secure`) but no live `Set-Cookie` has ever been asserted.
- [ ] B113 Declare `SUPPORT_EMAIL` and `SUPPORT_WHATSAPP` in `render.yaml` and add a CI check that `GET /api/v1/support-contact` returns non-null values for a QA session.
  - Acceptance: render.yaml lists both keys; CI check passes against the deployed API.
  - Risk: values are visible in the Render dashboard; acceptable because the endpoint exists to show them to signed-in users.
  - Evidence: `render.yaml` has no support keys today, so `support_api.py` returns `{"email": null, "whatsapp": null}` and the Help and Support screen has nothing to show.
- [ ] B114 Deflake the emulator smoke workflow: fix the top offenders from the B087 flaky-test audit (failing runs 47441323642, 47433352507, 47432286688).
  - Acceptance: three consecutive green emulator smoke runs on main.
  - Risk: emulator CI time cost; fixes may mask a real race, so each fix needs a root-cause note.
- [ ] B115 Drift check for `docs/API_ENDPOINTS.generated.md`: CI runs `scripts/gen_api_reference.py` and fails when the committed file is stale, mirroring `scripts/check_env_drift.py`.
  - Acceptance: CI fails on a deliberately stale generated file in a test PR.
  - Risk: false positives from unstable ordering; pin the generator's sort order first.
- [ ] B116 Error-copy contract test: every error code the API emits (envelope `error.code`, e.g. `VALIDATION_ERROR`, `NOT_FOUND`) has an Arabic string in `ERROR_COPY_BY_CODE` (`apps/web/src/api/errorCopy.ts`).
  - Acceptance: vitest enumerates the API-side code list and fails on a missing AR copy.
  - Risk: couples a web test to the API code list; keep the list in one shared constant.

## UI (Front 2)

- [ ] B117 Decide: keep drafts at logout (live behaviour) or purge them: logout and session expiry KEEP the user's drafts by design (`apps/web/src/drafts.ts:4-6`), so the same user finds the text again on the next sign-in. Drafts are scoped per user id, so another account on the same browser never sees them; the wipe happens on account switch (`setDraftScope` -> `purgeOtherUsers`, `apps/web/src/drafts.ts:13-36`, wired at sign-in in `apps/web/src/App.tsx:402`). `purgeDrafts(false)` is the explicit wipe (e.g. logout from all devices, `apps/web/src/drafts.ts:63-65`), not the plain-logout path: `handleLogout` (`apps/web/src/App.tsx:346-357`) only clears the scope (`setDraftScope("")`) and never calls `purgeDrafts`. The only production `purgeDrafts` call is `purgeDrafts(true)` at startup (`App.tsx:27`), which drops legacy unscoped keys only.
  - Acceptance: the owner decides keep vs purge; if purge wins, the logout flow calls `purgeDrafts(false)` and a vitest covers the wiring; if keep wins, this item closes as decided with the behaviour documented (already covered by `apps/web/src/drafts.test.ts:102-145`).
  - Risk: if kept, an unsent draft stays in this browser's localStorage until the same user returns or another account signs in (which wipes it); if purged, a user loses an unsent draft at logout.
  - Evidence: corrected 2026-12-05 from live code at 39aaf91 (task 345); supersedes the earlier inverted wording, which claimed `drafts.ts` documents a logout purge and that draft text survives logout on shared devices.
- [ ] B118 Move the `WakingHint` AR/EN strings into `translations.ts`: the component keeps a local dict (`apps/web/src/components/WakingHint.tsx`), outside the single i18n review surface.
  - Acceptance: strings live in `translations.ts`; the waking-hint tests pass unchanged.
  - Risk: key naming collision; trivial.
  - Evidence: B048.
- [ ] B119 Help and Support screen: hide contact rows that come back null from `/api/v1/support-contact` (until B113 lands, both are null in prod).
  - Acceptance: with null values the screen shows the fallback copy only, no empty rows; emulator screenshot in the PR.
  - Risk: none visible; copy already exists.
- [ ] B120 Verify `role="status"` announcements fire in the Chrome 83 WebView (typing indicator, waking hint) with TalkBack on the emulator.
  - Acceptance: emulator evidence (capture or log) that both announcements fire.
  - Risk: emulator flakiness; mark evidence tag `emulator`.
  - Evidence: B029 and B048 passed by code read only.
- [ ] B121 Session-expiry redirect preserves the deep link: `notifySessionExpired` (`apps/web/src/api/sessionExpiry.ts`) should return the user to the screen they were on after re-login.
  - Acceptance: unit test for the return-to parameter; manual emulator pass.
  - Risk: redirect-loop edge cases; keep the allowlist of return paths strict.
- [ ] B122 Update-modal AR copy check: review the `swUpdateReady` strings and the update modal flow wording in AR against the glossary.
  - Acceptance: wording matches `GLOSSARY_AR_EN.md`; strings-only patch if off.
  - Risk: none; strings only.

## Performance (Front 4)

- [ ] B123 Deduplicate the doubled `vary: Accept-Encoding` response header on the static web host (Render plus Cloudflare each append it).
  - Acceptance: one `vary: Accept-Encoding` header on HTML and asset responses.
  - Risk: host config change; needs the lead to deploy.
- [ ] B124 Wire `scripts/coldstart_probe.py` into a weekly CI run and record p50/p95 in `docs/PERF_COST.md`.
  - Acceptance: scheduled workflow runs and the doc table updates.
  - Risk: CI minutes on the free tier; weekly cadence only.
- [ ] B125 Run `scripts/error_budget_report.py` monthly and commit the summary into `docs/PERF_COST.md`.
  - Acceptance: one committed report per month.
  - Risk: low; reporting only.
- [ ] B126 Audit whether the Arabic i18n chunk (`_virtual_i18n-ar-*.js`) downloads in English sessions; lazy-load it only when `lang=ar`.
  - Acceptance: an English session's network log shows no AR chunk; sizes recorded in `PERF_BUDGET.md`.
  - Risk: bundle-splitting regression; keep the change behind a test.
- [ ] B127 Measure the conversations-list response size for a 30-row page and record it in `PERF_BUDGET.md` (pairs with B005/B035 list work).
  - Acceptance: byte numbers for empty, 10-row, and 30-row accounts in the doc.
  - Risk: none; measurement only.
- [ ] B128 Verify the service-worker update flow end to end on the Chrome 83 emulator: new version detected, `swUpdateReady` modal shown, reload lands on the new build.
  - Acceptance: emulator evidence tagged `emulator` in the PR.
  - Risk: SW behavior on old WebView is flaky; budget retries.

## Security (Front 1)

- [ ] B129 Decide the owner first name hardcoded in the API system prompt (`apps/api/app/main.py` around lines 3017, 3209, 3234): scrub to "the owner" or keep.
  - Acceptance: owner decision recorded in the PR; strings patch if scrubbed.
  - Risk: changes the assistant persona wording; user-visible.
- [ ] B130 `chat-samples/*.html` contain real third-party contact details: scrub them or move the samples out of the public repo.
  - Acceptance: no real third-party PII in the public repo; history note recorded.
  - Risk: sample conversations lose fidelity; scrub keeps more value than deletion.
- [ ] B131 Plan a bounded B054 run: verify login rate limiting against a staging slot, or agree a fixed attempt budget on prod with the QA account, before anyone probes.
  - Acceptance: written plan plus one executed run showing 429s kick in; no lockout of real users.
  - Risk: unbounded probing locks accounts; that is why the plan comes first.
- [ ] B132 Audit which POST endpoints honor the `Idempotency-Key` header (the CORS allowlist already advertises it) and document the behavior per endpoint.
  - Acceptance: doc section plus a test that a repeated message send with the same key does not duplicate.
  - Risk: finding gaps may require endpoint work; report first.
- [ ] B133 Verify session revocation reaches the Bearer fallback: tokens copied to localStorage (`apps/web/src/api/client.ts`) must stop working after the session is revoked server-side.
  - Acceptance: test or documented behavior for revoked refresh tokens on the Bearer path.
  - Risk: a gap here needs token versioning; report before building.
- [ ] B134 Confirm only the public PostHog project key ships in the web bundle and no personal API key exists anywhere in the repo (`POSTHOG_PROJECT_TOKEN` warning in `app/analytics.py` is the server side).
  - Acceptance: grep evidence in the PR; no findings, or a scrub patch.
  - Risk: low; audit only.

## Docs (Front 3)

- [ ] B135 After B113 lands, update the support-contact doc (`docs/` B100 deliverable) with the render.yaml keys and a screenshot of the Help and Support screen showing both contacts.
  - Acceptance: doc updated with `live` evidence tag.
  - Risk: depends on B113; order the work.
- [ ] B136 Add a regeneration header note to `docs/API_REFERENCE.md`: the command (`python scripts/gen_api_reference.py`) and the freshness date convention already used for the 175-path route list (as of 2026-12-05).
  - Acceptance: header lines added; `check_api_reference.py` still passes.
  - Risk: trivial.
- [ ] B137 Play Console data-safety sync checklist: before each APK upload, walk `DATA_SAFETY.md` and `DATA_SAFETY_AR.md` against the Play form answers and log the check.
  - Acceptance: checklist section in the release runbook; one logged pass.
  - Risk: low; process only.
- [ ] B138 Runbook symptom entry: "Help and Support screen shows no contact" maps to unset `SUPPORT_EMAIL`/`SUPPORT_WHATSAPP` (null fields from the endpoint).
  - Acceptance: entry in `OPERATIONS_RUNBOOK.md`; docs test passes.
  - Risk: trivial.
- [ ] B139 Glossary additions: add the waking-hint and typing-indicator terms (AR/EN) to `GLOSSARY_AR_EN.md`, matching the merged strings.
  - Acceptance: entries added; docs test passes.
  - Risk: trivial.
- [ ] B140 Backlog grooming cadence: monthly pass over the oldest open items to re-verify they still apply, with the outcome logged in this file; keeps the 100-plus open-items rule honest.
  - Acceptance: one logged grooming pass per month.
  - Risk: low; process only.

## Review notes (2026-12-05)

Scope of this review: wording and consistency only. Item order unchanged
(B111-B140, 30 items, 6 per lane, verified present and in order). Neither
reviewed file contains Arabic wording (0 Arabic characters; no "اً", no
"(manifest)"), so the arCopy.test.ts rules (tanwin-then-alef ًا; sfStep2 has no
"(manifest)") required no change. Files checked live against main on
2026-12-05; each note names its checked source. Anything not listed as
verified below is left as written because it could not be checked from a
doc/code fetch alone (CI history, runtime behaviour, emulator evidence);
the lead verifies at implementation time.

- B111 — verified: `docs/COVERAGE_CI.md` (live) confirms the B090 finding
  (no coverage tooling installed) and the baseline (web 124 files / 571
  tests; API 1947 tests collected).
- B112 — verified in part: `apps/api/app/main.py:501-502` defines
  `_set_auth_cookies` using `effective_cookie_secure`, and the
  `ai_access_token` / `ai_refresh_token` / `ai_csrf_token` names are present.
  Whether a live `Set-Cookie` has ever been asserted could not be checked
  here; left as written.
- B113 — verified: `render.yaml` (live) declares no `SUPPORT_` keys, and
  `apps/api/app/support_api.py` returns `None` for both `email` and
  `whatsapp` when unset.
- B115 — correction: the risk note says "pin the generator's sort order
  first", but `scripts/gen_api_reference.py` (live) already sorts paths
  (line 24) and groups (line 40). The sort-order prerequisite is already
  met on live main; lead to confirm the risk note can be dropped.
- B116 — verified in part: `ERROR_COPY_BY_CODE` exists in
  `apps/web/src/api/errorCopy.ts:14`. Full coverage of every API error code
  was not checked here.
- B117 — CORRECTED (task 345, 2026-12-05, checked at base 39aaf91): the
  item text above is now rewritten as a decision, replacing the inverted
  wording. Verified live at 39aaf91: `apps/web/src/drafts.ts:4-6` states
  logout and session expiry KEEP drafts so the same user finds the text
  again on the next sign-in, and a different account signing in wipes the
  previous account's drafts; `setDraftScope` (`drafts.ts:13-26`) wipes on
  account switch via `purgeOtherUsers` (`drafts.ts:28-36`), wired at
  sign-in in `apps/web/src/App.tsx:402`. `handleLogout` (`App.tsx:346-357`)
  only clears the scope (`setDraftScope("")`, with the comment "B117:
  drafts stay (scoped to this user) so they are back after the next
  sign-in") and never calls `purgeDrafts`; `purgeDrafts(false)` is the
  explicit wipe ("e.g. logout from all devices", `drafts.ts:63-65`). A
  repo-wide sweep of `apps/web/src` (226 files at 39aaf91) found the only
  production `purgeDrafts` call is `purgeDrafts(true)` at startup
  (`App.tsx:27`, legacy unscoped keys only); no production caller of
  `purgeDrafts(false)` exists. The behaviour is already covered by
  `apps/web/src/drafts.test.ts:102-145` ("B117: drafts survive logout and
  session expiry"). Open: the owner decision (keep vs purge) — see the
  item's acceptance line.
- B118 — verified: `apps/web/src/components/WakingHint.tsx` keeps a local
  `WAKING_HINT_COPY` dict (line 7) and never references `translations`.
- B121 — verified in part: `notifySessionExpired` exists in
  `apps/web/src/api/sessionExpiry.ts:6` and only dispatches the
  session-expired event; the file's own comment says the app returns to the
  login screen. The return-to-after-re-login behaviour is a proposed
  enhancement, as written. Related observation (not a doc change):
  `SESSION_EXPIRED_COPY` in the same file also holds AR/EN strings outside
  `translations.ts`, the same pattern B118 fixes for `WakingHint`.
- B122 — verified in part: `swUpdateReady` keys exist in
  `apps/web/src/i18n/translations.ts`.
- B129 — partially verified, line numbers approximate:
  `apps/api/app/main.py` has 5748 lines on live main; system-prompt markers
  appear near lines 3017 and 3209 but not near 3234 (within +/-5 lines).
  Treat the line numbers as approximate; verify at implementation time. The
  owner name is deliberately not reproduced here.
- B130 — NOT verified: the claim that `chat-samples/*.html` contain real
  third-party contact details could not be checked (GitHub API
  unauthenticated rate limit; no exact file paths in the item). Left as
  written; implementation must verify before any scrub, and must not
  reproduce contact details in the patch.
- B132 — verified: `Idempotency-Key` is in the CORS `allow_headers` list
  (`apps/api/app/main.py`, around line 269) and two endpoints accept it
  (around lines 2043, 2366).
- B133 — verified: `apps/web/src/api/client.ts` stores tokens in
  `localStorage` (lines 31-33) with a comment noting the trade-off.
- B134 — verified in part: `apps/api/app/analytics.py:52` logs the
  `POSTHOG_PROJECT_TOKEN is not configured` warning, as stated for the
  server side. The web-bundle half (only the public key ships) was not
  checked here.
- B135 — wording: "the support-contact doc (`docs/` B100 deliverable)"
  names no file; B100 is a master-list item not in this file. Lead to name
  the file.
- B136 — verified in part: `docs/API_REFERENCE.md` mentions the 175-path
  route list, and `scripts/check_api_reference.py` exists.
- B114, B119, B120, B123-B128, B131, B137-B140 — not independently
  verifiable from doc/code fetches (CI run history, emulator evidence,
  runtime behaviour, Play Console answers); left as written.
- Cross-references: the B113 -> B119 -> B135 -> B138 chain is consistent
  (nulls until B113 lands; doc update after B113; runbook entry for the
  null case). The header cites audit findings B052, B053, B057, B060-B062,
  B065, B069, B070 that no item in B111-B140 ties to by number (only B029,
  B048, B063, B087, B090 appear in item evidence notes) — lead to confirm
  those are covered elsewhere or intentionally deferred. B127's "pairs with
  B005/B035" refers to master-list items not in this file; not verified.

- Numbers-and-dates second pass (task 163, 2026-12-05):
  - Item counts verified: 30 items total, B111-B140 complete with no gaps,
    6 per lane (Tests and CI B111-B116, UI B117-B122, Performance B123-B128,
    Security B129-B134, Docs B135-B140).
  - B111 baseline verified against `docs/COVERAGE_CI.md` (live main):
    web 124 files / 571 tests, API 1947 tests collected, dated 2026-12-05.
    Conflict in the source doc, not changed here: the per-directory file
    split in COVERAGE_CI.md adds to 123
    (41+22+20+11+9+7+5+3+2+1+1+1), one short of the 124 headline; lead to
    reconcile in COVERAGE_CI.md.
  - B136: the 175-path figure now carries its as-of date (2026-12-05, per
    `docs/API_REFERENCE.md` line 22). Live `openapi.yaml` on main now lists
    176 top-level paths, so the 175 figure is dated, not current; the
    freshness-date convention in B136 is the right fix for exactly this
    drift.
  - Dates: the only date in the file is 2026-12-05 (header and review
    notes); consistent, no stale date found.
  - Unverified, left as written: B114 run IDs (47441323642, 47433352507,
    47432286688) need CI history, and the open-item count behind the
    "100 or more open items" rule needs the master list B001-B110, which
    is not in this repo. `docs/BOARD.md` (live) confirms the 100-plus rule
    applies to the B-series backlog, not the board's 100 tracks.
  - B127 (30-row / 10-row / empty), B124 (weekly), B125 (monthly), B140
    (monthly) and B114 ("three consecutive green runs") state proposed
    measurements or cadences, not claims; nothing to verify.
