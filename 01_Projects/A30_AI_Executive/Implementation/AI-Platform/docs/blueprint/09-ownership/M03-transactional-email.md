# M03 ownership: transactional email

Base `94e6466` (branch `muse/p16-bp-m03-ownership`). Built only from the
"Files it owns", "Files it must not touch" and "Data it owns" headings of the
section file [M03 HANDOFF](../../04-sections/M03-transactional-email/HANDOFF.md),
plus the M3 milestone text in `docs/POST_V1_PLAN.md`. The section file stays
the source: if it changes, this page is stale and the section file wins.
Every path below was checked against the repo tree at `94e6466`; every claim
cites a file and a function name. Line numbers are pinned to that base only
(they drift; the function name is the stable citation). Nothing was run, and
no test result is claimed.

Scope, from `docs/POST_V1_PLAN.md` M3 (2 to 4 days, mostly setup with the
owner): get a login code, a password reset and a welcome email into a real
inbox through a channel that works on the free tier; verify the cascade
`gmail -> smtp -> log` end to end and record which channel carried each mail;
document the sender domain setup (SPF, DKIM) with the owner's accounts. Buying
a domain or any paid plan is out of scope (money; needs the owner's explicit
word). Marketing or bulk mail is out of scope.

## 1. Files it owns

### 1.1 Code

| File | What lives there (file and function) |
|---|---|
| `apps/api/app/services/transactional_mail.py` | The cascade and all delivery entry points: `_send_with_channels` (gmail -> smtp -> log; strict mails raise in staging/production, non-strict fall back to `log`), `deliver_login_code`, `deliver_password_reset`, `deliver_welcome_email`, `reset_delivery_configured`, `check_mail_rate_guard`, `send_with_retry`, `record_mail_delivery`. |
| `apps/api/app/email.py` | The SMTP-only sender: `_required_config`, `is_email_configured`, `send_password_reset_email`. Note: the live password-reset path does **not** go through this file — it goes through `auth_api.py` `_deliver_password_reset_email` into `deliver_password_reset` (see §1.3). This file's sender is imported in `main.py` only as a name kept patchable for tests. |
| `apps/api/app/services/mail_templates.py` | Template rendering: `render_template`, `available_templates`, `_render_login_code`, `_render_password_reset`, `_render_welcome`. |
| `apps/api/app/services/gmail_token_maintenance.py` | Gmail token upkeep: `run_gmail_token_maintenance`, `_warn_days`, `_days_until`, `_notify_once_daily`. The 7-day Testing-consent expiry is `_CONSENT_DAYS = 7`. Described in `docs/dev/services/gmail_token_maintenance.md`. |

### 1.2 Data it owns

Table `mail_deliveries` (recipient, kind, channel, status, error,
created_at), created by `migrations/versions/0015_mail_deliveries.py`.
Written by `record_mail_delivery` in `transactional_mail.py`. It is imported
into `main.py` only as an alias (`record_mail_delivery as
_record_mail_delivery`); the writer itself lives in `transactional_mail.py`,
not in `main.py`. The password-reset path records its row in
`auth_api.py` `_deliver_password_reset_email`, which calls
`deliver_password_reset` and then records `kind="password_reset"` with the
channel used, or `channel="none"`, `status="failed"` with the error when
delivery fails. Schema test: `tests/unit/test_mail_deliveries_schema.py`.

### 1.3 Routes it drives (but does not own as files)

The mail routes live in other modules; M03 owns the mail behaviour inside
them, not the modules. Any change to the route modules themselves goes
through the lead (see §3 and §4).

| Route | Where it lives |
|---|---|
| `POST /api/v1/auth/email-code/request` (60 s cooldown, `EMAIL_CODE_COOLDOWN_SECONDS = 60`) and `POST /api/v1/auth/email-code/verify` | `apps/api/app/auth_api.py` (`_request_email_code`, `_verify_email_code`) |
| `POST /api/v1/auth/password-reset/request` (always 202, so it is not an account oracle; 503 `SERVICE_UNAVAILABLE` "Password reset email delivery is not configured" when no channel is configured, gated by `reset_delivery_configured`) | `apps/api/app/auth_api.py` (`_request_password_reset`, `_deliver_password_reset_email`) |
| `GET /api/v1/admin/email-log` and `POST /api/v1/admin/email-log/retry-failed` (max 20 per call) | `apps/api/app/admin_api.py` (`_admin_email_log`, `_admin_email_retry_failed`) |

