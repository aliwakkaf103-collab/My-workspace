# Ownership: M02 Google sign-in inside the Android app

Branch `muse/p16-bp-m02-ownership`. Base `94e6466` on `main`.
Source: `docs/blueprint/04-sections/M02-google-signin-android/HANDOFF.md`
("Files it owns", "Files it must not touch", "Data it owns" headings),
`docs/POST_V1_PLAN.md` M2, and `docs/blueprint/09-ownership/README.md`.
Every path below was checked against the repo tree at base `94e6466`
(GitHub API, recursive tree, not truncated, 2078 entries); every cited
function was read in the base file. Nothing was run. No test result is
claimed here.

## Scope

M02 makes the Google button finish a login inside the Android app:
a custom tab for the Google page, a deep link back into the app, and the
session handed to the WebView (`docs/POST_V1_PLAN.md` M2, 3 to 5 days).
Today the Google page opens in the system browser, because Google blocks
sign-in in embedded WebViews. The server's browser-challenge guarantee
stands: only the browser that started the sign-in can finish it.

Out of scope: Gmail integration OAuth (scope `gmail.send`, a separate
flow, `docs/dev/services/google_signin.md`); changing scopes (the
sign-in requests `openid email profile` only, `SCOPES`,
`apps/api/app/services/google_signin.py:26`); replacing email/password
or email-code login.

## Files it owns

Verified to exist at base `94e6466`:

| File | What M02 does there |
|---|---|
| `apps/android/app/src/main/java/com/a30/executive/WebPolicy.kt` | Wire `WebPolicy.isExternalAuth` (base line 22) so the Google host goes to the custom tab; `WebPolicy.redactUrl` (line 48) keeps ticket/nonce out of logs; `WebPolicy.googleReturnUrl` maps the deep link back to the site |
| `apps/android/app/src/main/java/com/a30/executive/WebHost.kt` | `WebHost.shouldOverrideUrlLoading` (base lines 141-145) today sends every non-in-app URL to `cb.openExternal`; route Google auth URLs to the custom tab instead |
| `apps/android/app/src/main/java/com/a30/executive/MainActivity.kt` | Deep-link handling only: `onNewIntent` (base lines 173-177) and the `googleReturnUrl` call (line 126). The mic-permission code in the same file belongs to M04 (see Overlaps) |
| `apps/android/app/src/main/java/com/a30/executive/oauth/` | The custom-tab / OAuth helper package; at base it holds one file, `OAuthCustomTabHelper.kt` (`launchAuthorizationUrl`, `ANDROID_REDIRECT_URI`) |
| `apps/android/app/src/main/AndroidManifest.xml` | The intent filter for the sign-in return (base lines 47-53: scheme `a30app`, host `auth`, path `/google`) |
| `apps/android/app/src/test/java/com/a30/executive/WebPolicyTest.kt` | `googleAuthIsExternal` (base lines 27-29), `googleReturnLinkMapsToSite` / `googleReturnLinkRejectsAnythingElse` (lines 46-51), `lookAlikeGoogleHostsAreNotAuth` (lines 60-62) |
| `apps/web/src/screens/AuthScreen.tsx` | `startGoogle` (base line 101) and the `/auth/google/exchange` call (line 92) |
| `apps/web/src/screens/googleNonce.ts` | The browser half of the nonce binding: nonce in `localStorage`, only its SHA-256 challenge goes to the API |
| `tests/unit/test_google_signin.py`, `tests/unit/test_google_signin_nonce.py` | The two Python test files for the sign-in flow; keep them green |

## Files it must not touch

Verified to exist at base `94e6466`:

- `apps/api/app/services/google_signin.py` — verification rules
  (audience, `email_verified` check at `verify_id_token`, base line 157,
  expiry) unless a test proves a bug. Scopes stay `openid email profile`
  (`SCOPES`, line 26); state tokens expire after 600 s
  (`STATE_TTL_SECONDS`, line 25).
- `apps/api/app/security.py` and `apps/api/app/session_hint_mw.py` —
  security, session hints and cookie settings.
- Phone-control code (M01): anything under
  `apps/android/app/src/main/java/com/a30/executive/phonecontrol/`
  and `.../services/` — and voice code (M04):
  `apps/api/app/services/voice.py` and the mic-permission code in
  `MainActivity.kt`.
- `apps/api/app/main.py` — except a registration line the lead asks for.
  Note: at base `94e6466` the Google routes are not in `main.py` at all
  (it is 444 lines); they are registered in `apps/api/app/auth_api.py`
  (lines 84-87) and the ticket store is `_google_ticket_key`
  (`auth_api.py:472`). The section HANDOFF's `main.py:910` citation is
  stale at this base; the code wins (see Review notes).

## Data it owns

No tables. M02 owns the nonce lifetime on the client and the ticket
handoff path. The ticket store lives server side (`_google_ticket_key`,
`apps/api/app/auth_api.py:472`, ticket minted at line 537, 2-minute
expiry at line 555), unchanged by M02. The four server routes, registered
in `apps/api/app/auth_api.py:84-87`:

| Route | Role |
|---|---|
| `GET /api/v1/auth/google/start?cn=<64 hex>` | returns `{authorization_url}`; `cn` is the SHA-256 hex of a secret nonce the client keeps |
| `GET /api/v1/auth/google/callback` | Google redirect target; signs in or up, then hands off with a one-time ticket |
| `POST /api/v1/auth/google/callback` | finish step used by the web flow |
| `POST /api/v1/auth/google/exchange` | body `{ticket, nonce}`; trades the ticket for a session; the nonce must hash to the challenge in the state |

