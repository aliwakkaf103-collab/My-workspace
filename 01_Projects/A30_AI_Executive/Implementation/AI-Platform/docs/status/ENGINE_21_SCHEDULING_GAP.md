# Engine 21 scheduling gap

Status date: 2026-12-05. Engine 21 (Scheduling, Calendar & Time
Intelligence) is **not built**. `MASTER_PLAN_FULL_VERSION.md` section 9
lists it among the 5 engines with no code (10, 13, 21, 23, 24), and
`docs/status/ENGINES_STATUS.md` lists it as "None". Checked against the
code at base commit 39aaf91, in
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/`.

## As designed

`01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`, section 3, row 21:

> **21 Scheduling, Calendar & Time Intelligence** — Time zones, calendar
> operations, recurrence, reminders, scheduling windows, and deadline
> awareness.

The design also puts "durable task scheduling" in the A30 Cloud Brain
(section 6). That is infrastructure scheduling (tasks persisted and run);
it is not the user-facing scheduling intelligence row 21 describes — no
module in the repo implements row 21 as named.

## Code today

There is no scheduling engine. What exists is one read-only calendar
probe plus fragments that belong to other engines:

- **No scheduling module.** A file-name search of the implementation tree
  at 39aaf91 returns nothing for `schedul`, `reminder`, `recurr`, or
  `timezone`. No module implements recurrence, reminders, scheduling
  windows, or deadline awareness as engine 21 defines them.
- **Calendar access is a read-only spike only.**
  `apps/api/app/services/calendar_readonly.py` (107 lines) implements the
  G07 spike from `docs/CALENDAR_READONLY_SPIKE.md`:
  - `calendar_connection_token` (line 26) — access token of a live Google
    connection whose scopes include `calendar.readonly`, reusing the Gmail
    token-refresh path (`_refresh_gmail_token`).
  - `list_upcoming_events` (line 67) — primary-calendar events for the
    next N hours (defaults `hours_ahead=24`, `max_results=10`),
    normalized to id, summary, start, end, location. Read-only; never
    raises, returns `[]` on any failure.
  - Covered by `tests/unit/test_calendar_readonly_spike.py`.
- **The spike is not wired into anything.** Zero matches for "calendar"
  in live `apps/api/app/main.py` (5,748 lines) at 39aaf91, and no endpoint
  in `docs/API_ENDPOINTS.generated.md` mentions calendar, scheduling,
  reminders, recurrence, or time zones. The probe is not called from chat,
  sync, or any UI. This matches the spike doc's own status line: "spike
  only — the probe module exists but is not wired into chat, sync, or
  any UI."
- **The OAuth machinery the spike needs already exists.** The Google
  provider's allowed scopes already include
  `https://www.googleapis.com/auth/calendar.readonly`
  (`packages/providers/providers/oauth.py:43`), and the connect endpoint
  accepts caller-supplied scopes (`apps/api/app/main.py:5224`; callback
  storing encrypted tokens at `5397`). No code change is needed to
  request the scope — only a reconnect requesting it. The
  `A30_CALENDAR_SCOPE=on` env flag proposed earlier was not found in
  `oauth.py`, `main.py`, or `calendar_readonly.py` at this base; do not
  rely on it. Source for the flag check: this page's own verification;
  see also `docs/CALENDAR_READONLY_SPIKE.md`.
- **Time zones: no user-facing handling.** The only `timezone` matches in
  `apps/api/app/main.py` are stdlib `datetime.timezone` uses for token
  expiry (for example lines 605, 817-818, 1243-1248). There is no
  user time-zone setting, conversion, or display module.
- **Related fragments that are NOT engine 21:**
  - Task deadlines belong to engine 03 (Task Lifecycle Manager):
    `deadline_at` is a task field (`apps/api/app/main.py:2562, 2577`).
    A task due date is not recurrence, reminders, or calendar awareness.
  - Jobs that run on a clock belong to operations/monitoring, not to
    scheduling intelligence: the daily uptime monitor (cron
    `23 5 * * *`), the daily credential sweep, and the 6-hour Gmail
    token maintenance — see `docs/handover/FREE_TIER_EXPIRY_CALENDAR.md`,
    "Recurring checks and jobs". The daily digest is built and the
    monitors are off in production (master plan section 2); both are
    engines 08/16 territory.
  - `docs/handover/FREE_TIER_EXPIRY_CALENDAR.md` is a doc listing
    free-tier expiry dates, not scheduling code.

## What does NOT exist

- No calendar write operations (create, edit, or delete events). The
  spike is read-only by design.
- No recurrence (repeating events or rules).
- No reminders (no reminder store, no reminder delivery, no reminder
  route).