All six routes are declared in `openapi.yaml` (see §4). The mail code reads
the recipient's domain only in logs (`***@domain`, in `_send_with_channels`);
no secret or address appears in logs.

### 1.4 Docs it owns

- The mail content of `docs/OPERATOR_RUNBOOK.md` (docs only). Correction
  found while verifying at this base: the runbook (81 lines, in Arabic) has
  **no dedicated mail section yet** — only two mail touchpoints, the
  "بريد التحقق لا يصل" troubleshooting bullet and the `SMTP_*` mention in the
  environment table. M03 owns the mail content there, including adding the
  dedicated mail section the HANDOFF assumes; until it exists, the two bullets
  are the whole extent.
- Its own section file, `docs/blueprint/04-sections/M03-transactional-email/HANDOFF.md`
  (the source for this page).

### 1.5 Tests it owns

All under `tests/unit/`, all present at this base:

- `test_mail_rate_guard.py`, `test_mail_retry_backoff.py`,
  `test_mail_retry_bad_env.py`, `test_mail_templates.py`,
  `test_password_reset_gmail_channel.py`, `test_gmail_forced_refresh.py`,
  `test_gmail_token_maintenance.py`, `test_welcome_email.py`,
  `test_mail_deliveries_schema.py`.
- Tests are read and listed here, not run. Never claim a test result that was
  not run.

## 2. Files it must not touch

| File | Why, and who owns it |
|---|---|
| `apps/api/app/security.py` | Token and code hashing live here. Forbidden to M03 by the HANDOFF. |
| The rate limiters (`docs/dev/api/rate_limit.md`; code in `apps/api/app/rate_limit.py`, `apps/api/app/route_limits.py`) | The mail guard is separate: `check_mail_rate_guard` in `transactional_mail.py`. M03 owns the guard, not the limiters. |
| Android code (M1, M2) | All of `apps/android/`. M03 is server-side mail only. |
| `apps/api/app/services/voice.py` | Voice code, owned by M4. |
| `apps/api/app/main.py` | Shared file, nobody owns it (see §4). M03 must not edit it except a registration line the lead asks for. |
| `apps/api/app/security.py`, `deps.py`, `envelope.py` (general rule) | Per the combined ownership map, M03 forbids `security.py`; treat `deps.py` and `envelope.py` the same unless the lead says otherwise. |

## 3. Neighbouring milestones

- **M01 / M02 (Android):** M03 touches no Android code. If a mail flow needs
  a phone-side change, that is M01/M02 work, not M03's.
- **M04 (voice):** `voice.py` is forbidden (see §2). The welcome/digest mail
  paths and the voice paths share nothing.
- **M02 (sign-in):** M03 owns the email-code *delivery* (`deliver_login_code`
  in `transactional_mail.py`); the sign-in routes and session handling in
  `auth_api.py` are shared ground — M03 changes only the mail behaviour
  inside them, through the lead.
- **Mail guard vs rate limiters:** the only intentional overlap. The guard
  (`check_mail_rate_guard`) is M03's; the limiters are not. A change that
  touches both goes as two patches, one per owner, and the lead orders them.

## 4. Shared files: nobody owns them, the lead reviews

The four shared files below are verified present at this base. M03 never
edits any of them inside a patch that also changes its own files. A needed
change to a shared file is delivered as a **separate small patch: one file
per patch, with the reason stated in the patch note**, so the lead can review
and apply it on its own. Never bundle a shared-file change into an
owned-file patch, and never edit a shared file because it is convenient.

| Shared file (verified path at base) | What M03 may need there | How to deliver it |
|---|---|---|
| `apps/api/app/main.py` | Only the mail import aliases (`is_email_configured`, `send_password_reset_email`; `deliver_welcome_task as _deliver_welcome`; `record_mail_delivery as _record_mail_delivery`) and route registration via `register_auth` / `register_admin`. All mail route logic lives in `auth_api.py` / `admin_api.py`, not here. | Its own patch, one file, lead applies. No route logic in a `main.py` patch. |
| `apps/web/src/i18n/translations.ts` | Already carries M03's admin email-log panel strings (`emailLogPanel`, `emailLogEmpty`, `emailLogWhen`, `emailLogRecipient`, `emailLogKind`, `emailLogChannel`, `emailLogStatus`, `emailLogError`, `emailLogFilterAll`, `emailLogStatusRetried`). Any new or changed mail string (Arabic copy) goes here. | Its own patch, strings only, lead applies. Do not mix string changes into a code patch. |
| `openapi.yaml` | Declares all six mail routes (`/api/v1/admin/email-log`, `/api/v1/admin/email-log/retry-failed`, `/api/v1/auth/email-code/request`, `/api/v1/auth/email-code/verify`, `/api/v1/auth/password-reset/confirm`, `/api/v1/auth/password-reset/request`). Any route or schema change in `auth_api.py` / `admin_api.py` must keep this file in sync. | Its own patch, schema only, lead applies — after the route patch, not inside it. |
| `apps/web/src/styles/global.css` | No M03-owned rules at this base (only `.user-menu-email` and the long-string wrap comment touch mail-adjacent UI). If a mail screen needs a style, that is a new need, not an existing rule. | Its own patch, styles only, lead applies. |

