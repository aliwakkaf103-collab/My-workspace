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

## Review notes (2026-12-05)

- Whether two-step sign-in is wanted for v0.1, and in which form (TOTP app,
  email code as a second step, or something else), is an owner decision; this
  page does not decide it.
- The badge text "MFA off" in amber may read as a warning to users even though
  nothing is broken; the wording is a copy decision for the owner/lead.
- Review (2026-12-05, base 64bee44, task 420): claim-by-claim check against the
  code. Verified: `users.mfa_enabled` column (`apps/api/app/db.py:49`, default 0);
  `GET /api/v1/me` select (`apps/api/app/main.py:1533`); badge
  (`apps/web/src/subscriber/SubscriberProfileSettings.tsx:69-70`, tones
  `success`/`warning`); password login issues a session with no second step
  (`create_session`, `main.py:744-745`, session at `main.py:766`); password
  registration and Google sign-up insert the flag as false/0 (`main.py:667-673`,
  `main.py:925`); seed owner flag 1 (`apps/api/app/db.py:1019-1021`,
  `owner@ai-platform.local`). A full sweep of all 94 Python files under
  `apps/api` and all 228 files under `apps/web/src` found `mfa_enabled` only in
  the table definition, the user inserts (`main.py:667, 925`; seed
  `db.py:1019, 1024`), and the one `GET /me` select, and no
  `totp`/`authenticator`/`2fa` string anywhere. Fixed two wrong citations: the
  `translations.ts` label lines were 357-358/1345-1346, actual 367-368/1365-1366;
  the email-code citation pointed at the registration-code helper
  (`main.py:549-607`), actual login-code endpoints are
  `POST /api/v1/auth/email-code/request` (`main.py:821`) and
  `POST /api/v1/auth/email-code/verify` (`main.py:860-861`, session at 892).
  No claim meaning was changed. Not verified live: the badge colours (green/amber)
  are the `success`/`warning` tones as rendered by the shared `Badge` component,
  not checked against its CSS; the live database was not inspected, so the "only
  seed account has the flag on" claim rests on the code (no route sets it) rather
  than a live row count.
