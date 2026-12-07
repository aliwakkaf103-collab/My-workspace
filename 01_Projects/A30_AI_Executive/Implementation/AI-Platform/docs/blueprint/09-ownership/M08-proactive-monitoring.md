# Ownership: M08 Proactive monitoring

Base `origin/main` `94e6466`. Branch `muse/p16-bp-m08-ownership`.

Built only from the "Files it owns", "Files it must not touch" and "Data it owns"
headings of [../04-sections/M08-proactive-monitoring/HANDOFF.md](../04-sections/M08-proactive-monitoring/HANDOFF.md)
(the HANDOFF stays the source) and from `docs/POST_V1_PLAN.md`, section
"M8 — Proactive monitoring: it notices, it nags politely, it stays quiet at night"
(effort 5–9 days). If a section file changes, this page is stale: the section
file wins. Nothing was run. Line numbers are not used because they drift.
Every path below is relative to
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/` (AI-Platform).
Every listed existing file was confirmed present in the repo tree at base
`94e6466`; files marked "proposed" do not exist yet by design.

## 1. Scope

Outcome from the plan (`docs/POST_V1_PLAN.md`, M8): scheduled monitors of
explicitly authorized sources (budget, tasks stuck, backups failing, site
down), with quiet periods, relevance measurement and per-user notification
controls. Relevance measurement ships in the same milestone, not later
(plan, M8 Risks).

Already built (verified in the HANDOFF, do not rebuild):

- Monitors service `apps/api/app/services/monitors.py`: `check_stuck_tasks`
  (tasks in `pending, queued, running, retrying` with no update for
  `A30_MONITOR_STUCK_HOURS`, default 6; one notification per member per UTC
  day, type `monitor_stuck_tasks`), `check_sites` (each URL in
  `A30_MONITOR_URLS`, one GET, 5 s timeout; failure or 5xx notifies tenant
  owners, once per URL per 6-hour bucket, type `monitor_site_down`),
  `check_backup` (type `monitor_backup`, owners of the report tenant, alert
  when the report is missing, failed, or older than
  `A30_BACKUP_MAX_AGE_DAYS`, default 8), `run_monitors` (one pass over active
  tenants). Idempotent per marker via `_notify`.
- Budget warning: one in-app notification per member per month when spend
  crosses the tenant threshold, default 80 percent, env
  `A30_BUDGET_WARN_PCT` (`apps/api/app/services/budget_warnings.py`,
  `check_tenant_budget`, `run_budget_warnings`); worker interval
  `A30_BUDGET_WARN_INTERVAL_SECONDS`, default 3600
  (`apps/worker/worker/main.py`).
- Worker wiring: `run_monitors_safely` runs only when
  `A30_MONITORS_ENABLED` is on, every `A30_MONITORS_INTERVAL_SECONDS`
  (default 900), and never raises (`apps/worker/worker/main.py`,
  `run_monitors_safely`).
- Quiet hours per user, stored in `user_settings` keys `quiet_enabled,
  quiet_start, quiet_end, quiet_tz` (no migration). A notification created
  in the window is still stored but carries `payload.quiet = true`; the list
  reports it as silenced while the window is open. Overnight windows and DST
  use `zoneinfo` (`apps/api/app/quiet_hours.py`, `valid_zone`, `in_window`,
  `quiet_now`, `annotate_silenced`).
- Per-user, per-type on/off: `GET/PUT /api/v1/notifications/preferences`;
  default is ON; types today `task, gmail_token_maintenance,
  monitor_stuck_tasks, monitor_site_down, monitor_backup`
  (`apps/api/app/notification_prefs.py`, `NOTIFICATION_TYPES`,
  `notification_enabled`).
- Relevance measurement: `GET /api/v1/notifications/relevance?days=`
  returns per type `sent, read, ignored, pending, read_rate,
  median_minutes_to_read, suggest_mute`; advice only
  (`apps/api/app/notification_relevance.py`, `compute_relevance`; ignored
  after 24 h unread; advice after 10 settled samples and read rate below
  0.10).
- Backup status feed: `POST` from `scripts/neon_backup.py`, bearer token
  env `A30_BACKUP_REPORT_TOKEN`, tenant env
  `A30_BACKUP_REPORT_TENANT_ID`, answers 404 when unconfigured
  (`apps/api/app/backup_status.py`, `post_backup_report`, `latest_report`;
  `docs/BACKUP_STATUS.md`).
- Notification list and read routes: `GET /api/v1/notifications`,
  `POST /api/v1/notifications/read-all`,
  `POST /api/v1/notifications/{id}/read` (`apps/api/app/main.py`).
  Table `notifications(id, tenant_id, user_id, notification_type, title,
  body, payload JSONB, read_at, created_at)`
  (`migrations/versions/0002_p1_rls_and_core_tables.py`).
- The per-tenant monitors API the HANDOFF proposed now exists at this base:
  `apps/api/app/monitors_api.py` (`register_monitors`, `_list`, `_create`,
  `_patch`, `_delete`, `validate_target`, `max_per_tenant`), with doc
  `docs/MONITORING_M8.md` and test
  `tests/unit/test_monitors_api_m8.py`. See "Review notes (2026-12-07)".

Gaps this milestone closes (proposed, from the HANDOFF):

1. Authorized-source registry: today the watched sites come from an operator
   env list. The plan says "explicitly authorized sources". The
   `monitors_api.py` routes above are the per-tenant table of monitors
   (kind, target, interval, enabled, created_by) with a cap per tenant; the
   env list stays as the operator default.
2. Per-user controls beyond on/off: per-type quiet-hour exemption is not
   wanted; instead add per-type digest (one summary per day) and a "snooze
   this type until" option. Keep default behavior unchanged.
3. Send-time quiet handling: quiet notifications are stored and shown as
   silenced; they are not held for later delivery because there is no push
   channel today. If push is added (M2/M9), it must read `payload.quiet`.
4. Relevance loop closed with a human step: show `suggest_mute` in settings
   with a one-tap mute. Nothing is muted automatically (existing rule).
5. SSRF and abuse guard on user-defined site monitors: `default_fetch`
   only checks the URL scheme (`monitors.py`, `default_fetch`) and is safe
   today only because URLs are operator-set. Once users can add targets, add
   the same private-address blocking and DNS check proposed in the M5
   handoff (`safe_fetch`).
6. Optional watchers named by the plan: GlitchTip (MIT) for error tracking,
   Uptime Kuma (MIT), APScheduler (MIT), Prometheus (Apache-2.0). Each is an
   extra always-on service. Only add one if the owner picks it (plan
   decision: "how much free-tier compute to spend on staging and watchers").
   Grafana is AGPL-3.0, so dashboards stay in-app.

## 2. Out of scope

- Monitoring any source the owner has not explicitly added (no scanning of
  inboxes, calendars or third-party accounts).
- Email, SMS, WhatsApp or Telegram delivery of alerts (M3, M9). In-app only.
- Auto-remediation. Monitors read and notify; they never change a task or any
  row other than inserting notifications (`monitors.py` module docstring).
- Self-hosting Grafana, Wazuh or a SIEM (M10).
- The agent supervisor's finding logic (M7,
  `apps/api/app/agent_registry.py`); M8 only supplies the notification path
  it will use.
- Changing quiet-hour storage format or the existing notification types'
  names.

## 3. Interface contracts

Shared rules: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md),
[tenancy-and-roles](../../03-contracts/tenancy-and-roles.md),
[data-models](../../03-contracts/data-models.md),
[events-and-queue](../../03-contracts/events-and-queue.md),
[error-codes](../../03-contracts/error-codes.md).

Existing (verified in the HANDOFF; unchanged):

```
GET  /api/v1/notifications/quiet-hours -> {enabled: bool, start: "HH:MM", end: "HH:MM", tz: str, active_now: bool}   (notification:read)
PUT  /api/v1/notifications/quiet-hours {enabled, start, end, tz}  -> same shape                                    (notification:write)
     400 VALIDATION_ERROR when HH:MM invalid, start == end, or tz is not an IANA name