The app deep-link URI the callback hands the ticket to is
`a30app://auth/google` (`auth_api.py:516`; manifest intent filter,
base lines 47-53). The section HANDOFF lists this URI as a new contract
to define; at this base it already exists in code, so the builder
verifies it end to end rather than inventing a new one, and records any
mismatch in the cover note.

## Shared files: nobody owns them, the lead reviews

All four verified to exist at base `94e6466`. M02 does not own any of
them; a change to one is a separate small patch, sent on its own, with
the lead's approval, and never bundled inside a feature patch:

| Shared file | Why M02 may need it | How to deliver a change |
|---|---|---|
| `apps/api/app/main.py` | App wiring / route registration (the Google routes themselves live in `apps/api/app/auth_api.py` at this base; `main.py` is 444 lines) | One small patch, registration lines only, lead-approved; state in the cover note that the routes live in `auth_api.py` |
| `apps/web/src/i18n/translations.ts` | Any new user-visible sign-in string (button label, error text) needs its translation entries | One small patch, strings only, no logic; name the keys in the cover note |
| `openapi.yaml` | The Google routes are in the spec (`/api/v1/auth/google/callback` line 1213, `/api/v1/auth/google/exchange` line 1279); a route or shape change must update the spec | One small patch, spec only, matching the code change it documents |
| `apps/web/src/styles/global.css` | Any styling for the sign-in screen or its error state | One small patch, styles only; keep the emulator WebView (Chrome 83) limits in mind — no newer web features |

General rule for shared files: one file, one small patch, one purpose;
the patch states which milestone it serves and waits for the lead.
If a shared-file change is needed mid-milestone, the builder stops that
part, sends the small patch first, and continues only after the lead
applies it.

## Overlaps that need a decision before two builders start

1. `MainActivity.kt`: M02 owns its deep-link handling (base lines 126,
   173-177) and M04 owns its mic-permission code (base lines 105,
   236-242). Same file, different parts. Rule: each patch changes only
   its own block, and the second patch to land rebases. Not verified:
   whether the two blocks sit close enough to conflict textually.
2. `WebPolicy.kt`, `WebHost.kt`, `oauth/`: M02 only. M01 and M04 list
   them as forbidden.
3. `apps/api/app/auth_api.py`: M02 must not touch it — the Google routes
   and ticket store live there, owned by the lead. If M02 needs a route
   change, that is a lead decision, delivered as a separate small patch
   like any shared file.

## Rule when a file is not on this page

If a builder needs a file that no section lists, they stop and ask the
lead through the parent. They do not edit it and note it afterwards.

## Env names (names only)

`GOOGLE_SIGNIN_CLIENT_ID`, `GOOGLE_SIGNIN_CLIENT_SECRET`,
`GOOGLE_SIGNIN_REDIRECT_URI`, `OAUTH_ALLOWED_REDIRECT_URIS`,
`PUBLIC_APP_URL`, `A30_WEB_URL`. All listed in
`docs/dev/ENV_VARS_REFERENCE.md`. A new redirect URI for the app must
be registered by the owner in the Google console; that is owner work,
not code. No secret values are in this page.

## Review notes (2026-12-07)

- The same ownership is already covered in substance in
  `docs/blueprint/09-ownership/README.md` (M01-M06 combined map, base
  `2b65507a`): its section 1 row for M02, its shared-file rules for
  `main.py` and `security.py`, and its overlap rule 4
  (`WebPolicy.kt`, `WebHost.kt`, `oauth/`: M02 only) say the same thing
  this page says. This page is the per-milestone expansion of that row,
  built from the section HANDOFF, not a new decision. If the two pages
  disagree, the section HANDOFF
  (`docs/blueprint/04-sections/M02-google-signin-android/HANDOFF.md`)
  wins and the disagreement goes in the cover note.
- Line numbers in the section HANDOFF have drifted at this base: it
  cites `WebPolicy.isExternalAuth` at `WebPolicy.kt:20` (base line 22),
  `WebHost.shouldOverrideUrlLoading` at `WebHost.kt:140-145` (base
  lines 141-145), and the ticket store at `main.py:910` (at base the
  store is `_google_ticket_key` in `apps/api/app/auth_api.py:472` and
  `main.py` is 444 lines, with the routes registered in
  `auth_api.py:84-87`). This page uses the base-verified locations;
  the code wins.
- The deep-link URI the HANDOFF calls a new contract to define
  (`a30app://auth/google`) already exists at this base
  (`auth_api.py:516`, manifest lines 47-53, `MainActivity.kt:126,173-177`).
  Open: confirm end to end that the callback hands the ticket to that
  URI and the app passes ticket plus nonce into the WebView without
  writing them to logs, and record the result as evidence (emulator /
  owner's phone, tagged separately).
- Adding AppAuth-Android or AndroidX browser is a dependency change
  that needs the lead's approval first (`docs/POST_V1_PLAN.md` M2).
  The builder never merges and never deploys. Free tier only.

## Not verified

- No tests were run and no live probe was done for this page; tests are
  read and listed, not run. Claims here are code-only at base `94e6466`.
- Whether the `MainActivity.kt` deep-link and mic-permission blocks sit
  close enough to conflict textually was not checked.
- The combined README's base (`2b65507a`) predates this page's base
  (`94e6466`); its M02 row was not re-diffed file by file against this
  base beyond the paths listed above.
