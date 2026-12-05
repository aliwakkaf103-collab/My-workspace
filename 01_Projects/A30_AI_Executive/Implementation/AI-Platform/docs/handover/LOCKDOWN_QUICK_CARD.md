# Lockdown quick card

> What the lockdown flag does, where it is set, and what changes when it is on.
> Everything below is what the code does today at base `64bee44`.
> Sources are cited as file + function. Anything not read is marked
> **not verified**.

## What it is

A temporary access lockdown: while it is on, only accounts on the
allowlist may register, log in, or use authenticated endpoints. Its
stated purpose is to hold multi-user access closed while multi-user
isolation and admin scoping are verified.

Source: `apps/api/app/lockdown.py` (module docstring).

## Where it is set

There is **no in-app toggle and no dashboard switch**. Lockdown is
controlled only by environment variables on the platform (Render),
and changing one restarts the API service.

| Variable | Meaning |
|---|---|
| `A30_LOCKDOWN` | `1` / `true` / `yes` = on. Any other value = off. Unset = default (see below). |
| `A30_LOCKDOWN_ALLOWED_EMAILS` | Comma-separated emails allowed while lockdown is on, for example `a@x.com,b@y.com`. Empty by default. |
| `APP_ENV` | Only matters when `A30_LOCKDOWN` is unset: lockdown defaults to **on** when `APP_ENV` is `production` or `staging`, and **off** otherwise (development/tests). |

Source: `apps/api/app/lockdown.py` — `lockdown_enabled()`,
`allowed_emails()`; `docs/OPERATOR_RUNBOOK.md` ("مفاتيح التشغيل" table and
"تفعيل/إلغاء التجميد"; changing any variable on Render restarts the
service).

Two consequences worth knowing:

- `render.yaml` sets `APP_ENV=production` on the API service and does
  **not** set `A30_LOCKDOWN` or `A30_LOCKDOWN_ALLOWED_EMAILS`, so on the
  live service lockdown is on by default unless the variables are set
  on the Render dashboard. Source: `render.yaml` (API service `envVars`).
  The actual values on the Render dashboard are **not verified** — they
  are not in the repo.
- With lockdown on and `A30_LOCKDOWN_ALLOWED_EMAILS` unset, the allowlist
  is empty and **nobody** is allowed (fail closed). There is no built-in
  owner address. Source: `apps/api/app/lockdown.py` (`_DEFAULT_ALLOWED`,
  module docstring).

## What changes when it is on

The switch itself is one check, `email_allowed(email)` in
`apps/api/app/lockdown.py`: it returns `True` for everyone when lockdown
is off, and only for allowlisted emails when lockdown is on. Emails are
compared lowercased and trimmed. Every behaviour below is that check
applied at a different entry point.

### Registration closes for non-allowlisted emails

