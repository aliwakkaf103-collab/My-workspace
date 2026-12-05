# Engine 08 gap — Proactive Intelligence & Autonomous Operations

Status date: 2026-12-05. Checked against the code at base commit
39aaf91, in `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`.
The design is row 08 of the 25-engine table in
`01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md` section 3.

## Design promise

> Monitor authorized work, discover issues/opportunities, maintain goals,
> recommend and perform safe delegated actions.

## Overall status: Partial

`docs/status/ENGINES_STATUS.md` records engine 08 as Partial. In the
status words of `MASTER_PLAN_FULL_VERSION.md` (built / built, not
live-tested / in progress / not built / held), the split is:

- The noticing half (monitors, supervisor scan, digests): **built, not
  live-tested** — the code is merged, but it is switched off or
  unscheduled in production, so it has not run live.
- The acting half (recommendations, delegated actions, goal
  maintenance): **not built** — no module for it exists.

## What exists

| Capability | Status | Evidence (read at 39aaf91) |
|---|---|---|
| Monitor authorized work: stuck tasks, site down, backup | Built, not live-tested | `apps/api/app/services/monitors.py` — `run_monitors`, `check_stuck_tasks`, `check_sites`, `check_backup`. Read-only: it only inserts notifications, never changes a task or any other row (`monitors.py:1-14`). Switched off in production: `A30_MONITORS_ENABLED` defaults to `"false"` and is absent from `render.yaml` (`apps/worker/worker/main.py:949`, `1021-1023`). See `docs/status/MONITORS_STATUS.md`. |
| Discover issues: supervisor scan | Built, not live-tested | `apps/api/app/agent_registry.py:88` — `supervisor_scan` reads running/retrying tasks and records findings in `supervisor_findings`; it never touches tasks. Switched off in production: `A30_SUPERVISOR_SCAN_ENABLED` defaults to `"false"` (`apps/worker/worker/main.py:925`, `1018-1020`). Note: this module is engine 02's per `ENGINES_STATUS.md`; it is the closest thing engine 08 has to issue discovery. |
| Report on the past week: weekly security digest | Built, not live-tested | `apps/api/app/services/security_digest.py` — `build_weekly_digest` and `send_weekly_digest` aggregate 7 days of SOC incidents, audit events, auth failures, and failed mail into a plain-text email to the owner. Runner: `scripts/weekly_security_digest.py`. Not scheduled: `.github/workflows/a30-weekly-digest.yml` is manual-only (the `schedule` cron is commented out), and `render.yaml` has no digest entry. |
| Daily summary: daily digest | Built | `apps/api/app/digest_api.py` — `POST /api/v1/digest/daily` creates at most one in-app notification per user per UTC day (tasks completed today, approvals pending), on first app open of the day. In-app only: no email, no push. Its Arabic copy is a Levantine-voice placeholder pending Ali's review (code comment in `digest_api.py`). |

Adjacent, not engine 08: budget warnings run ungated every hour in the
worker loop (`apps/worker/worker/main.py:907-908`, `1015-1017`,
`apps/api/app/services/budget_warnings.py`). That is engine 15's watcher,
and it is the only proactive alert that actually runs today.

## What does not exist

- **Autonomous delegated actions — not built.** No module performs
  them. A tree listing of the repo at 39aaf91 (1,639 paths) returns
  nothing for `proactive`, `autonomous`, or `delegat` in any file path.
  This repeats the `ENGINES_STATUS.md` record; the check was re-run at
  39aaf91.
- **Recommendations — not built.** The same tree listing returns
  nothing for `recommend` in any file path. Nothing in the code
  recommends an action to the owner.
- **Goal maintenance — not built.** The same tree listing returns
  nothing for `goal` in any file path. Whether goal tracking hides
  inside another module (for example planner or tasks) was not verified.
- **Opportunity discovery — not built.** The same tree listing returns
  nothing for `opportunity` in any file path. This is the same gap as
  engine 14's business half; engine 08's "discover opportunities" has
  no code either.

## Bottom line

The engine can notice and report; it cannot act on its own. Nothing
recommends an action, nothing performs a delegated action, and nothing
maintains goals. And the noticing half is itself off in production
(monitors and supervisor scan) or unscheduled (weekly digest), so the
engine's live behaviour today is the on-demand daily digest plus the
engine-15 budget warnings.

## Review notes (2026-12-05)

- Two different digests; do not merge them. The daily digest (P03,
  in-app, created on first app open) is not the weekly security digest
  (email, manual-only workflow). The master plan section 2 line
  "Staged monitors and daily digest | digest built; monitors off in
  prod" refers to the daily one and agrees with this page.
- Whether `A30_MONITORS_ENABLED` or `A30_SUPERVISOR_SCAN_ENABLED` is
  set in the Render dashboard (outside `render.yaml`) was not checked;
  `render.yaml` has no trace of either flag. Same caveat as
  `MONITORS_STATUS.md`: if the dashboard set a flag, that watcher
  would be on despite `render.yaml`.
- Whether the weekly security digest has ever been sent (manual
  dispatch) was not verified; no send log was read.
- The daily GitHub Actions uptime monitor
  (`.github/workflows/a30-uptime-monitor.yml`) belongs to engine 16,
  not engine 08; it is not counted here.
- Goal tracking inside another module was not checked; only the tree
  path search was run, so "maintain goals" is recorded as not built
  with that limit stated, not as a proven absence from every module.
- Sources read at 39aaf91 (all HTTP 200 from
  raw.githubusercontent.com, except where noted):
  `MASTER_ARCHITECTURE.md`, `MASTER_PLAN_FULL_VERSION.md`,
  `docs/status/ENGINES_STATUS.md`, `docs/status/MONITORS_STATUS.md`,
  `apps/api/app/services/monitors.py`,
  `apps/api/app/services/security_digest.py`,
  `scripts/weekly_security_digest.py`,
  `apps/api/app/digest_api.py`, `apps/api/app/agent_registry.py`,
  `apps/worker/worker/main.py` (flag and loop lines only),
  `render.yaml` (flag search only),
  `.github/workflows/a30-weekly-digest.yml`, and the GitHub API tree
  listing at 39aaf91 (1,639 paths). This file itself was confirmed
  absent at 39aaf91 (HTTP 404) before it was written.
