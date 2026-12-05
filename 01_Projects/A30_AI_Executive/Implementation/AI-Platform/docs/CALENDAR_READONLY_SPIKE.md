# G07 — Calendar read-only integration spike

Goal: answer, with the smallest possible code, whether the platform can read
the owner's Google Calendar over the existing OAuth machinery, and what it
would take to surface "today's schedule" in chat. **Read-only by design**: no
calendar writes are in scope.

**Status (2026-12-05): spike only — the probe module exists but is not wired into chat, sync, or any UI. Nothing in this doc is built yet.**

## Findings

1. **Auth machinery is already there.** The integrations flow
   (`/api/v1/integrations/connect` + `/callback`) stores encrypted access and
   refresh tokens in `oauth_tokens` per provider, and
   `app/services/transactional_mail.py` already refreshes expired Google access
   tokens (`_refresh_gmail_token`). A calendar connection is the same shape
   with a different scope: `https://www.googleapis.com/auth/calendar.readonly`.
2. **Provider registry gates scopes.** `GET /api/v1/integrations/providers`
   lists allowed providers/scopes. Adding the calendar.readonly scope to the
   google provider's allowed set — it is already there
   (`packages/providers/providers/oauth.py:43`) — so the enablement is
   requesting it at connect time, not adding it.
3. **The API call itself is trivial**: `GET
   https://www.googleapis.com/calendar/v3/calendars/primary/events?timeMin=...&timeMax=...&singleEvents=true`
   with the access token, same urllib pattern as the Gmail send.
4. **Consent friction is the real cost.** `calendar.readonly` is a sensitive
   scope; on a Testing-mode consent screen every new scope needs re-consent and
   the 7-day refresh-token expiry applies (see GOOGLE_OAUTH_PUBLISH_CHECKLIST.md).
   Bundling it with the Gmail connection means one reconnect when tokens die.

## Probe code

`apps/api/app/services/calendar_readonly.py` implements the spike:

- `calendar_connection_token(conn)` — access token of a live google connection
  whose scopes include calendar.readonly (same vault lookup as Gmail).
- `list_upcoming_events(conn, *, hours_ahead)` — fetches primary-calendar
  events for the next N hours, returns a normalized list
  (id, summary, start, end, location). Read-only; never raises, returns []
  with a logged reason on any failure (no connection, expired grant, API error).

Deliberately **not** built (post-spike decisions):

- No scheduled sync into memory_items: decide first whether calendar facts
  belong in memory (privacy) or are fetched live at chat time.
- No web UI: a "today" card belongs to lane C after the spike is accepted.
- No multi-calendar support: primary calendar only until a user asks otherwise.

## Recommendation

Proceed: `calendar.readonly` is already in the google provider's allowed
scopes (`packages/providers/providers/oauth.py:43`), and the connect endpoint
accepts caller-supplied scopes (`apps/api/app/main.py:5224`), so no code
change is needed — reconnect once requesting the scope, and let chat ground
"my day" answers with `list_upcoming_events`. (The `A30_CALENDAR_SCOPE=on`
env flag proposed earlier was not found in `oauth.py`, `main.py`,
`calendar_readonly.py`, or `transactional_mail.py`; do not rely on it.)
Cost: one reconnect.

## Review notes (2026-12-05)

Checked live against main (raw.githubusercontent.com, 2026-12-05). No Arabic
wording in this file; `apps/web/src/i18n/arCopy.test.ts` was read first per
task rules (tanwin-then-alef ًا, never اً; sfStep2 has no "(manifest)") — no
Arabic change needed.

Verified — no change:

- Finding 1: `POST /api/v1/integrations/connect` and `POST
  /api/v1/integrations/callback` exist in live `apps/api/app/main.py`
  (lines 5224, 5397); the callback stores `encrypt_secret` tokens in
  `oauth_tokens`. `_refresh_gmail_token` exists in live
  `apps/api/app/services/transactional_mail.py:46`, and
  `calendar_connection_token` reuses it
  (`apps/api/app/services/calendar_readonly.py:26`).
- Finding 3: `CALENDAR_EVENTS_URL` and the `urllib` request pattern match
  the Gmail send in `transactional_mail.py:185-193`.
