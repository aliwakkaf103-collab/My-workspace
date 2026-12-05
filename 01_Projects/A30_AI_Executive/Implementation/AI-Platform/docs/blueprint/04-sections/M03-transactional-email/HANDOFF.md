# M03 Handoff: transactional email really sends

Source: `docs/POST_V1_PLAN.md` M3 (2 to 4 days, mostly setup with the owner). Mostly console and DNS work; the code already has the channels.

## Scope

- Get a login code, a password reset and a welcome email into a real inbox through a channel that works on the free tier.
- Verify the cascade `gmail -> smtp -> log` end to end and record which channel carried each mail (`_send_with_channels`, `apps/api/app/services/transactional_mail.py:292`).
- Document the sender domain setup (SPF, DKIM) with the owner's accounts.

## Out of scope

- Buying a domain or any paid plan (money; needs the owner's explicit word, `docs/POST_V1_PLAN.md` open items).
- Marketing or bulk mail.
- Nicer HTML templates (react-email is optional later).

## Interface contracts

Shared envelope, auth, roles and error codes: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [data-models](../../03-contracts/data-models.md), [events-and-queue](../../03-contracts/events-and-queue.md), [env-names](../../03-contracts/env-names.md), [error-codes](../../03-contracts/error-codes.md).

Python entry points in `transactional_mail.py`: `deliver_login_code`, `deliver_password_reset`, `deliver_welcome_email`, `reset_delivery_configured` (true if SMTP is configured or the owner's Gmail token exists), `check_mail_rate_guard`, `send_with_retry`. Each delivery returns the channel used: `gmail`, `smtp` or `log`.

Failure rules: strict mails (login and registration codes) raise in staging and production when no channel works; non-strict mails (welcome, digest) fall back to `log` and never raise (`_send_with_channels` docstring). Password reset without any channel returns 503 `SERVICE_UNAVAILABLE` "Password reset email delivery is not configured" (`apps/api/app/main.py:1425`).

Routes that trigger mail: `POST /api/v1/auth/email-code/request` (60 s cooldown, `EMAIL_CODE_COOLDOWN_SECONDS`), `POST /api/v1/auth/register/code`, `POST /api/v1/auth/password-reset/request` (always 202, so it is not an account oracle), admin `GET /api/v1/admin/email-log` and `POST /api/v1/admin/email-log/retry-failed` (max 20 per call).

## Data it owns

Table `mail_deliveries` (recipient, kind, channel, status, error, created_at). Written by `_record_mail_delivery` in `main.py:781`. Tests: `test_mail_deliveries_schema.py`.

## Env names (names only)

`A30_MAIL_FROM`, `PUBLIC_APP_URL`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM_EMAIL`, `SMTP_STARTTLS`, `SMTP_USE_SSL`, `A30_MAIL_RETRY_BASE_DELAY`, `A30_GMAIL_EXPIRY_WARN_DAYS`, `A30_GMAIL_MAINTENANCE_INTERVAL_SECONDS`, `A30_DIGEST_TO`. Defaults are in `docs/dev/ENV_VARS_REFERENCE.md`. Values go only in the Render dashboard, never in git.

## Files it owns

- `apps/api/app/services/transactional_mail.py`, `apps/api/app/email.py`, `apps/api/app/services/mail_templates.py`
- `apps/api/app/services/gmail_token_maintenance.py` (see `docs/dev/services/gmail_token_maintenance.md`)
- `docs/OPERATOR_RUNBOOK.md` mail section (docs only)
- Tests: `test_mail_rate_guard.py`, `test_mail_retry_backoff.py`, `test_mail_retry_bad_env.py`, `test_mail_templates.py`, `test_password_reset_gmail_channel.py`, `test_gmail_forced_refresh.py`, `test_gmail_token_maintenance.py`, `test_welcome_email.py`

## Files it must not touch

- `apps/api/app/security.py` and the token or code hashing.
- The rate limiters (`docs/dev/api/rate_limit.md`); the mail guard is separate.
- Android code (M1, M2) and voice code (M4).

## Acceptance criteria

1. A password reset request for a real owner address arrives in the inbox, with a working link built from `PUBLIC_APP_URL`; evidence is the `mail_deliveries` row (channel, status `sent`) plus the inbox check by the owner.
2. A login code arrives within the cooldown rules and verifies.
3. A forced failure (channel disabled) produces a `failed` row and the admin retry route re-queues it.
4. Spam placement is checked and reported honestly; SPF and DKIM state is recorded as live, or untested.
5. No secret or address appears in logs: the log channel masks the local part (`***@domain`, `_send_with_channels`).

## Tests first

Add a failing test for any new channel rule or error mapping before editing, using the injectable send functions in the existing tests. The live probe is a separate step run with the owner's accounts, after the unit tests pass.

## Risks

- Needs a sending domain the owner controls plus DNS records; shared-domain free tiers land in spam (`docs/POST_V1_PLAN.md` M3 risks).
- Google "Testing" consent mode expires the Gmail refresh token after 7 days, which kills the gmail channel until reconnect (`gmail_token_maintenance.py:29`).
- The free quota for the recommended sender must be re-verified at setup; the plan's figure is from 2026-12-01.

## How to deliver patches back

- Work on a branch named `b7/<section>-<topic>` cut from a named base commit on origin/main (state the base sha in the report).
- Deliver `git format-patch <base>` output as attachments, with branch, commit id, what changed, and the gate result.
- Our gate runs before anything lands: the section's tests, `tests/unit/test_docs_b7.py` for docs, and a live probe where the section asks for one. The patch is applied with `git am` by the lead only.
- The builder never merges and never deploys. Free tier only. Report what was not run, and label every claim live, emulator, code-only or untested.
- Shared contracts live in the sibling Front 2 documents. This section links to them by name and does not redefine them: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [data-models](../../03-contracts/data-models.md), [events-and-queue](../../03-contracts/events-and-queue.md), [env-names](../../03-contracts/env-names.md), [error-codes](../../03-contracts/error-codes.md). If a contract file disagrees with the code cited here, the code wins and the disagreement goes in the cover note.
