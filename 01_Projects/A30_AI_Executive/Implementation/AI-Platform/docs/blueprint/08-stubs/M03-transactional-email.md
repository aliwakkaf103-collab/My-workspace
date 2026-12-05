# Stubs M03: transactional email

Source: `04-sections/M03-transactional-email/HANDOFF.md`. Existing tests use injectable send functions; keep that pattern.

## Existing tests to keep green
`test_mail_deliveries_schema.py`, `test_mail_rate_guard.py`, `test_mail_retry_backoff.py`, `test_mail_retry_bad_env.py`, `test_mail_templates.py`, `test_password_reset_gmail_channel.py`, `test_gmail_forced_refresh.py`, `test_gmail_token_maintenance.py`, `test_welcome_email.py` (all under `tests/unit/`).

## New test stubs
| Name | Asserts | Fakes |
|---|---|---|
| `test_reset_link_uses_public_app_url` | The reset link in the message body starts with `PUBLIC_APP_URL`. | Fake sender that captures the body. |
| `test_forced_failure_records_failed_row` | With the channel disabled, a `mail_deliveries` row has status `failed` and an error. | Fake recorder for `_record_mail_delivery`. |
| `test_admin_retry_requeues_failed` | The admin retry route re-queues the failed row. | Fake queue. |
| `test_log_channel_masks_local_part` | The log channel prints `***@domain` and never the local part (`_send_with_channels`). | Capturing logger. |
| `test_error_mapping_for_new_channel_rule` | Any new channel rule maps to the documented error code. | Fake sender raising. |

## Fakes and injection points
Fake send functions per channel, fake recorder, capturing logger. No real SMTP or Resend call in any test.

## Not stubbable
Inbox arrival, the working link, login-code delivery within the cooldown, spam placement, and SPF and DKIM state. They need the owner's sending domain and DNS. Record each as live or untested. The Gmail channel's refresh token can expire after 7 days in Google "Testing" consent mode (`gmail_token_maintenance.py:29`, per the handoff).

## Not verified
Test file contents were not re-read; the new names are proposals.