## 5. Env names (names only)

`A30_MAIL_FROM`, `PUBLIC_APP_URL`, `SMTP_HOST`, `SMTP_PORT`,
`SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM_EMAIL`, `SMTP_STARTTLS`,
`SMTP_USE_SSL`, `A30_MAIL_RETRY_BASE_DELAY`, `A30_GMAIL_EXPIRY_WARN_DAYS`,
`A30_GMAIL_MAINTENANCE_INTERVAL_SECONDS`, `A30_DIGEST_TO`. Defaults are in
`docs/dev/ENV_VARS_REFERENCE.md`. Values go only in the Render dashboard,
never in git. No secret or value appears on this page.

## 6. Rule when a file is not on this page

If a builder needs a file that no section lists, they stop and ask the lead
through the parent. They do not edit it and note it afterwards. Files that
exist at this base but are **not** listed as owned in the HANDOFF, so this
rule applies to them, include: `docs/EMAIL_SETUP_M3.md`,
`docs/blueprint/08-stubs/M03-transactional-email.md`,
`docs/dev/services/transactional_mail.md`,
`docs/dev/services/mail_templates.md`,
`docs/dev/services/gmail_token_maintenance.md`,
`scripts/gmail_token_maintenance.py`,
`apps/web/src/admin/security/EmailLogPanel.tsx`, and
`apps/api/app/services/mail_inbound_summary.py`. The dev-service docs describe
M03's own modules, but the HANDOFF does not list them as owned — M03 edits
them only where they describe its own modules, and asks the lead otherwise.

## Review notes (2026-12-07)

- The same ownership is already covered in substance in the combined map
  [Ownership map for M01 to M06](README.md): the M03 row of its §1 table
  (code, `mail_deliveries`, no narrow edits named) and the `main.py` note in
  its §2 (the mail delivery recorder lives in `main.py` but its table belongs
  to M03). This page is the per-milestone expansion of that row; it adds the
  file-and-function citations, the route table, the shared-file delivery rule
  and the corrections below. Where the two disagree, the section HANDOFF wins
  and this page must be corrected. Note the combined map was built at base
  `2b65507a`; this page was verified at base `94e6466`.
- Three HANDOFF citations were stale at this base and are corrected here
  (the HANDOFF itself is unchanged; the corrections are recorded, not
  silently applied to it):
  1. `main.py:781` for `_record_mail_delivery` does not exist at this base
     (`main.py` is 444 lines). The writer is `record_mail_delivery` in
     `transactional_mail.py`, imported into `main.py` only as an alias.
  2. `main.py:1425` for the password-reset 503 does not exist at this base.
     The 503 lives in `auth_api.py` `_request_password_reset`, gated by
     `reset_delivery_configured` in `transactional_mail.py`.
  3. The HANDOFF lists a "mail section" of `docs/OPERATOR_RUNBOOK.md` as
     owned; at this base the runbook has no dedicated mail section (see
     §1.4). M03 owns the mail content there and the section itself is still
     to be written.
- Citations that did check out at this base: `_send_with_channels` in
  `transactional_mail.py` (cascade, strict/non-strict rule, `***@domain`
  masking); `gmail_token_maintenance.py` `_CONSENT_DAYS = 7`; the
  `EMAIL_CODE_COOLDOWN_SECONDS = 60` cooldown and the email-code routes in
  `auth_api.py`; the admin email-log routes in `admin_api.py` (max 20 per
  retry call); all eight named test files plus the schema test under
  `tests/unit/`; migration `0015_mail_deliveries.py`.
- Not verified: M07 to M12 ownership is not covered here (another page). The
  live mail probe (real inbox, SPF/DKIM state, spam placement) is untested
  and stays untested until run with the owner's accounts; this page claims
  nothing about it. Free tier only; the builder never merges and never
  deploys.
