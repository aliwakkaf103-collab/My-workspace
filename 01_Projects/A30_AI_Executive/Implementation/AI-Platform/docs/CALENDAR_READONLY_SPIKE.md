# G07 — Calendar read-only integration spike

Goal: answer, with the smallest possible code, whether the platform can read
the owner's Google Calendar over the existing OAuth machinery, and what it
would take to surface "today's schedule" in chat. **Read-only by design**: no
calendar writes are in scope.

## Findings

1. **Auth machinery is already there.** The integrations flow
   (`/api/v1/integrations/connect` + `/callback`) stores encrypted access and
   refresh tokens in `oauth_tokens` per provider, and
   `app/services/transactional_mail.py` already refreshes expired Google access
   tokens (`_refresh_gmail_token`). A calendar connection is the same shape
   with a different scope: `https://www.googleapis.com/auth/calendar.readonly`.
2. **Provider registry gates scopes.** `GET /api/v1/integrations/providers`
   lists allowed providers/scopes. Adding the calendar.readonly scope to the
   google provider's allowed set is the one-line enablement.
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

Proceed: add `calendar.readonly` to the google provider's allowed scopes behind
an env flag (`A30_CALENDAR_SCOPE=on`), reconnect once, and let chat ground "my
day" answers with `list_upcoming_events`. Cost: one scope line + one reconnect.
