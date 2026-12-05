# Two-step sign-in (MFA) status

Status date: 2026-12-05. Two-step sign-in is NOT enforced. The flag exists and
a badge shows it, but no second factor is ever asked for.

## What the flag is

- `users.mfa_enabled` is a column in the users table, default 0
  (`apps/api/app/db.py:49`).
- The profile endpoint returns it: `GET /api/v1/me` selects `mfa_enabled`
  (`apps/api/app/main.py:1533`).
- The profile screen shows it as a badge: green "MFA on" when the flag is set,
  amber "MFA off" when it is not
  (`apps/web/src/subscriber/SubscriberProfileSettings.tsx:69-70`; labels
  `subProfileMfaOn` / `subProfileMfaOff` in `apps/web/src/i18n/translations.ts:357-358, 1345-1346`).

## What the flag does today

- Nothing. No code anywhere in the API reads `mfa_enabled` except the
  `GET /api/v1/me` select above. A full search of `apps/api` finds the column
  only in the table definition, in user inserts, and in that one select.
- Login does not check it. The password login
  (`POST /api/v1/auth/session`, `apps/api/app/main.py:744`) accepts a correct
  password and issues a session without any second step. No TOTP, authenticator
  app, or second code exists anywhere in the API.

## What is NOT built

- No way to turn the flag on. Every real sign-up path inserts `mfa_enabled`
  as false/0: password registration (`apps/api/app/main.py:667-673`) and Google
  sign-up (`apps/api/app/main.py:925`). No route updates the flag to true, and
  no settings screen offers to enable it.
- No second-factor secret is stored: there is no TOTP secret column, and no
  TOTP code exists in the API.
- The only account ever created with the flag on is the local development seed
  owner (`apps/api/app/db.py:1019-1021`, `owner@ai-platform.local`, flag 1).
  That is seed data for local runs, not a real user setting.
- Do not confuse the one-time email login code with two-step sign-in. The
  email code (`email_login_codes`, `apps/api/app/main.py:549-607`) is an
  alternative way to sign in, not an extra step after a password.

## What this means for users

- The badge on the profile screen says "MFA off" for every real account, and
  there is no way to change it to "MFA on" from the app.
- Signing in today is password only (or email code only, or Google only).
  Anyone with the password can sign in; no second factor stands in the way.

## Review notes (2026-12-05)

- Whether two-step sign-in is wanted for v0.1, and in which form (TOTP app,
  email code as a second step, or something else), is an owner decision; this
  page does not decide it.
- The badge text "MFA off" in amber may read as a warning to users even though
  nothing is broken; the wording is a copy decision for the owner/lead.
