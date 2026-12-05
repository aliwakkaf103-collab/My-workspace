# Auth boot order and the logged-out 401s (W12)

## Problem

A logged-out visitor's boot fired three authenticated requests, and all three 401'd:

1. `GET /api/v1/me` — the session check in `App.tsx`
2. `GET /api/v1/users/me/preferences` — the language/theme pull in `I18nContext.tsx`
3. `POST /api/v1/auth/refresh` — the client's 401 handler trying to salvage the session

Browsers log network 401s in the console no matter how cleanly the JS catches them
(Lighthouse flags them under best-practices as console errors), so **handling** the
401 silently is not enough. The only fix is to not send requests that cannot succeed.

## Constraint: localStorage alone cannot gate

`apps/web/src/api/client.ts` documents the session model: the API sets HttpOnly
cookies at login, but because the web app and API live on sibling `*.onrender.com`
sites, browsers that block third-party cookies never send them. For those browsers
the login response's tokens are also stored in localStorage and sent as Bearer.
So a valid session can exist in **either** store, and gating boot calls on
localStorage tokens alone would break cookie-only sessions.

## Design: a JS-readable session hint cookie

The API already centralizes auth-cookie set/clear in `_set_auth_cookies` /
`_clear_auth_cookies` (in `apps/api/app/main.py`). `apps/api/app/session_hint_mw.py` (pure-ASGI middleware,
registered with one line in `main.py`) mirrors that at the header level:

- any response that **sets** `ai_access_token` (password / email-code login,
  refresh, Google handoff) also sets `a30_session_hint=1` — non-HttpOnly, `Path=/`, `Max-Age`
  equal to the refresh-token TTL, same `SameSite`/`Secure` policy as the real cookies;
- any response that **deletes** `ai_access_token` (logout) deletes the hint too.

The web boot then gates on `hasSessionHint()` (hint cookie **or** stored Bearer
tokens):

- **No hint → one always-200 probe, then the login screen.** `App.tsx` first
  sends `GET /api/v1/auth/session-state` (never 401s, see below) and only goes
  straight to the login screen when the probe reports no session, while
  `I18nContext` stays on localStorage prefs. Zero 401s, zero console noise. This is
  the first-visit / logged-out path.
- **Hint present → normal boot.** `/me` decides, exactly as before.

## Why the hint is safe

- It carries no identity, token, or sensitive value — just the bit "this browser
  recently completed a login".
- It is never a security boundary. The server still authenticates every request; a
  forged hint just makes the browser send a `/me` that 401s.
- Stale-hint recovery: session expired elsewhere → `/me` 401 → the refresh attempt
  fails → `App.tsx` clears the hint on 401, so the next boot skips cleanly. Network
  errors do **not** clear the hint, so a flaky connection doesn't force re-login.
- Active sessions keep the hint fresh: every `/auth/refresh` re-sets it because the
  middleware keys off `ai_access_token`, which refresh also rotates.
- Third-party-cookie-blocked browsers never let the web page read the hint cookie
  (it belongs to the API origin), but those browsers hold Bearer tokens in
  localStorage once they have logged in on that device, which `hasSessionHint()`
  also accepts. Both session models stay covered (the cleared-localStorage
  exception is the gap the session-state probe closes below).

## Alternatives considered

- **Catch the 401s quietly.** Rejected: Chrome logs `Failed to load resource: 401`
  regardless of JS handling; the console errors (and Lighthouse deduction) remain.
- **Gate on localStorage tokens only.** Rejected: breaks cookie-only sessions
  with cleared localStorage — site data wiped for the web origin while valid
  HttpOnly session cookies survive on the API origin, so no readable hint and
  no stored tokens exist even though the session is live. (Tokens *are* stored
  at login in every browser, so an uncleared localStorage gates fine; it is
  the cleared case that breaks.)
- **Server-set hint inside `_set_auth_cookies`.** Equivalent behavior, but edits the
  shared auth hotspot; the middleware keys off the Set-Cookie headers those functions
  already emit, so no auth logic changes.

## Cross-origin deployment (Render): the hint cookie is invisible

On Render the web app (`ai-platform-0f4e.onrender.com`) and the API
(`a30-ai-platform-api.onrender.com`) are different origins, and JavaScript can
never read another origin's cookies — so `hasSessionHint()` there works through
the stored Bearer tokens, which every login response supplies. That covers every
browser that has logged in on that device. The hint cookie still earns its keep
on same-origin deployments (dev proxy, or any future single-origin setup).

The one gap is a cookie-only session with cleared localStorage (site data wiped
for the web origin, fresh profile): no readable hint, no tokens, but valid
HttpOnly session cookies on the API origin. `GET /api/v1/auth/session-state`
(new module `apps/api/app/session_state_api.py`) closes it: an always-200 probe
that verifies the access or refresh cookie by signature and expiry and never
401s, so it costs no console noise. The boot sends it only when no hint exists,
then proceeds to `/me` on true (restoring the old auto-login behavior) or the
login screen on false. It lives under `/api/v1/auth/` so the `Path=/api/v1/auth`
refresh cookie is sent, needs no DB, and rotates nothing; `/me` stays
authoritative.

## Edge cases

| Case | Behavior |
| --- | --- |
| First-ever visit | No hint → one always-200 session-state probe, then straight to login (no authed calls) |
| Logged in, cookies work | Hint set at login and every refresh → normal boot |
| Logged in, 3rd-party cookies blocked | Bearer tokens in localStorage → normal boot |
| Session expired on server | One `/me` 401 (+ one refresh attempt), hint cleared, next boot clean |
| Logout | Server deletes hint with the real cookies |
| Offline | `/me` network error keeps the hint; next visit retries |

## Review notes (2026-12-05)

