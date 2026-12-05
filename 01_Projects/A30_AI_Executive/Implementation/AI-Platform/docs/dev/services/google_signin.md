# Google sign-in service (`apps/api/app/services/google_signin.py`)

The server side of "Sign in with Google": state tokens, authorization-URL
construction, code exchange, and ID-token verification. One file, 157
lines, stdlib only (`urllib`), with every network call injectable for
tests. Verified against main `0ac4617a` (2026-12-05).

This is account sign-in, distinct from the Gmail integration OAuth flow
(which requests `gmail.send` and stores encrypted tokens; see
[crypto_vault.md](crypto_vault.md)).

## What it does

- Configuration: `google_signin_config` (`google_signin.py:29`) returns
  the `GOOGLE_SIGNIN_CLIENT_ID` / `GOOGLE_SIGNIN_CLIENT_SECRET` /
  `GOOGLE_SIGNIN_REDIRECT_URI` triple, or `None` when any is missing —
  the routes then answer "not configured".
- Browser challenge: the web app keeps a secret nonce and sends only its
  lowercase hex SHA-256 as `cn` (`is_valid_challenge`, `challenge_for`,
  `nonce_matches`, `google_signin.py:45-57`). The challenge rides inside
  the state token, so a sign-in can only be finished by the browser that
  started it.
- State tokens: `issue_state(secret, cn)` (`google_signin.py:60`) signs
  `nonce.exp.cn` with HMAC-SHA256 (hex), 10-minute TTL
  (`STATE_TTL_SECONDS = 600`, `google_signin.py:25`). `parse_state`
  (`google_signin.py:68`) returns the embedded challenge for a valid,
  unexpired state, else `None`; `verify_state` is the boolean form.
- Authorization URL: `build_authorization_url` (`google_signin.py:89`)
  targets `accounts.google.com/o/oauth2/v2/auth` with scope
  `openid email profile` only (`SCOPES`, `google_signin.py:26`) — basic
  identity scopes, so the consent screen shows no unverified-app warning
  and no user cap applies — plus `access_type=online` and
  `prompt=select_account`.
- Code exchange: `exchange_code` (`google_signin.py:116`) POSTs the
  authorization-code grant to `oauth2.googleapis.com/token`.
- Identity verification: `verify_id_token` (`google_signin.py:135`)
  validates the ID token through Google's `tokeninfo` endpoint and
  returns `{sub, email, name}` only when the audience matches our client
  id, `email_verified` is true, the token is unexpired, and both `email`
  and `sub` are present.

## What calls it

The Google auth routes in `apps/api/app/main.py`:
`google_signin_start` (`main.py:1014`), `google_signin_callback`
(`main.py:1032`), `google_signin_redirect` (`main.py:943`), and
`google_signin_exchange` (`main.py:994`). The secret used for state
signing is the app secret.
