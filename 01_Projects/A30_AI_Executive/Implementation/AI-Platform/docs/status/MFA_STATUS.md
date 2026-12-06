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
  `subProfileMfaOn` / `subProfileMfaOff` in `apps/web/src/i18n/translations.ts:367-368, 1365-1366`).

## What the flag does today

- Nothing. No code anywhere in the API reads `mfa_enabled` except the
  `GET /api/v1/me` select above. A full search of `apps/api` finds the column
  only in the table definition, in user inserts, and in that one select.
- Login does not check it. The password login
  (`POST /api/v1/auth/session`, `create_session`, `apps/api/app/main.py:744-745`)
  accepts a correct password and issues a session without any second step
  (`main.py:766`). No TOTP, authenticator app, or second code exists anywhere
  in the API: a full sweep of all 94 Python files under `apps/api` at this base
  found no `totp`, `authenticator`, or `2fa` string.

## What is NOT built

- No way to turn the flag on. Every real sign-up path inserts `mfa_enabled`
  as false/0: password registration (`apps/api/app/main.py:667-673`) and Google
  sign-up (`_provision_google_account`, `apps/api/app/main.py:925`). No route
  updates the flag to true (no `UPDATE ... mfa_enabled` anywhere in `apps/api`),
  and no settings screen offers to enable it (the only web use of the flag is
  the display badge above).
- No second-factor secret is stored: there is no TOTP secret column (the
  users table, `apps/api/app/db.py:43-58`, has no TOTP/secret column), and no
  TOTP code exists in the API.
- The only account ever created with the flag on is the local development seed
  owner (`apps/api/app/db.py:1019-1021`, `owner@ai-platform.local`, flag 1).
  That is seed data for local runs, not a real user setting.
- Do not confuse the one-time email login code with two-step sign-in. The
  email code (`email_login_codes`, `POST /api/v1/auth/email-code/request` and
  `POST /api/v1/auth/email-code/verify`, `apps/api/app/main.py:821, 860-861`;
  the verify endpoint issues a session directly at `main.py:892`) is an
  alternative way to sign in, not an extra step after a password.

## What this means for users

- The badge on the profile screen says "MFA off" for every real account, and
  there is no way to change it to "MFA on" from the app.
- Signing in today is password only (or email code only, or Google only).
  Anyone with the password can sign in; no second factor stands in the way.