- No scheduling windows (no "find a free slot" or availability logic).
- No deadline awareness beyond the task `deadline_at` field (engine 03).
- No "today" view: no "my day" answer in chat and no today card in the
  web app.
- No sync of calendar facts into memory. The spike doc records this as
  an undecided privacy question: whether calendar facts belong in memory
  or are fetched live at chat time.
- No multi-calendar support: the spike reads the primary calendar only.

## Smallest first slice that could be built free

In order; each step uses only the existing free tier and the existing
Google OAuth connection — no new paid service, no new provider.

1. **Reconnect once, requesting `calendar.readonly`.** No code change:
   the scope is already in the allowed set (`oauth.py:43`) and the
   connect endpoint passes caller-supplied scopes through
   (`main.py:5224`). Cost: one reconnect. Note the consent friction the
   spike doc records: `calendar.readonly` is a sensitive scope, and on
   a Testing-mode consent screen the 7-day refresh-token expiry applies
   (see `docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md`).
2. **Ground "my day" answers in chat with `list_upcoming_events`.**
   Wire the existing probe module into chat grounding only — read-only,
   primary calendar, next 24 hours. This is the slice the spike doc
   recommends, and it needs no new module: the fetch, normalization,
   and failure behaviour already exist and are tested.
3. **A "today" card in the web app** showing the same read-only list, only
   after step 2 is accepted. The spike doc places this in lane C.

Explicitly NOT in the first slice (each needs its own owner decision):

- Calendar writes — needs an approval policy and a write scope, which
  is a separate consent decision.
- Reminders — needs a reminder store, a worker tick that fires them,
  and a delivery channel; none exists.
- Recurrence — needs a rule model and an expansion rule; none exists.
- Syncing calendar facts into memory — the spike doc leaves this open
  on privacy grounds; the owner decides first whether calendar facts
  belong in memory or are fetched live.
- Multi-calendar support — primary calendar only until a user asks
  otherwise (spike doc).

## Sources checked at base 39aaf91

- `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md` section 3,
  row 21 (design); section 6 (Cloud Brain durable task scheduling).
- `01_Projects/A30_AI_Executive/MASTER_PLAN_FULL_VERSION.md`
  section 9 (engines with no code: 10, 13, 21, 23, 24).
- `docs/status/ENGINES_STATUS.md`, engine 21 row ("None").
- `docs/CALENDAR_READONLY_SPIKE.md` (spike findings, status, and open
  items; re-checked, still accurate at this base).
- `apps/api/app/services/calendar_readonly.py` (107 lines; functions at
  lines 26 and 67; defaults `hours_ahead=24`, `max_results=10`).
- `tests/unit/test_calendar_readonly_spike.py` (spike behaviour tests).
- `apps/api/app/main.py` (5,748 lines; greps: zero "calendar", zero
  "reminder", zero "recurr"; `timezone` only stdlib expiry use;
  `deadline_at` at lines 2562, 2577; connect/callback at 5224, 5397).
- `docs/API_ENDPOINTS.generated.md` (no calendar/scheduling/reminder/
  recurrence/time-zone endpoint).
- `packages/providers/providers/oauth.py` (calendar.readonly in
  `GOOGLE_CONFIG.allowed_scopes`, line 43).
- `docs/handover/FREE_TIER_EXPIRY_CALENDAR.md` (recurring jobs table;
  a dates doc, not scheduling code).
- Implementation tree listing at 39aaf91 via the GitHub API (file-name
  searches for `schedul`, `calendar`, `reminder`, `recurr`, `timezone`,
  `deadline`).

## Review notes (2026-12-05)

- The engine-10 gap page (`docs/status/ENGINE_10_EVALUATION_GAP.md`,
  batch 10 task 351) does not exist at base 39aaf91 — it is a new page
  in the same batch, built in parallel. This page follows the structure
  task 351 states ("as designed in MASTER_ARCHITECTURE.md versus code
  today; list the smallest first slice that could be built free") in
  the style of the existing status pages (for example
  `docs/status/ACCOUNT_DELETION_STATUS.md`).
- The "no code" claim was verified independently for this page (tree
  search plus greps above at 39aaf91), not copied from
  `ENGINES_STATUS.md` or the master plan. Both agree with the result.
- Not verified: a content-level search of `apps/web/src` for
  calendar/scheduling mentions — only file names were searched, and
  GitHub code search needs authentication, so a stray string in web
  code cannot be ruled out from this docs-only task. No scheduling UI
  was found by file name.
- Not verified: whether any live Google connection already holds the
  `calendar.readonly` scope — that needs a live connection/token check,
  outside this docs-only task (same open item as the spike doc).
- No Arabic copy is in this file, so no Arabic wording decision arose.
  Western digits throughout.
