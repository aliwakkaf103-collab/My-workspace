# Engine 25 — Human Control & Transparency: control gap

- **Status date:** 2026-12-05
- **Base commit:** 39aaf91
- **Engine status:** Partial (per `docs/status/ENGINES_STATUS.md`; confirmed in
  `MASTER_PLAN_FULL_VERSION.md` section 9, which lists engine 25 among the
  7 partial engines)
- **Scope of this page:** the gap between what the design promises for
  engine 25 and what the code at 39aaf91 actually provides. This page is
  part of batch 10, tasks 351-362 (one gap page per engine with no code or
  partial coverage).

## What the design promises

`MASTER_ARCHITECTURE.md` section 3, engine 25 (Human Control &
Transparency) promises: "Owner visibility, consent, explanations, activity
history, pause/cancel, review, export, deletion, and emergency controls".
Section 5, item 8 (Human Control Plane) lists the same controls across all
engines: "approval, pause, cancel, review, audit, and emergency stop".

Note the overlap: engine 05 (Permission & Governance Engine) also names
"emergency stop" in its section 3 row. The emergency stop is therefore a
promised control in two engine rows, and it exists in neither. This page
covers the engine 25 side of that gap; the engine 05 side is a separate
decision for the owner and the lead.

## What exists (checked at 39aaf91)

Every item below was read in the code fetched at base 39aaf91. File paths
are relative to `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`.

| Design promise | What exists | Evidence |
|---|---|---|
| Approval / review | Approval queue and approval actions | `apps/api/app/main.py:4072` (`GET /api/v1/approvals`), `main.py:2316` (approve agent definition), `main.py:3989` (approve or reject memory item) |
| Activity history | Audit event listing, owner-only audit export | `main.py:4568` (`GET /api/v1/audit/events`); `apps/api/app/audit_export.py` (`GET /api/v1/admin/audit-export`, owner only, CSV, capped at 5000 rows) |
| Cancel | Cancel a task; retry a cancelled task | `main.py:2677` (`POST /api/v1/tasks/{task_id}/cancel`), `main.py:2721` (retry) |
| Stop (one agent instance only) | Stop a single agent instance | `main.py:2443` (`POST /api/v1/agents/instances/{instance_id}/stop`); it moves one instance to STOPPING/STOPPED, it is not a system-wide halt |
| Export | Conversation export; memory export | `main.py:2960` (`GET /api/v1/conversations/{conversation_id}/export`), `main.py:3859` (`GET /api/v1/memory/export`) |
| Deletion | Delete a conversation, a memory item, a document | `main.py:3674`, `main.py:4041`, `main.py:4840` |

## What is missing — the gap, stated plainly

**There is no emergency stop module.** There is no way for the owner to
halt everything at once — no single control that stops queued work,
in-flight work, and device commands together.

What was checked to say that:

- No file named for an emergency stop exists at the likely locations:
  `apps/api/app/emergency.py`, `apps/api/app/emergency_stop.py`,
  `apps/api/app/services/emergency.py`,
  `apps/api/app/services/emergency_stop.py`, and
  `apps/worker/worker/emergency_stop.py` all return HTTP 404 at 39aaf91.
- The word "emergency" occurs zero times in `apps/api/app/main.py`
  (5,748 lines), in `apps/api/app/device_command_policy.py`, in
  `apps/worker/worker/main.py`, and in `apps/web/src/App.tsx`, all fetched
  at 39aaf91.
- There is no kill-switch or halt control: no `kill_switch`, `kill-switch`,
  or `halt` match in `main.py`, `device_command_policy.py`, or
  `worker/main.py`. The only "stop" in `main.py` is the per-agent-instance
  stop above (`main.py:2443`) and an error message string.
- **Pause is also missing:** no "pause" match in `main.py`,
  `worker/main.py`, or `App.tsx` at 39aaf91. There is a cancel route, but
  no pause/resume control, even though the design promises "pause/cancel"
  and section 3, engine 03 promises "pause/resume" for tasks.

**Deletion, corrected:** `ENGINES_STATUS.md` lists "owner account
deletion" under engine 25, but the code at 39aaf91 has no self-service
account deletion. There is no `DELETE /me` route in `main.py`. The only
account-delete route is `main.py:1835`
(`DELETE /api/v1/admin/accounts/{user_id}`, lockdown allowlist only).
`MASTER_PLAN_FULL_VERSION.md` section 3 states it directly: "Delete
account (DELETE /me): not built, held." Owner account deletion is
therefore **not built, held**, not a working engine 25 capability.

**Not verified:** whether any screen under `apps/web/src/screens/`
offers a pause, cancel, or stop control — the individual screens were not
fetched for this page, only `App.tsx`. Whether the design's "explanations"
promise (per-decision explanations to the owner) exists as a dedicated
module was not checked either. Both are marked not verified rather than
claimed either way.

## Status words (MASTER_PLAN_FULL_VERSION.md)

- Engine 25 as a whole: **Partial** — approvals, audit, cancel, and
  export exist; pause and emergency stop do not.
- Emergency stop: **not built**.
- Pause/resume: **not built**.
- Owner account deletion (DELETE /me): **not built, held** (master plan
  section 3; needs a real purge test on a throwaway account first).

## What "done" would look like

This page does not design the control; that is an owner/lead decision.
The minimum the design asks for is a single owner-only emergency stop
that halts queued work, in-flight work, and device commands together, is
audited like any other consequential action, and can be lifted only by
the owner. Until such a control exists, the honest statement is the one
above: there is no emergency stop module.

## Review notes (2026-12-05)

- New page, batch 10 task 362, branch `muse/p10-engine-25`, base 39aaf91.
  Confirmed the file did not exist at 39aaf91 (HTTP 404 from
  raw.githubusercontent.com) before creating it.
- Design source: `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`
  (sections 3 and 5), fetched at 39aaf91.
- Status record source: `docs/status/ENGINES_STATUS.md`, fetched at
  39aaf91; its engine 25 row ("Partial ... Missing: an emergency stop")
  agrees with the checks on this page.
- Master plan source: `MASTER_PLAN_FULL_VERSION.md` sections 3 and 9,
  fetched at 39aaf91.
- Code actually read at 39aaf91: `apps/api/app/main.py` (5,748 lines,
  searched for emergency / stop / kill-switch / halt / pause / cancel /
  approval / export / audit / delete routes), `apps/api/app/audit_export.py`
  (63 lines, read in full), `apps/api/app/device_command_policy.py`
  (searched for emergency / kill-switch / halt), `apps/worker/worker/main.py`
  (searched for emergency / kill-switch / halt / pause), and
  `apps/web/src/App.tsx` (searched for emergency / pause).
- No live deployment probe was run for this page; "exists" means the code
  is present at 39aaf91, not that the behaviour was tested live. Nothing
  here claims tested success.
- This page contains no Arabic copy, so no Arabic wording rule applies.
