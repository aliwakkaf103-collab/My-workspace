# 09 Ownership: M09 Telegram channel

Base `94e6466` on `main`. Built only from the "Files it owns", "Files it must not touch" and "Data it owns" headings of [../04-sections/M09-telegram-channel/HANDOFF.md](../04-sections/M09-telegram-channel/HANDOFF.md) (the HANDOFF stays the source), checked against the repo tree at the base commit. Milestone text: `docs/POST_V1_PLAN.md` M9 (4 to 7 days, Telegram first, WhatsApp out of scope). If the HANDOFF changes, this page is stale: the HANDOFF wins. Nothing was run. Line numbers are not used because they drift.

## Status at this base: already built on main, under different paths than the HANDOFF's "New" list

The HANDOFF was written when no Telegram code existed. At base `94e6466` the milestone is already built on `main` — so the "Files it owns" below are existing files M09 owns, not files to create. The one exception is the `docs/dev/api/` page, which still does not exist (see "Files it owns").

- The module is the flat `apps/api/app/telegram_channel.py`, **not** `apps/api/app/channels/telegram.py` (that path does not exist at base; do not create it as a duplicate). It registers the routes in `register_telegram` (`apps/api/app/telegram_channel.py:54`), reads the two env names in `_bot_token` / `_secret` (`telegram_channel.py:61-66`), verifies the secret header in `secret_ok` (`telegram_channel.py:166`), and handles updates in `process_update` (`telegram_channel.py:200`).
- The migration is `migrations/versions/0046_telegram_channel.py` (revision `0046_telegram_channel`, down_revision `0045_monitors`). Migrations head at this base is `0050_opportunity_sheets.py`.
- The test file is `tests/unit/test_telegram_channel_m9.py` (16 test methods, listed not run).
- The milestone doc is `docs/TELEGRAM_M9.md` (status line: "Built and unit-gated. A real Telegram round trip needs a bot token from BotFather and is NOT live-probed until that is done").
- The "one registration line" narrow edit in `main.py` has already landed: `main.py:108` imports `register_telegram` from `app.telegram_channel`, `main.py:444` calls it.
- `openapi.yaml` already lists all four Telegram routes (`/api/v1/channels/telegram/link-code`, `/link`, `/link` DELETE, `/webhook/{tenant_slug}`).

Two HANDOFF citations are stale at this base and are corrected here (the code wins):

- The shared chat path is **not** `post_message` / `_generate_chat_reply` in `main.py` — neither name occurs in `main.py` at base. Linked chats go through `_post_message` from `app.conversations_api`, imported lazily at `telegram_channel.py:280` (`docs/TELEGRAM_M9.md` says the same).
- The injectable-HTTP-sender pattern file is `apps/api/app/services/google_signin.py`, not `apps/api/app/google_signin.py`. `record_audit_event` is imported from `app.helpers` (`telegram_channel.py:29`), not defined in `main.py`.

## Data it owns

- Tables `telegram_links` (tenant id, user id, Telegram chat id, `conversation_id`, `created_at`, `revoked_at`) and `telegram_link_codes` (tenant id, user id, `code_hash`, `expires_at`, `used_at`, `created_at`), both created by `migrations/versions/0046_telegram_channel.py` with `ENABLE` + `FORCE ROW LEVEL SECURITY` and a `tenant_isolation` policy on `app.tenant_id`. The link code is stored only as a hash (`telegram_channel.py:144-146`, modelled on `device_pairing_codes` in `apps/api/app/device_pairing.py:93-97`); a code works once, expires, and a new code voids older unused ones.
- Telegram message text is private data: it lands only in the normal conversations tables, in a conversation titled "Telegram", with the same retention as web chat (`telegram_channel.py:279`, `_chat`; `docs/TELEGRAM_M9.md`).
- Reads, does not own: `users`, `tenants`, the conversations and usage tables written through the shared `_post_message` path.

## Files it owns

- `apps/api/app/telegram_channel.py` — exists at base (24,138 bytes). Routes: `POST /api/v1/channels/telegram/link-code` (`_link_code`, `telegram_channel.py:140`), `GET /api/v1/channels/telegram/link` (`_status`, `telegram_channel.py:153`), `DELETE /api/v1/channels/telegram/link` (`_unlink`, `telegram_channel.py:159`), `POST /api/v1/channels/telegram/webhook/{tenant_slug}` (`_webhook`, `telegram_channel.py:173`). Plain HTTPS to the Bot API, no library (`send_telegram_message`, `telegram_channel.py:69`).
- `migrations/versions/0046_telegram_channel.py` — exists at base. Additive only; a further M09 migration needs a number from the lead.
- `tests/unit/test_telegram_channel_m9.py` — exists at base (16 test methods, listed not run). Covers the HANDOFF's tests-first list: secret-header check, link-code single use and expiry, unlinked refusal, unlink, plus tenant isolation and duplicate-update handling.
- `docs/TELEGRAM_M9.md` — exists at base; the milestone doc.
- `docs/dev/api/` page for the module — **still missing at base** (no `telegram*` file exists under `docs/dev/api/`). This is the one owned item left to write; it follows the existing `docs/dev/api/` pages (for example `docs/dev/api/device_pairing.md`, `docs/dev/api/rate_limit.md`).
- Blueprint docs for the section: `docs/blueprint/04-sections/M09-telegram-channel/HANDOFF.md` (source), `docs/blueprint/07-acceptance-tests/M09-telegram-channel.md`, `docs/blueprint/08-stubs/M09-telegram-channel.md` — all exist at base.

