# 09 Ownership: M07 to M12

One place to see, per milestone, what it owns, what it may only touch narrowly, and what it must leave alone. Copied from the "data it owns", "files it owns" and "files it must not touch" sections of each `04-sections/Mxx/HANDOFF.md` (the HANDOFF stays the source). M10 has no HANDOFF on this base.

## M07 Multi-agent ([HANDOFF](04-sections/M07-multi-agent/HANDOFF.md))

- **Tables owned:** `agent_definitions`, `agent_instances`, `agent_evaluations`, `agent_messages`, `supervisor_findings`. Proposed: `agent_messages.from_agent_key`, `to_agent_key`, `supervisor_findings.escalated_at`. Reads, does not own: `tasks`, `notifications`, `users`.
- **Owns:** `apps/api/app/agent_registry.py`, `agent_definition_ops.py`, `services/agent_presets.py`, `apps/worker/worker/agents.py`, `catalog_validation.py`. New: `agent_resolver.py`, `handoff.py`, `eval_suites.py`, tests `test_agent_resolver_m7.py` and three more, `docs/MULTI_AGENT_M7.md`.
- **Narrow edits:** the step loop and synthesis call in `apps/worker/worker/main.py`; one registration line in `apps/api/app/main.py`.
- **Must not touch:** `packages/policies/policies/__init__.py`, `packages/providers/providers/tool_gateway.py`, `router.py`, `apps/api/app/deps.py`, `envelope.py`, migrations 0001 to 0039, `soc_agent.py`, `queue.py`, `stale_recovery.py`, `apps/skill_runner/`, `apps/web/`, `apps/android/`, `openapi.yaml`, CI workflows.
- **Env names:** existing `A30_SUPERVISOR_SCAN_ENABLED`, `A30_SUPERVISOR_SCAN_INTERVAL_SECONDS`; proposed `A30_REGISTRY_AGENTS_ENABLED`, `A30_SUPERVISOR_LOW_CONFIDENCE`.

## M08 Proactive monitoring ([HANDOFF](04-sections/M08-proactive-monitoring/HANDOFF.md))

- **Tables owned:** `notification_prefs`, `user_settings` `quiet_*` keys. `notifications` is shared with task completion and Gmail maintenance, so M08 does not own its schema. Proposed: `monitors`, `notification_snoozes`, both with RLS.
- **Owns:** `apps/api/app/services/monitors.py`, `quiet_hours.py`, `notification_prefs.py`, `notification_relevance.py`, `backup_status.py`, `services/budget_warnings.py`. New: `monitors_api.py`, `notification_snooze.py`, tests, `docs/MONITORING_M8.md`.
- **Narrow edits:** `run_monitors_safely` and the loop block in `apps/worker/worker/main.py`; one registration line in `main.py`.
- **Must not touch:** `queue.py`, `stale_recovery.py`, `heartbeat_feed.py`, `soc_agent.py`, `packages/policies/policies/__init__.py` (the `monitor:write` permission is requested from the lead), `deps.py`, `envelope.py`, `scripts/neon_backup.py` and backup workflows, migrations 0001 to 0039, `apps/web/`, `apps/android/`, `render.yaml`, `openapi.yaml`, CI workflows.
- **Env names:** existing monitor, backup and budget names (see the HANDOFF); proposed `A30_MONITORS_MAX_PER_TENANT`, `A30_MONITORS_MIN_INTERVAL_MINUTES`.

## M09 Telegram ([HANDOFF](04-sections/M09-telegram-channel/HANDOFF.md))

- **Tables owned:** one new link table (tenant, user, Telegram chat id, created_at, revoked_at) with RLS and a migration.
- **Owns:** new `apps/api/app/channels/telegram.py` (or one flat module), its test file and migration, a `docs/dev/api/` page.
- **Must not touch:** `apps/api/app/security.py`, auth routes and cookies, phone control, voice and email modules; `main.py` except one registration line.
- **Env names:** `TELEGRAM_BOT_TOKEN`, `TELEGRAM_WEBHOOK_SECRET` (values only in the host dashboard).

## M10 Security team

No HANDOFF on this base, so no ownership can be stated. The M12 HANDOFF names M10 as an owner of sections M12 must not touch, and the M07 HANDOFF says the Auditor role's permission set is requested from the lead. Unverified: what files M10 will own.

## M11 Money sense ([HANDOFF](04-sections/M11-money-sense/HANDOFF.md))

- **Tables owned:** none. Reads `usage_records` and the budget tables. One new tenant table only if scores are stored (decided in the first docs patch).
- **Owns:** `apps/api/app/cost_forecast.py`, `tests/unit/test_cost_forecast_m11.py`, a new scoring module with tests, usage and forecast screen code under `apps/web/src/screens/`, `docs/dev/api/` pages.
- **Must not touch:** `services/budget.py` and `budget_warnings.py` enforcement logic, `usage_purpose.py` labels, approval and governance enforcement code.
- **Env names:** none new.

## M12 Lab and release hardening ([HANDOFF](04-sections/M12-lab-and-release-hardening/HANDOFF.md))

- **Tables owned:** none at the start; staging uses its own Neon branch with synthetic data.
- **Owns:** `docs/LOAD_AND_ZAP.md`, `tests/load/`, `.github/workflows/a30-zap-baseline.yml`, new `docs/STAGING_LAB.md`, a staging entry in `render.yaml` only after the lead approves.
- **Must not touch:** the production service entry and settings in `render.yaml`; `PRODUCTION_HOSTS` in `tests/load/target_guard.py` may only grow; migrations unless numbered by the lead; `apps/api/app/` auth, tenancy and RLS code; sections owned by M06, M07, M10.
- **Env names:** reuse `APP_ENV` (value `staging`), `DATABASE_URL`, `CORS_ALLOWED_ORIGINS`, `COOKIE_SECURE`, `A30_WORKER_DISABLED`.

## Gaps found while compiling this table

1. **M07 and M08 cannot update `openapi.yaml`, and both are barred from `apps/web/`.** Both add routes (M07: evaluations and messages already exist; M08: `monitors_api.py`) and M08 gap 4 wants a one-tap mute in settings, which is web work. Someone must own `openapi.yaml` updates and the settings UI. Needs a lead decision. (`openapi.yaml` is checked against the docs by `scripts/check_api_reference.py` and against the app by the drift scripts.)
2. **`apps/worker/worker/agents.py`:** M07 owns it; M05's HANDOFF allows a one-line `allowed_tools` edit there. Agree the order of the two patches.
3. **`apps/worker/worker/main.py`:** M07 and M08 each have a narrow edit. Merge one before the other builder rebases.
4. **`budget_warnings.py`:** M08 owns it and M11 must not touch its enforcement logic. Consistent, but M11's screens read the same budget data; no write path crosses.
5. **M12 migrations:** M12 may not add a migration without a lead number; if promotion evidence needs a table the lead must assign it.

## Not verified

- Paths were copied from the HANDOFFs and not each opened; sampled ones exist (see 06-independence-matrix.md, in the core blueprint patch).
- Whether the HANDOFFs' "must not touch" lists conflict with their own "build" lists beyond gap 1 was not checked line by line.
