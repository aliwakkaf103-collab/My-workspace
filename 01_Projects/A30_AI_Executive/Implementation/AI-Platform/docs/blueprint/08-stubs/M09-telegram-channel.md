# Stubs for M09 Telegram channel

Base `origin/main` `2b65507a`. See [README](README.md) for what a stub is. Section: [M09 HANDOFF](../04-sections/M09-telegram-channel/HANDOFF.md).

| Missing dependency | Stub | Replaced by | Tested in |
|---|---|---|---|
| Telegram Bot API (outbound send) | a fake client class that records `send_message` calls in a list | the real HTTP client with the bot credential from the environment (name only, never committed) | `tests/unit/test_telegram_channel_m9.py` (proposed) |
| Telegram calling the webhook | a test posts a JSON update straight to `POST /api/v1/channels/telegram/webhook`, once with the right secret header and once with a wrong or missing one | Telegram itself | same file; wrong header must not reach body parsing |
| Model reply | `MockModelProvider` through the normal chat reply path | the real provider | same file |
| Link code | a code created through the new route, with expiry shifted by passing a clock | same | same file |
| Unlinked chat | a chat id with no link row; expect the fixed refusal and no conversation row | same | same file |

## Not verified

The Telegram webhook header name and secret handling were not looked up. Nothing was checked against the Telegram Bot API docs. The library choice (aiogram or python-telegram-bot) is open in POST_V1_PLAN.