## Files it must not touch

- `apps/api/app/security.py` (M09 reads `hash_token` from it, `telegram_channel.py:32` — read-only use, never edits), auth routes and cookies (`apps/api/app/auth_api.py`, `sessions_api.py`, `session_state_api.py`).
- Phone control (M01): `apps/api/app/device_pairing.py`, `apps/api/app/device_command_policy.py`. `device_pairing.py` is the pattern for hashed one-time codes (`create_pairing_code`, `device_pairing.py:83`) — copy the pattern, do not edit the file.
- Voice (M04): `apps/api/app/services/voice.py`. Email (M03): `apps/api/app/services/transactional_mail.py`, `apps/api/app/email.py`.
- `apps/api/app/main.py` except the one registration line, which has already landed (`main.py:444`). Any further `main.py` change needs the lead to ask for it.
- `apps/api/app/channels/telegram.py` — does not exist; do not create it. The flat `telegram_channel.py` is the module.
- WhatsApp: out of scope by the plan (`docs/POST_V1_PLAN.md` M9) — no WhatsApp code, no group chats, no inline mode, payments or file uploads.

## Shared files: nobody owns them, the lead reviews

All four verified to exist at base. M09 may not edit any of them inside its own patches. If M09 work needs a change to one, the builder sends it as a **separate small patch** (one file, one purpose, named for the shared file), the lead reviews it on its own, and the M09 patch rebases after it lands.

- `apps/api/app/main.py` — the only M09 touch so far is the already-landed registration line (`register_telegram(app)`, `main.py:444`). Further route registration goes in `telegram_channel.py` itself, not in `main.py`.
- `openapi.yaml` (AI-Platform root) — already lists the four Telegram routes. Any route-shape change needs a matching `openapi.yaml` update in a separate small patch; it is checked against the docs by `scripts/check_api_reference.py`.
- `apps/web/src/i18n/translations.ts` — the link-code web UI strings, if a web UI is added. No Telegram file exists under `apps/web/src/` at base, so any web UI is new work: strings go here in a separate small patch, not bundled with the API patch.
- `apps/web/src/styles/global.css` — any styling the link-code UI needs goes here in a separate small patch, not bundled with the API patch.

## Env names (names only)

`TELEGRAM_BOT_TOKEN`, `TELEGRAM_WEBHOOK_SECRET` — read in `telegram_channel.py:61-66`. Values only in the host dashboard, never in git. Documented in `docs/dev/ENV_VARS_REFERENCE.md` (exists at base). No other new env names.

## Overlaps that need a decision before two builders start

1. `openapi.yaml` and the settings UI: the combined ownership page (`../09-ownership-m07-m12.md`, gap 1) records that M07 and M08 cannot update `openapi.yaml` and are barred from `apps/web/`. For M09 that gap is closed on the routes side — the four routes are already in `openapi.yaml` — but the web side is still open: no Telegram UI exists under `apps/web/src/`, so whoever builds the link-code screen owns that follow-up, in separate small patches to the shared web files above.
2. Flat module vs `channels/` directory: the HANDOFF proposes `apps/api/app/channels/telegram.py`; the code on `main` is the flat `apps/api/app/telegram_channel.py` and `apps/api/app/channels/` does not exist. Rule: the flat module is canonical unless the lead says otherwise; do not create the `channels/` copy.
3. Shared chat path: M09 reuses `_post_message` from `app.conversations_api` (via `telegram_channel.py:280`). Any change to that shared path is not an M09 change — it needs the owner of the conversations code and the lead.

## Review notes (2026-12-07)

- The same ownership is already covered in substance in `docs/blueprint/09-ownership-m07-m12.md` (M09 section: new link table with RLS and a migration; new `apps/api/app/channels/telegram.py`, its test file and migration, a `docs/dev/api/` page; must not touch `security.py`, auth routes and cookies, phone control, voice and email modules, `main.py` except one registration line; env names `TELEGRAM_BOT_TOKEN`, `TELEGRAM_WEBHOOK_SECRET`). This per-milestone page is consistent with it and adds the verified-at-base paths; the HANDOFF stays the source. Where this page and the combined page differ (flat `telegram_channel.py` vs proposed `channels/telegram.py`; two link tables vs "one new link table"), this page follows the code on `main` at base `94e6466` and the difference is recorded here.
- The HANDOFF's "nothing exists yet" status line is stale: the module, migration `0046`, tests and `docs/TELEGRAM_M9.md` are on `main` at this base. The remaining owned work is the `docs/dev/api/` page and the live probe (a real Telegram round trip with the owner's bot — `docs/TELEGRAM_M9.md` status line says NOT live-probed; the probe needs a bot token from BotFather, per the HANDOFF acceptance criterion 6).
- A dependency decision is still open from the HANDOFF: aiogram (MIT) or python-telegram-bot (LGPL-3.0) needs the lead's approval first; plain HTTPS to the Bot API (what the code does today) needs no library.
- Acceptance criteria 1–5 are covered by the 16 tests in `tests/unit/test_telegram_channel_m9.py` (listed, not run); criterion 6 (live round trip) is untested at this base.

## Not verified

- No tests were run and no live probe was done for this page; test names are listed from the file, not executed. Every claim here is code-only or docs-only.
- Whether the HANDOFF's "must not touch" list conflicts with its own "build" list beyond the two stale citations corrected above was not checked line by line.
- The `docs/dev/api/` page for the module does not exist yet, so its filename is not fixed here.