- `POST /api/v1/auth/register` — `register_account()` in
  `apps/api/app/main.py`: a non-allowlisted email without a valid invite
  code gets `403 REGISTRATION_CLOSED` ("Registration is temporarily
  closed"). An allowlisted email registers openly with no invite needed.
- `POST /api/v1/auth/register/code` — `request_registration_code()` in
  `apps/api/app/main.py`: an allowlisted email gets a verification code
  with no invite; anyone else still needs a valid, unrevoked,
  unexpired invite code with uses left.

### Sign-in stops for non-allowlisted accounts

- `POST /api/v1/auth/session` (password login) — `create_session()` in
  `apps/api/app/main.py`: correct password but non-allowlisted,
  non-invited account gets `403 ACCESS_LOCKED` ("Access is temporarily
  restricted").
- `POST /api/v1/auth/email-code/verify` — `verify_email_code()` in
  `apps/api/app/main.py`: same `403 ACCESS_LOCKED` after a valid code.
- `POST /api/v1/auth/email-code/request` — `request_email_code()` in
  `apps/api/app/main.py`: no code is sent to a non-allowlisted,
  non-invited account. The response stays the generic `202` accepted
  message, so the caller cannot tell from the response.
- Sign in with Google — `google_signin_redirect()` and
  `google_signin_callback()` in `apps/api/app/main.py`: an existing
  non-allowlisted, non-invited user is turned away (`locked` /
  `403 ACCESS_LOCKED`); a new Google identity whose email is not
  allowlisted is not provisioned (`closed` / `403 REGISTRATION_CLOSED`).

### Existing sessions stop working too

Lockdown is **not** only checked at sign-in. Every authenticated request
re-checks it:

- `get_current_context()` in `apps/api/app/deps.py`: on each request it
  loads the user's email and invited flag, and raises
  `403 ACCESS_LOCKED` when the email is not allowed and the user is not
  invited. So turning lockdown on cuts off already-signed-in
  non-allowlisted users as well; turning it off restores them without
  them having to sign in again (their tokens are still valid unless
  revoked for another reason — token version is checked separately in
  the same function).

### Invited users are exempt

Every check above is `not email_allowed(...) and not user["invited"]`,
so an account whose `invited` flag is set in the database bypasses the
lockdown at registration, sign-in, email-code request, and on each
authenticated request. Source: `apps/api/app/main.py`
(`register_account`, `create_session`, `verify_email_code`,
`request_email_code`, `google_signin_redirect`,
`google_signin_callback`) and `apps/api/app/deps.py`
(`get_current_context`).

### What users see

- `GET /api/v1/public/status` — `public_status()` in
  `apps/api/app/main.py`: unauthenticated, returns
  `{"frozen": true}` when lockdown is on, `{"frozen": false}` when off.
- The web app shows a freeze banner when that endpoint says frozen:
  `FreezeNotice()` in `apps/web/src/App.tsx` fetches
  `/public/status` on load and renders the `freezeNotice` text
  ("The platform is temporarily closed for development and
  improvements. It will be back soon. Thank you for your patience." /
  Arabic equivalent in `apps/web/src/i18n/translations.ts`).
  Source: `docs/OPERATOR_RUNBOOK.md` (lockdown "يفعّل شريط التجميد في
  الواجهة").
- The admin security page shows the state read-only:
  `LockdownStatusPanel()` in
  `apps/web/src/admin/security/LockdownStatusPanel.tsx` reads
  `/public/status` and shows Active / Platform serving / Unknown. It
  has no toggle by design — the panel states a security freeze must not
  depend on the app or its database being healthy, and the operator
  changes `A30_LOCKDOWN` / `A30_LOCKDOWN_ALLOWED_EMAILS` at the
  platform level instead.

### What does NOT change when lockdown is lifted

The admin/owner gates do **not** use the lockdown switch. They check the
allowlist directly, so they stay owner-only after lockdown is off:

- `_require_owner_allowlist()` in `apps/api/app/main.py`: raises
  `403 POLICY_DENIED` ("Owner account only") unless the caller's email
  is in `allowed_emails()`. Used by `create_invite`,
  `list_invites`, `revoke_invite`, and (via `_require_owner_conn()`)
  `admin_email_log` / `admin_email_retry_failed`.
- The same direct allowlist check is inline in `admin_accounts`
  (`GET /api/v1/admin/accounts`), `admin_health`
  (`GET /api/v1/admin/health`), `admin_delete_account`
  (`DELETE /api/v1/admin/accounts/{user_id}`), and `admin_gmail_send`
  (`POST /api/v1/admin/gmail/send`) in `apps/api/app/main.py`.
- `require_tier()` in `apps/api/app/deps.py`: an allowlisted email is
  treated as `super_admin` regardless of its stored tier.
- `admin_delete_account()` additionally refuses (`409 CONFLICT`) to
  delete an allowlisted (owner) account, so the owner cannot lock
  themselves out.
- `_persona_for_user()` in `apps/api/app/main.py`: only an allowlisted
  email gets the owner persona in chat; every other account gets the
  neutral assistant.

## How to check the current state

1. `GET /api/v1/public/status` — `frozen: true` means lockdown is on.
   Source: `public_status()` in `apps/api/app/main.py`; also step 1 of
   `docs/handover/INCIDENT_QUICK_CARD.md` ("Check in this order").
2. Admin → security page → Lockdown status panel (read-only).
3. Render dashboard → API service → Environment: read `A30_LOCKDOWN`
   and `A30_LOCKDOWN_ALLOWED_EMAILS` (values there are **not verified**).

## How to turn it on / off

1. On the Render dashboard, set `A30_LOCKDOWN` to `1` (on) or `0`
   (off). To allow someone in while it is on, add their email to
   `A30_LOCKDOWN_ALLOWED_EMAILS` (comma-separated, lowercase).
2. Wait for the service to restart (changing a variable restarts it).
3. Verify with `GET /api/v1/public/status` (`frozen` should flip) and
   by signing in as a non-allowlisted test account.
4. Remember: turning lockdown off does **not** open the admin
   endpoints — those stay allowlist-only (see above).

Source: `docs/OPERATOR_RUNBOOK.md` ("تفعيل/إلغاء التجميد") and
`apps/web/src/i18n/translations.ts` (`lockdownHowEnable`,
`lockdownHowDisable`).

## Not the same as maintenance mode

`A30_MAINTENANCE_MODE` is a separate flag: when on, the API answers
with a `MAINTENANCE_MODE` error. It is not the lockdown flag and does
not use the allowlist. Source: `apps/api/app/main.py` (line 278,
`maintenance_enabled`); `docs/OPERATOR_RUNBOOK.md` (variables table).

## Not verified

- The live values of `A30_LOCKDOWN` and
  `A30_LOCKDOWN_ALLOWED_EMAILS` on the Render dashboard, and which
  emails are actually allowlisted in production. `render.yaml` does not
  set them.
- Live behaviour: no live call to `/api/v1/public/status` and no live
  sign-in attempt were made for this card; the behaviours above are
  from reading the code only.
- Whether any file outside `apps/api/app/main.py`,
  `apps/api/app/deps.py`, and `apps/api/app/lockdown.py` imports the
  lockdown helpers: the repo-wide file list at base `64bee44` shows no
  other filename containing "lockdown" except the web panel and its two
  unit tests, but GitHub code search needs authentication and was not
  available, so an import from an oddly named file cannot be ruled out.
- The freeze banner's appearance for a signed-in non-allowlisted user
  whose session is cut off mid-use (the banner is fetched once on app
  load in `App.tsx`; whether it appears without a reload was not
  checked).

## Review notes (2026-12-05)

- New page, no code changed. Base `64bee44`, branch
  `muse/p11-lockdown-card`.
- Sources read live from the repo at base `64bee44`:
  `apps/api/app/lockdown.py` (whole file),
  `apps/api/app/main.py` (lockdown call sites),
  `apps/api/app/deps.py` (`get_current_context`, `require_tier`),
  `apps/web/src/App.tsx` (`FreezeNotice`),
  `apps/web/src/admin/security/LockdownStatusPanel.tsx`,
  `apps/web/src/i18n/translations.ts` (lockdown and freezeNotice keys),
  `render.yaml`, `docs/OPERATOR_RUNBOOK.md`,
  `docs/handover/INCIDENT_QUICK_CARD.md`,
  `docs/handover/WHO_DOES_WHAT.md`, and the unit tests
  `tests/unit/test_web_lockdown_panel.py`,
  `tests/unit/test_web_alert_lockdown.py`,
  `tests/unit/test_web_freeze_notice_i18n.py`.
- `docs/handover/HANDOVER_CHECKLIST.md`,
  `docs/OPERATIONS_RUNBOOK.md`, and `docs/RUNBOOK_QUICKSTART.md` were
  checked and do not mention lockdown.
- Open items for the lead: confirm the live Render values of
  `A30_LOCKDOWN` / `A30_LOCKDOWN_ALLOWED_EMAILS` and the intended
  allowlist; confirm whether the `invited` bypass is intentional for
  the lockdown period; confirm whether the freeze banner should
  re-check `/public/status` after load so a mid-session lockdown shows
  without a reload.