GET  /api/v1/notifications/preferences -> {items: [...]}
PUT  /api/v1/notifications/preferences {preferences: {<type>: bool}}  (1..5 keys; unknown type -> 400 VALIDATION_ERROR)
GET  /api/v1/notifications/relevance?days=1..365 -> {days, ignore_after_hours: 24, items: [{type, sent, read, ignored, pending, read_rate, median_minutes_to_read, suggest_mute}]}
GET  /api/v1/notifications ; POST /api/v1/notifications/read-all ; POST /api/v1/notifications/{id}/read
```

Notification payload contract: `payload` is a JSON object holding the dedupe
marker (for example `{"day": "2026-12-05"}` or `{"url": ..., "bucket": ...}`)
and optionally `"quiet": true`. Creators must call `notification_enabled`
and `quiet_now` before insert (`monitors.py::_notify`,
`apps/worker/worker/main.py`).

Proposed additions (new routes, additive), from the HANDOFF; the `monitors`
routes now exist in `apps/api/app/monitors_api.py` at this base, the snooze
and digest routes do not yet:

```
GET    /api/v1/monitors                (notification:read)  -> {"items":[{"id","kind":"site"|"stuck_tasks"|"backup"|"budget","target":str|null,"interval_minutes":int,"enabled":bool,"created_at"}]}
POST   /api/v1/monitors                (owner only, new permission "monitor:write" requested from the lead)
       {"kind":"site","target":"https://example.org/health","interval_minutes":15..1440} -> 201 same item
