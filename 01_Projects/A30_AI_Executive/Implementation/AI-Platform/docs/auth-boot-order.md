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
`_clear_auth_cookies`. `apps/api/app/session_hint_mw.py` (pure-ASGI middleware,
registered with one line in `main.py`) mirrors that at the header level:

- any response that **sets** `ai_access_token` (login, register, refresh, Google
  handoff) also sets `a30_session_hint=1` — non-HttpOnly, `Path=/`, `Max-Age`
  equal to the refresh-token TTL, same `SameSite`/`Secure` policy as the real cookies;
- any response that **deletes** `ai_access_token` (logout) deletes the hint too.

The web boot then gates on `hasSessionHint()` (hint cookie **or** stored Bearer
tokens):

- **No hint → skip everything.** `App.tsx` goes straight to the login screen and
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
- Third-party-cookie-blocked browsers never receive the hint cookie at all, but they
  are exactly the browsers holding Bearer tokens in localStorage, which
  `hasSessionHint()` also accepts. Both session models stay covered.

## Alternatives considered

- **Catch the 401s quietly.** Rejected: Chrome logs `Failed to load resource: 401`
  regardless of JS handling; the console errors (and Lighthouse deduction) remain.
- **Gate on localStorage tokens only.** Rejected: breaks cookie-only sessions
  (browsers with third-party cookies allowed, where no Bearer copy is needed).
- **Server-set hint inside `_set_auth_cookies`.** Equivalent behavior, but edits the
  shared auth hotspot; the middleware keys off the Set-Cookie headers those functions
  already emit, so no auth logic changes.

## Edge cases

| Case | Behavior |
| --- | --- |
| First-ever visit | No hint → no authed calls, straight to login |
| Logged in, cookies work | Hint set at login and every refresh → normal boot |
| Logged in, 3rd-party cookies blocked | Bearer tokens in localStorage → normal boot |
| Session expired on server | One `/me` 401 (+ one refresh attempt), hint cleared, next boot clean |
| Logout | Server deletes hint with the real cookies |
| Offline | `/me` network error keeps the hint; next visit retries |
