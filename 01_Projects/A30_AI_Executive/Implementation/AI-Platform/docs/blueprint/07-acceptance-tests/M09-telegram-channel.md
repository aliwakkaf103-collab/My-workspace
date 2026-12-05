# Acceptance tests M09: Telegram channel

Source: `04-sections/M09-telegram-channel/HANDOFF.md`, "Acceptance criteria" 1 to 6. The plan makes Telegram itself an owner decision (`docs/POST_V1_PLAN.md`, "Decisions that are the owner's"); do not build until he says yes.

| # | Criterion | Proof | Test file | How it is checked |
|---|---|---|---|---|
| 1 | Message from an unlinked chat is refused; nothing stored | unit | Proposed: `tests/unit/test_telegram_link_m9.py` | Fake update from an unknown chat id; assert refusal and zero rows written. |
| 2 | Webhook without the right secret header is rejected before parsing | unit | Proposed: `tests/unit/test_telegram_webhook_m9.py` | Missing and wrong header give rejection; malformed body with a wrong header never reaches the parser. Compare the secret in constant time. |
| 3 | Link code works once, expires, wrong code rate limited | unit | Proposed: `test_telegram_link_m9.py` | Injected `now`: use, reuse (fails), after expiry (fails), N wrong codes (rate limited). |
| 4 | Linked chat gets a reply matching the web reply for the same prompt; usage row recorded | unit | Proposed: `test_telegram_webhook_m9.py` | Fake model provider and injected HTTP sender; compare reply text with the web path; assert one usage row. |
| 5 | Unlink stops replies immediately | unit | Proposed: `test_telegram_link_m9.py` | Link, unlink, send; expect refusal on the very next update. |
| 6 | Real Telegram round trip with the owner's bot | owner | none | Owner's bot and token (never printed). If not done, the report says untested. |

Add a cross-tenant row: a chat linked in tenant A is not usable by tenant B (Proposed, same files).

Not verified: no M09 code exists at the base SHA that was inspected for this page.