PATCH  /api/v1/monitors/{id}           {"enabled"?: bool, "interval_minutes"?: int}
DELETE /api/v1/monitors/{id}           -> 200 {"id","deleted":true}
PUT    /api/v1/notifications/snooze    {"type": str, "until": ISO-8601 UTC} -> {"type","until"}
GET    /api/v1/notifications/digest-settings / PUT {"types": {"<type>": "instant"|"daily"}}
```

Limits: at most 10 site monitors per tenant, interval at least 15 minutes,
`http` and `https` only, no credentials in URL, private addresses rejected
(`FETCH_BLOCKED` 403, see M5). New notification types must be added to
`NOTIFICATION_TYPES` in `notification_prefs.py` (the PUT validator rejects
unknown types), for example `monitor_custom_site`.

Event contract: monitors may emit `monitor.alert.v1` through the existing
outbox (`enqueue_outbox_event` in `apps/worker/worker/main.py`) with data
`{tenant_id, kind, target?, day|bucket}`; see
[events-and-queue](../../03-contracts/events-and-queue.md).

## 4. Data it owns

- `notification_prefs` (`migrations/versions/0026_notification_prefs.py`),
  `user_settings` rows with the `quiet_*` keys.
- `notifications` is shared with task completion and Gmail maintenance
  creators, so M8 does not own its schema.
- Proposed additive migration: `monitors(id UUID PK, tenant_id UUID FK,
  kind TEXT, target TEXT NULL, interval_minutes INT, enabled BOOL,
  created_by UUID FK users, created_at TIMESTAMPTZ, last_run_at TIMESTAMPTZ
  NULL, last_status INT NULL)` and `notification_snoozes(tenant_id,
  user_id, notification_type, until, PRIMARY KEY (user_id,
  notification_type))`, both with `ENABLE` and `FORCE` RLS and the standard
  `tenant_isolation` policy (pattern:
  `migrations/versions/0037_agent_registry_m7.py`). Tables without RLS by
  design are listed in `docs/POST_V1_PLAN.md` ("Engineering follow-ups");
  new tables here must have RLS.
- The migration number comes from the lead. The HANDOFF forbids migrations
  `0001` to `0039`; the migration head at this base is
  `0050_opportunity_sheets.py`, so no existing migration file may be
  touched and the new number must not collide.

## 5. Env names (names only)

Existing: `A30_MONITORS_ENABLED`, `A30_MONITORS_INTERVAL_SECONDS`,
`A30_MONITOR_URLS`, `A30_MONITOR_STUCK_HOURS`, `A30_BACKUP_MAX_AGE_DAYS`,
`A30_BACKUP_REPORT_TOKEN`, `A30_BACKUP_REPORT_TENANT_ID`,
`A30_BUDGET_WARN_PCT`, `A30_BUDGET_WARN_INTERVAL_SECONDS` (sources above;
reference table in `docs/ENV_VARS_REFERENCE.md`).

Proposed: `A30_MONITORS_MAX_PER_TENANT` (default 10),
`A30_MONITORS_MIN_INTERVAL_MINUTES` (default 15). Register in
[env-names](../../03-contracts/env-names.md). Never put token values in the
repo.

## 6. Files it owns

Existing (edit within this section) — all confirmed present at base
`94e6466`:

- `apps/api/app/services/monitors.py` (`check_stuck_tasks`, `check_sites`,
  `check_backup`, `run_monitors`, `run_tenant_monitors`, `_notify`,
  `default_fetch`)
- `apps/api/app/quiet_hours.py` (`valid_zone`, `in_window`, `quiet_now`,
  `annotate_silenced`, `register_quiet_hours`)
- `apps/api/app/notification_prefs.py` (`NOTIFICATION_TYPES`,
  `notification_enabled`, `register_notification_prefs`)
- `apps/api/app/notification_relevance.py` (`compute_relevance`,
  `register_notification_relevance`)
- `apps/api/app/backup_status.py` (`post_backup_report`, `latest_report`,
  `register_backup_status`)
- `apps/api/app/services/budget_warnings.py` (`check_tenant_budget`,
  `run_budget_warnings`)
- `apps/api/app/monitors_api.py` (`register_monitors`, `_list`, `_create`,
  `_patch`, `_delete`, `validate_target`, `max_per_tenant`) — proposed in
  the HANDOFF, already on main at this base
- `docs/MONITORING_M8.md` — proposed in the HANDOFF, already on main at
  this base

New (proposed, do not exist at this base):

- `apps/api/app/notification_snooze.py`
- One migration (number from the lead; see section 4)
- Tests `tests/unit/test_notification_snooze_m8.py`,
  `tests/unit/test_monitor_target_guard_m8.py`
  (`tests/unit/test_monitors_api_m8.py` already exists at this base)

Narrow edits only:

- `run_monitors_safely` and the loop block in
  `apps/worker/worker/main.py` to also run user-defined monitors.
- One registration line in `apps/api/app/main.py` (see section 8: shared
  files).

Tests that exist for this milestone (listed, not run): `tests/unit/test_monitors_m8.py`,
`test_monitors_dry_run_m8.py`, `test_notification_prefs_monitors_m8.py`,
`test_notification_relevance_m8.py`, `test_quiet_hours_m8.py`,
`test_backup_status_m8.py`, `test_backup_pref_m8.py`,
`test_monitors_api_m8.py`.

## 7. Files it must not touch

All confirmed present at base `94e6466` unless noted:

- `apps/api/app/main.py` except the single registration line and the
  `notifications` routes' existing behavior (see section 8).
- `apps/worker/worker/queue.py`, `apps/worker/worker/stale_recovery.py`,
  `apps/worker/worker/heartbeat_feed.py`, `apps/worker/worker/soc_agent.py`.
- `packages/policies/policies/__init__.py` — the new `monitor:write`
  permission is requested from the lead. (Note: the monitors API on main at
  this base uses `automation:control` for create/patch/delete in
  `monitors_api.py::_create`; the `monitor:write` request in the HANDOFF is
  still open — see "Review notes (2026-12-07)".)
- `apps/api/app/deps.py`, `apps/api/app/envelope.py`.
- `scripts/neon_backup.py` and the backup workflows.
- Migrations `0001` to `0039` per the HANDOFF — and, since the head has
  moved, every migration file existing at this base (through
  `0050_opportunity_sheets.py`).
- `apps/web/`, `apps/android/` — see section 8 for how web changes are
  delivered instead.
- `render.yaml`, `openapi.yaml`, CI workflows.
- `docs/blueprint/` outside this folder.
- `apps/api/app/agent_registry.py` (M7; M8 only uses the notification path).
- `apps/api/app/log_redaction.py` (`contains_secret` rules apply to alert
  text, but the file is not M8's to change).

## 8. Shared files: nobody owns them, the lead reviews

Four shared files touch M08 work. M08 never edits them inside its own
patches except as described; each change goes as a separate small patch so
the lead can review and apply it on its own. All four were confirmed
present at base `94e6466` (note the exact paths — the web files live in
subfolders, not directly under `apps/web/src/`):

- `apps/api/app/main.py` — the API entrypoint. M08's only change here is
  one registration line for a new module (the pattern used by
  `register_quiet_hours`, `register_notification_prefs`,
  `register_notification_relevance`, `register_backup_status`,
  `register_monitors`), plus the existing `notifications` list/read routes
  whose behavior must not change. Deliver as one small patch containing
  only that registration line; if the lead asks for the routes to live
  elsewhere, the line moves, M08 does not restructure `main.py`.
- `openapi.yaml` — the API contract. M08 must not touch it (section 7).
  New routes (`/api/v1/monitors`, snooze, digest-settings) still need their
  contract entries, so the builder lists the exact new routes and shapes in
  the cover note and asks the lead (or whoever owns `openapi.yaml`) to add
  them as a separate small patch. This is the open gap recorded in
  `docs/blueprint/09-ownership-m07-m12.md`: M07 and M08 cannot update
  `openapi.yaml`, and both add routes — someone must own `openapi.yaml`
  updates. Needs a lead decision.
- `apps/web/src/i18n/translations.ts` — UI strings. M08 must not touch
  `apps/web/` (section 7), and Arabic and English copy for new alerts
  follows the owner string-review process (`docs/OWNER_STRING_REVIEW_LIST_AR.md`,
  `docs/AR_EN_PARITY.md`); do not invent final Arabic wording. Deliver any
  needed strings as a separate small patch that only adds the new keys, with
  the English source and the owner-reviewed Arabic, after the review — never
  bundled into a behaviour patch.
- `apps/web/src/styles/global.css` — web styles. Same rule as
  `translations.ts`: M08 must not touch `apps/web/`. The one-tap mute in
  settings (HANDOFF gap 4) is web work; if it needs a style change, that
  change goes as its own separate small patch, owned by whoever owns the
  settings UI, after a lead decision. M08's patch only adds the API
  (`suggest_mute` in the relevance response) that the UI reads.

Rule for all four: one file, one small patch, one concern; the patch names
the file and the reason in its cover note, and the lead applies it. Never
bundle a shared-file change into a behaviour patch.

## 9. Overlaps that need a decision before two builders start

1. `apps/worker/worker/main.py`: M07 and M08 each have a narrow edit
   (M07: the step loop and synthesis call; M08: `run_monitors_safely` and
   the loop block). Merge one before the other builder rebases.
2. `apps/api/app/main.py`: M04, M06, M07 and M08 each add registration
   lines or handlers. Each patch carries only its own line(s); the second
   patch to land rebases.
3. `apps/api/app/services/budget_warnings.py`: M08 owns it and M11 must not
   touch its enforcement logic. Consistent, but M11's screens read the same
   budget data; no write path crosses.
4. `openapi.yaml` and the settings UI: M08 adds routes and wants a one-tap
   mute in settings, but may touch neither `openapi.yaml` nor `apps/web/`.
   Needs a lead decision on who owns both (see section 8).
5. `monitor:write` permission: M08 requests it from the lead; it lives in
   `packages/policies/policies/__init__.py`, which M08 must not edit. Until
   the lead grants it, the monitors API on main uses `automation:control`.

## 10. Acceptance criteria

From the HANDOFF:

1. With `A30_MONITORS_ENABLED` off, nothing runs and all M8 tests pass
   unchanged.
2. A notification created inside a user's quiet window stores
   `payload.quiet = true` and is reported as silenced; one created outside
   it is not. Test overnight window and a DST change day (existing tests in
   `test_quiet_hours_m8.py` stay green).
3. A user who muted a type receives none of that type; unknown types and no
   row mean ON (`notification_enabled`).
4. A user-defined site monitor notifies owners at most once per URL per
   6-hour bucket and never more than the per-tenant cap of monitors exist.
5. Targets pointing at private, loopback, link-local or metadata addresses,
   non-http schemes, or URLs with embedded credentials are rejected at
   creation and at fetch time.
6. Snooze: until the snooze time passes, no notification of that type is
   created for that user; afterwards the normal behavior resumes; snoozes
   never cross users or tenants.
7. Relevance route reports the new types without code changes in
   `compute_relevance` (it groups by type), and `suggest_mute` never mutes
   anything by itself.
8. Daily digest mode, if built, creates at most one notification per user
   per type per UTC day and stays inside quiet-hour rules.
9. Free-tier cost: one monitor pass at the default 900 s interval does at
   most one outbound request per distinct URL (existing behavior:
   `run_monitors` fetches each URL once per pass, then fans out per
   tenant). Add a test for this.
10. No alert text contains secrets, tokens or full stack traces
    (`apps/api/app/log_redaction.py` rules, `contains_secret`).
11. Cross-tenant tests for `monitors` and snoozes (API and, where available,
    the Postgres RLS lane `docs/POSTGRES_CI.md`).
12. Gate passes and a live probe shows one real site alert created, shown,
    silenced in quiet hours and unsilenced after.

## 11. Tests first

Write failing tests first for: monitor target validation table (valid https,
http, ftp, file, localhost, 127.0.0.1, 10.x, 169.254.169.254, userinfo URL,
over-long URL) using a fake resolver; per-tenant cap and minimum interval;
snooze window logic with an injected `now`; fan-out count test (one fetch
per URL per pass); RLS and authz matrix (owner, member, other tenant);
migration test in the style of
`tests/unit/test_migration_0037_agent_registry.py`; digest idempotence per
UTC day. Inject `fetch` and `now`; `run_monitors` already accepts both
(`monitors.py`), so no test needs the network.

## 12. Risks

- Alert fatigue kills the feature, which is why quiet hours, mute, snooze,
  digest and relevance are in scope together (`docs/POST_V1_PLAN.md`, M8
  Risks).
- Each always-on watcher spends free-tier compute; keep the single worker
  loop and avoid new services unless the owner picks one (plan, M8 Risks
  and "Decisions").
- Error tracking such as GlitchTip stores personal data; if added, set a
  short retention and scrub like `apps/api/app/log_redaction.py` does. Not
  part of the first patch.
- User-defined URLs are an SSRF and abuse vector, see gap 5 in section 1
  and the M5 `safe_fetch` design.
- Time zones: quiet hours use IANA names; `tz` is validated with
  `zoneinfo` (`quiet_hours.py::valid_zone`). Never hard-code a zone.
- Dedupe reads the latest 200 notifications of a type in Python
  (`monitors.py::_notify`); with many monitors per user that window can
  miss an old marker and send a repeat. Measure before raising caps.
- Whether the web bell or Android app shows `quiet` items consistently is
  [UNVERIFIED]; check `apps/web/src` notification components and
  `tests/unit/test_web_notif_unread_sr.py`.
- Arabic and English copy for new alerts follows the owner string-review
  process (`docs/OWNER_STRING_REVIEW_LIST_AR.md`, `docs/AR_EN_PARITY.md`);
  do not invent final Arabic wording.

## 13. How to deliver patches back

- Base: `git am` target is `origin/main` of
  `github.com/aliwakkaf103-collab/My-workspace`. This page was written
  against commit `94e6466`. Build on that commit or a newer `origin/main`;
  name the exact base SHA in the cover note of every patch. All paths are
  relative to `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`
  (AI-Platform).
- Format: one or more patches made with `git format-patch --stdout
  <base>..HEAD > <section>.patch`. Each patch must apply with
  `git am --3way` on the named base with no conflicts. Do not send a pull
  request or push to `main`.
- Our gate decides. The reviewer applies the patch on a throwaway branch and
  runs the gate: tsc, vitest and pytest, with a docs-only change covered by
  `tests/unit/test_docs_b7.py` (source: `docs/BACKLOG_PROCESS.md` line 10,
  `CONTRIBUTING.md` line 20). `scripts/pre_push_gate.sh` exists in the repo;
  whether it is the exact gate command is [UNVERIFIED], ask the lead.
- Every patch includes tests. A patch without a test is not reviewed (same
  two sources). Docs-only pages are covered by `test_docs_b7.py`.
- The builder never merges. Merge into `main` is done only by the lead after
  the gate passes and a live probe is done. A section is "done" only after
  both.
- If `origin/main` moves, rebase and resend against the new SHA. Do not
  resolve conflicts in files this section must not touch; report them
  instead.
- No secrets, tokens or personal data in a patch, in test fixtures or in the
  cover note.
- Shared contracts live in the sibling Front 2 documents. This section links
  to them by name and does not redefine them:
  [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md),
  [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md),
  [data-models](../../03-contracts/data-models.md),
  [events-and-queue](../../03-contracts/events-and-queue.md),
  [env-names](../../03-contracts/env-names.md),
  [error-codes](../../03-contracts/error-codes.md). If a contract file
  disagrees with the code cited here, the code wins and the disagreement
  goes in the cover note.

## 14. Rule when a file is not on this page

If a builder needs a file that no section lists, they stop and ask the lead
through the parent. They do not edit it and note it afterwards.

## Review notes (2026-12-07)

- The same ownership is already covered in substance in
  `docs/blueprint/09-ownership-m07-m12.md` (M08 section): same tables,
  same owned files, same narrow edits, same must-not-touch list. This
  per-milestone page restates that coverage with the file-level detail,
  the shared-file delivery rules (section 8) and the drift corrections
  below; it does not change the ownership. The section HANDOFF
  (`04-sections/M08-proactive-monitoring/HANDOFF.md`) stays the source;
  where this page and the combined page disagree, the HANDOFF wins.
- Drift since the HANDOFF was written (HANDOFF base `b59ecd2`, this page
  base `94e6466`): `apps/api/app/monitors_api.py`, `docs/MONITORING_M8.md`
  and `tests/unit/test_monitors_api_m8.py` were "proposed" in the HANDOFF
  and now exist on main — they are listed as owned-existing in section 6.
  `apps/api/app/notification_snooze.py`,
  `tests/unit/test_notification_snooze_m8.py` and
  `tests/unit/test_monitor_target_guard_m8.py` still do not exist at this
  base and stay "proposed".
- Drift on migrations: the HANDOFF forbids `0001` to `0039` and the
  combined page says `0001` to `0042`; the migration head at this base is
  `0050_opportunity_sheets.py` (50 files). Section 4 and section 7 forbid
  touching any migration file existing at this base; the new migration
  number comes from the lead.
- Drift on permissions: the HANDOFF requests a new `monitor:write`
  permission from the lead; the monitors API on main at this base enforces
  `automation:control` for create/patch/delete
  (`monitors_api.py::_create`, `_patch`, `_delete`). The `monitor:write`
  request is still open (section 9, item 5).
- Shared-file paths corrected against the tree at this base:
  `translations.ts` is `apps/web/src/i18n/translations.ts` and `global.css`
  is `apps/web/src/styles/global.css` (not directly under `apps/web/src/`).
  Both exist; both are outside M08's ownership (section 8).
- The HANDOFF's "Files it must not touch" lists `apps/web/` and
  `apps/android/` as whole trees; this page keeps that and adds the
  separate-small-patch rule for the four shared files in section 8.

## Not verified

- Paths were copied from the HANDOFF and checked against the repo tree at
  base `94e6466` with the GitHub API (every existing code path in sections
  6–8 confirmed present; proposed files confirmed absent). Function names
  cited in section 6 were confirmed by reading the files at this base.
- The `notifications` list/read routes in `apps/api/app/main.py` were not
  re-read line by line in this pass; the HANDOFF cites them and the tree
  check confirms `main.py` exists.
- Whether the web bell or Android app shows `quiet` items consistently is
  [UNVERIFIED] (HANDOFF, Risks).
- Whether `scripts/pre_push_gate.sh` is the exact gate command is
  [UNVERIFIED] (HANDOFF).
