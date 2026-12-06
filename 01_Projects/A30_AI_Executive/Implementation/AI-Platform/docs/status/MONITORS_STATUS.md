# Monitors status

Status date: 2026-12-05. The in-app monitors are switched off in production.
The code exists and works, but the flag that runs it is not set.

## What is off

- The M8 monitors — stuck-task watcher and site-down watcher — run only when
  the worker flag `A30_MONITORS_ENABLED` is set
  (`apps/worker/worker/main.py:949`). It defaults to `"false"`, and it is
  absent from `render.yaml` (0 matches), so production runs with it off.
  The worker loop checks the flag before every run
  (`apps/worker/worker/main.py:1021-1023`).
- The M7 supervisor scan is also off: it runs only when
  `A30_SUPERVISOR_SCAN_ENABLED` is set (`apps/worker/worker/main.py:925`,
  `1018-1020`), and that flag also defaults to `"false"` and is absent from
  `render.yaml`.
- Consequence, stated in `docs/FREE_TIER_LIMITS_AND_MONITORING.md:19`:
  "Automatic alerts (stuck tasks, site down, backup) are OFF:
  `A30_MONITORS_ENABLED` is not set." No stuck-task, site-down, or backup
  alert reaches any user today.

## What exists (but does not run)

- `apps/api/app/services/monitors.py` — the M8 monitors. Two watchers, plus
  a backup check:
  - Stuck tasks (`check_stuck_tasks`): tasks still pending, queued,
    running, or retrying with no update for `A30_MONITOR_STUCK_HOURS`
    (default 6 hours). One in-app notification per member per UTC day
    while any are stuck (type `monitor_stuck_tasks`).
  - Site down (`check_sites`, `default_fetch`): each URL in
    `A30_MONITOR_URLS` (comma list, set by the operator, never by users)
    gets one GET with a 5-second timeout through `services/safe_fetch.py` (public addresses only, connection pinned to the checked IP, redirects reported and never followed; private hosts need `A30_MONITOR_ALLOW_PRIVATE=1`). A failure, a blocked address or a 5xx notifies
    tenant owners, at most once per URL per 6-hour bucket (type
    `monitor_site_down`).
  - Backup (`check_backup`): reads reports posted by
    `scripts/neon_backup.py` (`apps/api/app/backup_status.py`); it is
    inactive unless reporting is configured.
  - The monitors only insert notifications. They never change a task or any
    other row (`apps/api/app/services/monitors.py:1-14` — the only write in
    the module is the `INSERT INTO notifications` in `_notify`).
- `apps/api/app/agent_registry.py` — the M7 supervisor scan
  (`supervisor_scan`, line 88): records findings for every active tenant,
  never touches tasks (`apps/worker/worker/main.py:929-931`).
- The notification plumbing the monitors would use is built: per-type
  preference toggles, quiet hours, and the relevance panel
  (`apps/api/app/notification_prefs.py`,
  `apps/api/app/quiet_hours.py`,
  `apps/web/src/subscriber/NotificationRelevancePanel.tsx`).

## What IS running (not switched off)

- Budget warnings are NOT behind a flag. `run_budget_warnings_safely`
  runs in the worker loop every hour (`A30_BUDGET_WARN_INTERVAL_SECONDS`,
  default 3600) with no enable check
  (`apps/worker/worker/main.py:907-908, 1015-1017`,
  `apps/api/app/services/budget_warnings.py:70`).
- Retention and credential sweeps also run ungated in the same loop
  (`apps/worker/worker/main.py:1009-1014`); they clean up data, they do not
  alert.
- Outside the app, the GitHub Actions uptime monitor runs daily against the
  live deployment - the Cloudflare Pages frontend and the Pages-to-Railway
  mirror `/api/v1/readyz` proxy, since the Render API service is suspended
  (cron `23 5 * * *`, `.github/workflows/a30-uptime-monitor.yml`
  at the repo root, not under the platform root), and the owner
  `/admin/health` card shows deployed commit, tasks, messages,
  outbox, worker status, and model-key presence
  (`docs/FREE_TIER_LIMITS_AND_MONITORING.md:15-18`).
- Not monitored today: Neon monthly usage, Gemini quota, Render sleep
  frequency, backup freshness — manual checks
  (`docs/FREE_TIER_LIMITS_AND_MONITORING.md:21-22`).

## How to turn the monitors on

Set `A30_MONITORS_ENABLED=true` in the worker environment (and
`A30_MONITOR_URLS` with the URLs to watch), and `A30_SUPERVISOR_SCAN_ENABLED=true`
for the supervisor scan. That is an operator decision; this page does not
make it. The Android phone test doc already records the v1 position:
monitors are off for v1 (`docs/ANDROID_PHONE_TEST.md:54`).
