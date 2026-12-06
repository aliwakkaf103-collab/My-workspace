# M09 Handoff: a second chat channel, Telegram first

Source: `docs/POST_V1_PLAN.md` M9 (4 to 7 days). Code status: nothing exists yet. A search of `apps`, `packages` and `docs` finds Telegram only in the plan and in `../../../../../../../../03_Archive/A30_AI_Executive/docs-history/WAVE9_CANDIDATES.md`. This is a new build.

## Scope

- Talk to A30 from Telegram, linked to the owner's account, through the same chat pipeline as the web (`post_message` in `apps/api/app/main.py`).
- A safe link flow: the web user creates a one-time link code, sends it to the bot, the server binds the Telegram chat id to that user.
- Messages from unlinked chats get a fixed refusal and are never processed.

## Out of scope

- WhatsApp (no free official API for personal-assistant use; stays out until the owner decides, `docs/POST_V1_PLAN.md` M9).
- Group chats, inline mode, payments, file uploads.
- Any action that skips the approval rules: Telegram messages go through the same permission and approval checks as web chat.

## Interface contracts

Shared envelope, auth, roles and error codes: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [data-models](../../03-contracts/data-models.md), [events-and-queue](../../03-contracts/events-and-queue.md), [env-names](../../03-contracts/env-names.md), [error-codes](../../03-contracts/error-codes.md).

New, to propose in the first patch as a docs change, then implement:

| Route | Shape |
|---|---|
| `POST /api/v1/channels/telegram/link-code` | session user; returns a one-time code, short expiry, stored hashed (model it on `device_pairing_codes` in `apps/api/app/device_pairing.py`). |
| `POST /api/v1/channels/telegram/webhook` | called by Telegram; must verify the secret-token header before reading the body; always answers 200 quickly. |
| `DELETE /api/v1/channels/telegram/link` | unlink; session user. |

Replies reuse the chat reply path (`_generate_chat_reply`, `main.py`) and the existing voice and usage accounting. Existing patterns to copy: hashed one-time codes and rate limits (`docs/dev/api/rate_limit.md`), audit events (`record_audit_event`).

## Data it owns

New table for the link (tenant id, user id, Telegram chat id, created_at, revoked_at) with tenant RLS like the other tenant tables, added by a new Alembic migration (`docs/dev/HOWTO_MIGRATIONS.md`). Telegram message text is private data: it lands only in the normal conversations tables, with the same retention (`conversation_retention`).

## Env names (names only)

New, to add to `docs/dev/ENV_VARS_REFERENCE.md` in the same patch as the code: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_WEBHOOK_SECRET`. Values only in the Render dashboard, never in git.

## Files it owns

- New: `apps/api/app/channels/telegram.py` (or one flat module), its test file, its migration.
- `docs/dev/api/` page for the new module.

## Files it must not touch

- `apps/api/app/security.py`, auth routes and cookies.
- Phone control, voice, email modules (M1 to M4).
- `apps/api/app/main.py` except one registration line the lead approves (same pattern as `register_wave8`).

## Acceptance criteria

1. A message from an unlinked chat is refused and nothing is stored.
2. A webhook call without the correct secret header is rejected before any parsing.
3. A link code works once, expires, and a wrong code is rate limited.
4. A linked chat gets a reply that matches the web reply for the same prompt, and the usage row is recorded.
5. Unlink stops replies immediately.
6. A real Telegram round trip is probed live with the owner's bot; if not done, the report says untested.

## Tests first

Write failing tests for: secret-header check, link code single use and expiry, unlinked refusal, unlink. Use an injectable HTTP sender so no test calls Telegram, as `google_signin.py` does for its network calls.

## Risks

- Linking a chat to the account must not weaken auth: the code is the only proof, so it must be short-lived and single use.
- Message history becomes another private-data store.
- aiogram (MIT) or python-telegram-bot (LGPL-3.0) is a dependency change that needs the lead's approval first; plain HTTPS to the Bot API needs no library.
- Telegram platform terms can change.

## How to deliver patches back

- Work on a branch named `b7/<section>-<topic>` cut from a named base commit on origin/main (state the base sha in the report).
- Deliver `git format-patch <base>` output as attachments, with branch, commit id, what changed, and the gate result.
- Our gate runs before anything lands: the section's tests, `tests/unit/test_docs_b7.py` for docs, and a live probe where the section asks for one. The patch is applied with `git am` by the lead only.
- The builder never merges and never deploys. Free tier only. Report what was not run, and label every claim live, emulator, code-only or untested.
- Shared contracts live in the sibling Front 2 documents. This section links to them by name and does not redefine them: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [data-models](../../03-contracts/data-models.md), [events-and-queue](../../03-contracts/events-and-queue.md), [env-names](../../03-contracts/env-names.md), [error-codes](../../03-contracts/error-codes.md). If a contract file disagrees with the code cited here, the code wins and the disagreement goes in the cover note.
