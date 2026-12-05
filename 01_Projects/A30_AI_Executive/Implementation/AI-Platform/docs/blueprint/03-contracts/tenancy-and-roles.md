# Contract: tenancy, roles, access tiers and row-level security

Shared contract for M1 to M12. Read at base `origin/main` `b59ecd23`.

## 1. Tenant model

- Every workspace is a row in `tenants`. Every tenant-owned table carries `tenant_id` and is protected by row-level security (RLS) (`docs/dev/DB_TABLES_OVERVIEW.md`).
- A user belongs to a tenant through `tenant_memberships` (`role`, `status`). `POST /auth/register` creates a tenant, a user, an owner membership and a primary project (`register_account`, `apps/api/app/main.py`).
- The tenant of a request comes from the access token claim `tenant_id`, checked against an active membership, active user and active tenant (`get_current_context`, `apps/api/app/deps.py` line 41). Clients never send a tenant id to choose their tenant on normal routes.
- `TenantContext` (`packages/domain/domain/__init__.py` line 134): `tenant_id`, `user_id`, `role`, `correlation_id`, `trace_id`, `access_tier` (default `chat_user`). Route handlers read these from `ctx` and nothing else.

## 2. How RLS is applied

- Policy `tenant_isolation` on each tenant table is `USING` and `WITH CHECK` on `tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid` (`migrations/versions/0002_p1_rls_and_core_tables.py` lines 182 to 192, and the same pattern in `0009`). `FORCE ROW LEVEL SECURITY` is on. `tenant_memberships` also has a self-read policy keyed on `app.user_id` (`0009`, line 32).
- The runtime connects as the restricted role `ai_app_user` (created in migration `0008`). `DBConnection.set_tenant_context` runs `SET LOCAL ROLE ai_app_user` and `set_config('app.tenant_id', ..., true)`; `set_user_context` does the same for `app.user_id` (`apps/api/app/db.py` lines 800 to 812). Both are transaction-local and re-applied after commit and rollback (`_restore_context`). `POSTGRES_ENFORCE_APP_ROLE` (default `true`) controls the role switch.
- Rule for builders: open every database session for tenant data with `db_session(tenant_id=ctx.tenant_id)`. Never use the owner connection for request handling. A query that omits `tenant_id` in SQL is still bounded by RLS, but write the `WHERE tenant_id = ?` anyway (the existing routes do).
- A new tenant table needs a migration that adds `tenant_id`, enables and forces RLS, and creates the `tenant_isolation` policy, plus grants for `ai_app_user`. `scripts/rls_probe.py db` is the check: it lists every table with a `tenant_id` column and probes it. `tests/unit/test_rls_probe_s18.py` fails when a tenant table lacks RLS.
- `audit_events` is append-only for the app role (`APPEND_ONLY` in `scripts/rls_probe.py`).

## 3. Roles

`Role` enum (`packages/domain/domain/__init__.py` line 7): `owner`, `admin`, `operator`, `developer`, `reviewer`, `member`.

Permissions are strings `<area>:<action>` in `ROLE_PERMISSIONS` (`packages/policies/policies/__init__.py`). `owner` has `*`. `has_permission(role, permission)` (line 74) is the only check. Areas in use: `project`, `agent`, `task`, `memory`, `approval`, `audit`, `soc`, `conversation`, `device`, `document`, `skill`, `integration`, `usage`, `budget`, `notification`. Actions seen: `read`, `write`, `approve`, `delete`, `decide`, `respond`.

| Role | Summary of what the table grants (read from the file) |
|---|---|
| `owner` | everything |
| `admin` | read and write on most areas, approve agents, memory and skills, decide approvals, read audit, SOC read, write and respond, write budgets |
| `operator` | read projects, read and write agents and tasks, memory read and write, decide approvals, devices and documents read and write |
| `developer` | project read and write, agents, tasks, memory read and write, documents, skill read and write |
| `reviewer` | read most areas, approve memory and skills, decide approvals, read audit, SOC read, write, respond |
| `member` | read projects and agents, read and write tasks, conversations, devices, documents, memory read |

Use the table in the file, not this summary, when deciding a permission. A new capability adds a permission string to `ROLE_PERMISSIONS` and a test; it does not add a role.

Route guard: `Depends(require_perm("area:action"))` (`deps.py` line 128). It answers 403 `POLICY_DENIED` with "Missing required permission: <permission>".

## 4. Access tiers (independent of role)

`AccessTier` (`packages/domain/domain/__init__.py` line 15): `super_admin`, `subscriber`, `chat_user`. Default `chat_user`. The tier is a claim in the access token (`tier`) and a column `users.access_tier`.

- `require_tier(minimum)` (`deps.py` line 140): ranks `chat_user` 0, `subscriber` 1, `super_admin` 2. An account whose email is on the owner allowlist counts as `super_admin`. Denial is 403 `POLICY_DENIED` "Owner account only".
- `require_subscriber_scope` returns an `OwnScope` for own-data queries (`OwnScope.where()`), 403 "Subscriber access required" below `subscriber`. It is deliberately not wired onto any route yet (docstring, `deps.py`).
- `require_chat_user_scope(area)`: a `chat_user` may use only the areas in `CHAT_USER_AREAS = {"chat", "memory_own"}`, wired as "chat" onto Conversations routes.
- The backfill of tiers is undecided in the code comments (ADR-0002). Do not make a route depend on `subscriber` unless the lead decides it.

## 5. Owner allowlist and lockdown

`allowed_emails()` reads `A30_LOCKDOWN_ALLOWED_EMAILS` (`apps/api/app/lockdown.py` line 26). With `A30_LOCKDOWN` on, only those emails register or are kept active, and other callers get 403 `ACCESS_LOCKED` or `REGISTRATION_CLOSED`. Admin routes check the allowlist directly (for example `audit_export.py` line 28, "Owner account only"). Names only: see [env-names.md](env-names.md).

## 6. Devices and other non-user principals

- A paired phone authenticates with `Bearer dvt.<tenant>.<secret>` on device routes only (`get_device_context`, `apps/api/app/device_pairing.py` line 249). It has a tenant but no role. The device-command allowlist is in `device_command_policy.py` (`docs/android-phone-control.md`).
- The worker and scripts run with their own database access; they do not use tokens. Worker queries still run under `db_session(tenant_id=...)` per tenant (`dispatch_outbox_events`, `apps/worker/worker/main.py` line 782).
- Approvals gate risky actions: `requires_human_approval(autonomy_level, risk_level)` in `packages/policies/policies/__init__.py` line 79 returns true for `critical` risk and for `L1_SUGGEST` autonomy. At `L2_INTERNAL` and `L3_LIMITED` it requires approval for medium risk and above. At `L4_DELEGATED` and `L5_BOUNDED_AUTO` it requires approval for high risk and above. Any other value requires approval.

## 7. Contract rules

1. Cross-tenant access answers 404 for a resource id (not 403), so existence is not leaked. This is what `scripts/rls_probe.py api` expects (`test_api_denies_cross_tenant_access_with_404`).
2. Never trust a `tenant_id`, `user_id` or `role` from a request body.
3. A milestone that needs a new permission lists it in its HANDOFF and edits `ROLE_PERMISSIONS` itself in its own patch, with tests.
4. A milestone that needs a new table follows section 2 and [data-models.md](data-models.md).

## Not verified

Not run against Postgres. The exact `CREATE POLICY` text for tables added after `0009` were not read. Role summaries are condensed from `ROLE_PERMISSIONS` and may omit entries.