- Finding 4: the 7-day Testing-mode refresh-token expiry is confirmed by
  `docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md` (lines 4, 15); sensitive-scope
  review of 3–7 days is on line 38.
- Probe code: `calendar_connection_token` and `list_upcoming_events` exist
  in live `apps/api/app/services/calendar_readonly.py` (lines 26, 67);
  `list_upcoming_events` returns `[]` and never raises, and normalizes to
  id, summary, start, end, location as written. Defaults
  (`hours_ahead=24`, `max_results=10`) are not stated in the doc; left
  as-is, no claim to correct.

Correction — finding 2 is stale (checked source: live
`packages/providers/providers/oauth.py:39-47`):

- `https://www.googleapis.com/auth/calendar.readonly` is already in
  `GOOGLE_CONFIG.allowed_scopes` (line 43). "Adding the calendar.readonly
  scope to the google provider's allowed set is the one-line enablement"
  is no longer true — that step is already done. The remaining step is
  requesting the scope at connect time (i.e. a reconnect), not adding it
  to the allowed set.
- Same for the Recommendation: the `A30_CALENDAR_SCOPE=on` env flag was
  not found in live `oauth.py`, `main.py`, `calendar_readonly.py`, or
  `transactional_mail.py` (checked 2026-12-05). GitHub code search needs
  authentication, so repo-wide absence of the flag is not confirmed —
  the lead should confirm whether the flag exists anywhere else before
  relying on it.

Open items:

- The probe module is not referenced in live `apps/api/app/main.py`
  (checked 2026-12-05) — consistent with "spike only, not built", and
  now recorded in the status line above.
- Whether the scope is actually requested at connect time today (i.e.
  whether any live Google connection already holds `calendar.readonly`)
  was not verified — it needs a live connection/token check, which is
  outside this docs-only task.

Second pass (2026-12-05, base 3211453d — re-verified against live main;
first-pass notes above re-checked, all still accurate):

Verified — no change:

- Finding 1, callback storage: `POST /api/v1/integrations/callback`
  (`apps/api/app/main.py:5397`) inserts encrypted tokens into `oauth_tokens`
  with `encrypt_secret` (main.py ~5443-5454), as the doc states.
- Finding 2, corrected in the body above: `calendar.readonly` is in
  `GOOGLE_CONFIG.allowed_scopes` (`packages/providers/providers/oauth.py:43`),
  and the connect endpoint passes caller-supplied scopes straight through —
  `body.scopes` → `validate_request` → `build_authorization_url`
  (`apps/api/app/main.py:5224-5256`; scope gate at
  `packages/providers/providers/oauth.py:107-115`). The scope is requestable
  today with no code change; a reconnect requesting it is the only step.
- Finding 3: the code sends two query params the doc's URL omits
  (`orderBy=startTime`, `maxResults`) alongside `timeMin`, `timeMax`,
  `singleEvents` (`apps/api/app/services/calendar_readonly.py:73-84`); the
  doc's URL is not wrong, just incomplete — left as-is.
- Status line: still true — zero matches for "calendar" in live
  `apps/api/app/main.py`, so the probe is still not wired into chat, sync,
  or any UI.
- `A30_CALENDAR_SCOPE` flag: still absent from `oauth.py`, `main.py`,
  `calendar_readonly.py`, and `transactional_mail.py` at this HEAD.
  Repo-wide absence still unconfirmed (GitHub code search needs auth).

Corrections made in this pass (body text, not just notes):

- Finding 2 and the Recommendation no longer say the scope must be added
  to the allowed set — that step is already done (source above).
- Recommendation no longer presents `A30_CALENDAR_SCOPE=on` as the
  mechanism — the flag was not found in the four checked files.

Minor note on the first pass: the checklist citation "lines 4, 15" for the
7-day expiry — line 4 states it; line 15 lists scopes requested, and the
7-day risk is restated at line 16 of
`docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md`. The claim itself stands.

Open items (carried over, unchanged):

- Whether any live Google connection already holds `calendar.readonly`
  still not verified — needs a live connection/token check, outside this
  docs-only task.