Clarity pass only; boot order unchanged. Every claim below was checked against
the live code at base commit 68c3855 (file identical on `main` at check time).

- Fixed: the hint-setting list said "(login, register, refresh, Google
  handoff)", but registration does not set `ai_access_token` — `register_account`
  (`POST /api/v1/auth/register`, `apps/api/app/main.py`) returns 201 with only
  ids and never calls `_issue_session`. The cookies (and therefore the hint) are
  set by `_issue_session` for password login, email-code login, and Google
  handoff, and directly by the refresh endpoint. The middleware mechanism itself
  (mirror any `ai_access_token` Set-Cookie) was already correct.
- Fixed: "No hint → skip everything … straight to the login screen" omitted the
  probe — `App.tsx` sends `GET /api/v1/auth/session-state` first when no hint
  exists and only goes to the login screen when the probe reports no session.
  Same correction in the edge-case table (first-ever visit).
- Fixed: "third-party-cookie-blocked browsers never receive the hint cookie at
  all" overstated it — the cookie may exist on the API origin; what matters is
  the web page cannot read it. Reworded to the verified claim.
- Verified, unchanged: `_set_auth_cookies` / `_clear_auth_cookies` live in
  `apps/api/app/main.py` (lines 501/533); hint `Max-Age` is
  `refresh_token_ttl_seconds` (default 2592000s) and `SameSite`/`Secure` come
  from the same settings as the real cookies (`apps/api/app/session_hint_mw.py`,
  `apps/api/app/config.py`); middleware registered with one line in `main.py`
  (line 426); `session-state` is always-200, needs no DB, rotates nothing, and
  lives under `/api/v1/auth/` so the `Path=/api/v1/auth` refresh cookie is sent
  (`apps/api/app/session_state_api.py`); `App.tsx` clears the hint on a 401 but
  not on network errors; `I18nContext` skips the preferences pull with no hint
  (except forced after login); the 401 handler retries once via
  `POST /auth/refresh` (`apps/web/src/api/client.ts`).
- No Arabic wording in this file; `arCopy.test.ts` was read first per the task
  rules (tanwin-then-alef ًا, `sfStep2` has no "(manifest)") — nothing in this
  doc needed it.
- Open item: none for this doc. The lead verifies; no build/test run was done
  (docs only).

Second pass (2026-12-05), re-verified against live `main` at `3211453d`
("MUSE_TASKS: batch 7 (179-228)", 2026-12-05 11:16:22 +03). Every behaviour
below was checked against the code named; no behaviour changed since the
batch-4 pass at `68c3855`.

- Fixed: "they are exactly the browsers holding Bearer tokens" overstated it —
  third-party-cookie-blocked browsers hold stored tokens only once they have
  logged in on that device and localStorage has not been cleared since
  (`AuthScreen.tsx` stores them at password / email-code login, same
  `/auth/session` call, lines 148-152, and at Google exchange, lines 92-94).
  Softened to that verified claim.
- Fixed: the "gate on localStorage only" rejection named the wrong breakage —
  tokens *are* stored at login even where cookies work, so an uncleared
  localStorage gates fine; what breaks is the cleared-localStorage
  cookie-only session, which is the gap the session-state probe closes.
- Verified, unchanged: the three boot 401s — `GET /me` in the `App.tsx` boot
  effect, `GET /users/me/preferences` via `fetchServerPrefs`
  (`apps/web/src/i18n/I18nContext.tsx:13`), `POST /auth/refresh` via
  `tryRefreshSession` on a 401 (`apps/web/src/api/client.ts:191-222, 285-289`);
  the session model (`apps/web/src/api/client.ts:7-16`); `_set_auth_cookies` /
  `_clear_auth_cookies` in `apps/api/app/main.py` (lines 501/533); the hint
  middleware mirroring any `ai_access_token` Set-Cookie
  (`apps/api/app/session_hint_mw.py`), registered at `main.py:426`; hint
  `Max-Age` is `refresh_token_ttl_seconds` (default 2592000s,
  `apps/api/app/config.py:21`) with the same `SameSite`/`Secure` settings as
  the real cookies; hint setters are password login (`main.py:766`),
  email-code login (`main.py:892`) and Google handoff (`main.py:1009, 1066`)
  via `_issue_session`, plus refresh setting cookies directly (`main.py:1321`);
  register still returns 201 with ids only and never calls `_issue_session`
  (`main.py:629-743`); logout clears cookies (`main.py:1369`) and password
  reset does too (`main.py:1524`), so both delete the hint; the no-hint probe
  (`App.tsx:210-220`) sends `GET /api/v1/auth/session-state` and goes to the
  login screen when the probe reports no session — a failed probe (`null`)
  is treated the same way; the probe is always-200, needs no DB and rotates
  nothing, verifying the access or refresh cookie by signature and expiry
  (`apps/api/app/session_state_api.py`), and lives under `/api/v1/auth/` so
  the `Path=/api/v1/auth` refresh cookie is sent (`main.py:514-520`);
  `App.tsx` clears the hint on a 401 (line 231; `apiFetch` throws
  `ApiClientError` 401 after a failed refresh, `client.ts:302-306`) but not
  on network errors (line 236, retry offer only); `I18nContext` skips the
  preferences pull with no hint except forced after login
  (`I18nContext.tsx:90`); the 401 handler retries once via
  `POST /auth/refresh` (`client.ts:285-289, 336-337`).
- Open item: `session_hint_mw.py`'s own module docstring still says the hint
  is set on "(login, register, refresh, Google handoff)" — register sets no
  `ai_access_token`, so that docstring is stale. It is code, not this doc,
  so it is flagged here for the lead, not fixed here. No Arabic wording in
  this file; nothing needed the tanwin-then-alef (ًا) rule. No build/test run
  (docs only).
