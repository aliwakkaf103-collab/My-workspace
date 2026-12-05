# Engine 21 gap — Scheduling, Calendar & Time Intelligence

Status date: 2026-12-05. Engine 21 (Scheduling, Calendar & Time
Intelligence) is **not built**. `docs/status/ENGINES_STATUS.md` lists it
as "None", and `01_Projects/A30_AI_Executive/MASTER_PLAN_FULL_VERSION.md`
section 9 lists it among the 5 engines with no code (10, 13, 21, 23, 24).
Checked against the code at current main HEAD
`a1c24ce079111cbe47aaf7873e7ae4a6cbf2652c`, in
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/`.

This page is the batch-12 gap page for engine 21 (branch
`muse/p12-engine-21-gap`). A batch-10 page already covers the same engine
at an older base: `docs/status/ENGINE_21_SCHEDULING_GAP.md` (base 39aaf91).
This page re-verifies the gaps against current main; it adds no plan and
no estimates.

## As designed

`01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`, section 3, row 21:

> **21 Scheduling, Calendar & Time Intelligence** — Time zones, calendar
> operations, recurrence, reminders, scheduling windows, and deadline
> awareness.

The design also puts "durable task scheduling" in the A30 Cloud Brain
(section 6). That is infrastructure scheduling (tasks persisted and run);
it is not the user-facing scheduling intelligence row 21 describes — no
module in the repo implements row 21 as named.

## What exists today

One read-only calendar probe, plus fragments that belong to other engines.
Nothing below schedules, reminds, or manages a calendar.

- **Calendar access is a read-only spike only.**
  `apps/api/app/services/calendar_readonly.py` (107 lines, unchanged
  since the batch-10 check):
  - `calendar_connection_token` (line 26) — access token of a live Google
    connection whose scopes include `calendar.readonly`, reusing the
    Gmail token-refresh path (`_refresh_gmail_token`).
  - `list_upcoming_events` (line 67) — primary-calendar events for the
    next N hours (defaults `hours_ahead=24`, `max_results=10`),
    normalized to id, summary, start, end, location. Read-only; never
    raises, returns `[]` on any failure.
  - Covered by `tests/unit/test_calendar_readonly_spike.py`.
  - See `docs/CALENDAR_READONLY_SPIKE.md`, whose status line (2026-12-05)
    still reads: "spike only — the probe module exists but is not wired
    into chat, sync, or any UI. Nothing in this doc is built yet."
- **The spike is not wired into anything.** Zero matches for "calendar"
  in live `apps/api/app/main.py` (5,796 lines) at this HEAD, and no
  endpoint in `docs/API_ENDPOINTS.generated.md` mentions calendar,
  scheduling, reminders, recurrence, or time zones. The probe is not
  called from chat, sync, or any UI.
- **The OAuth machinery the spike needs already exists.** The Google
  provider's allowed scopes already include
  `https://www.googleapis.com/auth/calendar.readonly`
  (`packages/providers/providers/oauth.py:43`), so no code change is
  needed to request the scope — only a reconnect requesting it. The
  `A30_CALENDAR_SCOPE=on` env flag proposed earlier was not found in
  `oauth.py`, `main.py`, or `calendar_readonly.py`; do not rely on it.
- **No scheduling module.** A file-name search of the implementation
  tree at this HEAD returns nothing for `schedul`, `reminder`, or
  `timezone`. `calendar` matches only the spike module, the spike doc,
  `docs/handover/FREE_TIER_EXPIRY_CALENDAR.md` (a doc listing free-tier
  expiry dates, not scheduling code), and the spike test. `recur`
  matches only `tests/unit/test_tool_gateway_secret_recursion.py`
  (unrelated — secret recursion, not recurrence).

## Gaps — what engine 21 would need that the code lacks

Each gap is a capability named in the row-21 design with no code behind
it at this HEAD.

- **No calendar write operations.** No code creates, edits, or deletes
  calendar events. The only calendar module is read-only by design.
- **No recurrence.** No repeating-event or recurrence-rule model, and no
  expansion of recurring events. The only `recur` file-name match is an
  unrelated test.
