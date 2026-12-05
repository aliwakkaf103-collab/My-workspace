# M02 Handoff: Google sign-in inside the Android app

Source: `docs/POST_V1_PLAN.md` M2 (3 to 5 days). Today the Google page opens in the system browser, because Google blocks sign-in in embedded WebViews (comment on `WebPolicy.isExternalAuth`, `apps/android/app/src/main/java/com/a30/executive/WebPolicy.kt:20`).

## Scope

- Make the Google button finish a login inside the app: custom tab for the Google page, deep link back into the app, session handed to the WebView.
- Wire `WebPolicy.isExternalAuth`, which is tested (`WebPolicyTest.kt:28`) but has no production caller; `WebHost.shouldOverrideUrlLoading` today sends every non-in-app URL to `cb.openExternal` (`WebHost.kt:140-145`).
- Keep the server's browser-challenge guarantee: only the browser that started the sign-in can finish it.

## Out of scope

- Gmail integration OAuth (scope `gmail.send`); it is a separate flow (`docs/dev/services/google_signin.md`).
- Changing scopes: the sign-in requests `openid email profile` only (`SCOPES`, `apps/api/app/services/google_signin.py:26`).
- Replacing email and password or email-code login.

## Interface contracts

Shared envelope, auth, roles and error codes: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [data-models](../../03-contracts/data-models.md), [events-and-queue](../../03-contracts/events-and-queue.md), [env-names](../../03-contracts/env-names.md), [error-codes](../../03-contracts/error-codes.md).

Existing server routes, `apps/api/app/main.py`:

| Route | Role |
|---|---|
| `GET /api/v1/auth/google/start?cn=<64 hex>` | returns `{authorization_url}`; `cn` is the SHA-256 hex of a secret nonce the client keeps (`is_valid_challenge`). |
| `GET /api/v1/auth/google/callback` | Google redirect target; signs in or up, then hands off to the web app with a one-time ticket. |
| `POST /api/v1/auth/google/exchange` | body `{ticket, nonce}`; trades the ticket for a session. The nonce must hash to the challenge in the state. |
| `POST /api/v1/auth/google/callback` | finish step used by the web flow. |

State tokens expire after 600 s (`STATE_TTL_SECONDS`). Web side: `apps/web/src/screens/AuthScreen.tsx` (`startGoogle`, `/auth/google/exchange` call at line 92) and `apps/web/src/screens/googleNonce.ts`.

New contract to define in M02 (does not exist yet): the app deep link URI the callback hands the ticket to, and how the app passes ticket plus nonce back into the WebView without writing them to logs. Propose it in the first patch as a docs change, then implement.

## Data it owns

No tables. It owns the nonce lifetime on the client and the ticket handoff path. The ticket store lives server side (`_google_ticket_key`, `main.py:910`), unchanged.

## Env names (names only)

`GOOGLE_SIGNIN_CLIENT_ID`, `GOOGLE_SIGNIN_CLIENT_SECRET`, `GOOGLE_SIGNIN_REDIRECT_URI`, `OAUTH_ALLOWED_REDIRECT_URIS`, `PUBLIC_APP_URL`, `A30_WEB_URL`. All listed in `docs/dev/ENV_VARS_REFERENCE.md`. A new redirect URI for the app must be registered by the owner in the Google console; that is owner work, not code.

## Files it owns

- `apps/android/app/src/main/java/com/a30/executive/WebPolicy.kt`, `WebHost.kt`, `MainActivity.kt` (deep link handling), `.../oauth/`
- `apps/android/app/src/main/AndroidManifest.xml` (intent filter)
- `apps/android/app/src/test/java/com/a30/executive/WebPolicyTest.kt`
- Web: `apps/web/src/screens/AuthScreen.tsx`, `apps/web/src/screens/googleNonce.ts`
- `tests/unit/test_google_signin.py`, `tests/unit/test_google_signin_nonce.py`

## Files it must not touch

- `apps/api/app/services/google_signin.py` verification rules (audience, email_verified, expiry) unless a test proves a bug.
- `apps/api/app/security.py`, `session_hint_mw.py` and cookie settings.
- Phone-control code (M1) and voice code (M4).

## Acceptance criteria

1. In the app, the Google button opens a custom tab, and after consent the user lands signed in inside the WebView, on an emulator and on the owner's phone (evidence tagged separately).
2. A ticket or nonce never appears in logcat: URLs go through `WebPolicy.redactUrl`.
3. A wrong or missing nonce leaves the user signed out with a visible error, not a silent loop (the plan's risk: a wrong handoff silently loses the login).
4. The Google page never loads inside the WebView.
5. Existing Python tests and `gradle testDebugUnitTest` pass; the emulator WebView is Chrome 83, so no newer web features.

## Tests first

Add `WebPolicyTest` cases for the new routing (Google host goes to the custom tab, site host stays in app, look-alike hosts such as a host ending in `evilaccounts.google.com` do not match). Add a JVM test for deep link parsing. Keep the two Python test files green.

## Risks

- Session handoff from custom tab to WebView is the fiddly part (`docs/POST_V1_PLAN.md` M2 risks).
- The redirect URI must be registered in the Google console by the owner.
- AppAuth-Android and AndroidX browser are the plan's suggested libraries; adding either is a dependency change that needs the lead's approval first.

## How to deliver patches back

- Work on a branch named `b7/<section>-<topic>` cut from a named base commit on origin/main (state the base sha in the report).
- Deliver `git format-patch <base>` output as attachments, with branch, commit id, what changed, and the gate result.
- Our gate runs before anything lands: the section's tests, `tests/unit/test_docs_b7.py` for docs, and a live probe where the section asks for one. The patch is applied with `git am` by the lead only.
- The builder never merges and never deploys. Free tier only. Report what was not run, and label every claim live, emulator, code-only or untested.
- Shared contracts live in the sibling Front 2 documents. This section links to them by name and does not redefine them: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [data-models](../../03-contracts/data-models.md), [events-and-queue](../../03-contracts/events-and-queue.md), [env-names](../../03-contracts/env-names.md), [error-codes](../../03-contracts/error-codes.md). If a contract file disagrees with the code cited here, the code wins and the disagreement goes in the cover note.