- **No reminders.** No reminder store, no reminder delivery, and no
  reminder route. The single "reminder" match in `main.py` (line 3267)
  is a regex inside the action-claim post-filter (`_ACTION_CLAIM_RE`):
  it detects chat replies that *claim* a reminder was set — it does not
  set one.
- **No scheduling windows.** No "find a free slot" or availability logic.
- **No deadline awareness.** No module watches deadlines or warns about
  them. The only deadline field is the task `deadline_at` column, which
  belongs to engine 03 (see below).
- **No time-zone handling for the user.** The only `timezone` matches in
  `main.py` are stdlib `datetime.timezone` uses for token expiry (for
  example lines 605, 817-818, 1243-1248). There is no user time-zone
  setting, conversion, or display module, and no `timezone` file exists
  in the tree.
- **No "today" view.** No "my day" answer in chat and no today card in
  the web app; nothing calls `list_upcoming_events` from chat, sync, or
  any UI.
- **No sync of calendar facts into memory.** The spike doc records this
  as an undecided privacy question: whether calendar facts belong in
  memory or are fetched live at chat time.
- **No multi-calendar support.** The spike reads the primary calendar
  only.

## Related fragments that are NOT engine 21

- **Task deadlines belong to engine 03** (Task Lifecycle Manager):
  `deadline_at` is a task field (`apps/api/app/main.py:2562, 2577`). A
  task due date is not recurrence, reminders, or calendar awareness.
- **Jobs that run on a clock belong to operations/monitoring**, not to
  scheduling intelligence: the daily uptime monitor, the daily
  credential sweep, and Gmail token maintenance — see
  `docs/handover/FREE_TIER_EXPIRY_CALENDAR.md`, "Recurring checks and
  jobs". Those are engines 08/16 territory.
- **The action-claim post-filter is not a reminder feature.** The
  `reminder is set` pattern at `main.py:3267` guards chat replies
  against false claims; it performs no scheduling.

## Sources checked at HEAD a1c24ce

- `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md` section 3,
  row 21 (design); section 6 (Cloud Brain durable task scheduling).
- `01_Projects/A30_AI_Executive/MASTER_PLAN_FULL_VERSION.md`
  section 9 (engines with no code: 10, 13, 21, 23, 24).
- `docs/status/ENGINES_STATUS.md`, engine 21 row ("None").
- `docs/status/ENGINE_21_SCHEDULING_GAP.md` (batch-10 gap page, base
  39aaf91; its findings re-verified here at current main — no new
  engine-21 code appeared between the two bases).
- `docs/CALENDAR_READONLY_SPIKE.md` (spike findings, status, and open
  items; re-checked, still accurate at this HEAD).
- `apps/api/app/services/calendar_readonly.py` (107 lines; functions at
  lines 26 and 67; defaults `hours_ahead=24`, `max_results=10`).
- `tests/unit/test_calendar_readonly_spike.py` (spike behaviour tests).
- `apps/api/app/main.py` (5,796 lines; greps: zero "calendar", zero
  "recurr"; one "reminder" — the action-claim regex at line 3267;
  `timezone` only stdlib expiry use; `deadline_at` at lines 2562,
  2577).
- `docs/API_ENDPOINTS.generated.md` (no calendar/scheduling/reminder/
  recurrence/time-zone endpoint).
- `packages/providers/providers/oauth.py` (calendar.readonly in
  `GOOGLE_CONFIG.allowed_scopes`, line 43).
- `docs/handover/FREE_TIER_EXPIRY_CALENDAR.md` (recurring jobs table;
  a dates doc, not scheduling code).
- Implementation tree listing at HEAD a1c24ce via the GitHub API
  (1,723 files; file-name searches for `schedul`, `calendar`,
  `reminder`, `recur`, `timezone`, `deadline`).

## Review notes (2026-12-05)

- The gap list was verified independently for this page (tree search
  plus greps above at HEAD a1c24ce), not copied from
  `ENGINES_STATUS.md`, the master plan, or the batch-10 gap page. All
  three agree with the result, and no engine-21 code appeared between
  base 39aaf91 and this HEAD.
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
