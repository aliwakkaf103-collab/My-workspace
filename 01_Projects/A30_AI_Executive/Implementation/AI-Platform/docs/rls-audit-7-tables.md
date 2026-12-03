# RLS audit: the 7 prod tables without row-level security

Date: 2026-12-04, against main 17bdcd03. Author: builder B2, for the lead's Neon-branch rehearsal.
Scope: contacts, users, tenants, email_login_codes, invite_codes, mail_deliveries, password_reset_tokens.

## Session model (how to read "session" below)

Every request gets a fresh connection as the DATABASE_URL role (the owner role).
Only when code calls `set_user_context(...)` or `set_tenant_context(...)` does the
session `SET LOCAL ROLE ai_app_user` and set the `app.user_id` / `app.tenant_id` GUCs
(transaction-local, re-applied after commit). So every access is one of:

- **base** - owner role, no GUCs (pre-auth flows, worker/system passes, admin fallback sessions)
- **user-ctx** - ai_app_user + app.user_id (authenticated, pre-tenant discovery)
- **tenant-ctx** - ai_app_user + app.tenant_id (normal tenant work)

RLS precedent: tenant tables use `tenant_id = NULLIF(current_setting('app.tenant_id', true),'')::uuid`;
contact_tags (0027) uses the same shape with app.user_id. ENABLE + FORCE everywhere.

## contacts - READY, covered by draft migration 0036

10 access sites, every one in a user-ctx session and filtered by `user_id = ?` in SQL:
- main.py 1887-1948: list/create/update/delete contacts (4 routes, each `db_session()` + `set_user_context`)
- contacts_tags.py: search (61), tag list (72), tag set (85) - all `set_user_context`
- contacts_import.py 87-110: import - `db_session()` + `set_user_context`

No base-session or tenant-ctx access exists. Draft 0036 mirrors 0027:
ENABLE + FORCE RLS, policy `user_id = NULLIF(current_setting('app.user_id', true),'')::uuid`
(USING + WITH CHECK), plus an idempotent GRANT to ai_app_user. No app-code change needed.

## users - audit only, defer

53 access sites across 12 files: login/register (base, pre-auth), get_current_context
(base, resolves membership), sessions_api (user-ctx), admin/purge (mixed), workers (base).
The table is the identity backbone used BEFORE any context exists; any policy would have
to admit base + user-ctx + tenant-ctx sessions, which is no isolation at all. Defer until
the ADR-0002 backfill settles; no part of 0036 touches it.

## tenants - audit only, defer

23 access sites across 10 files, all three session kinds (register creates tenants base-side;
device_pairing, workers, digest, retention, budget warnings run base or tenant-ctx).
Same reasoning as users: defer.

## email_login_codes - NOT ready: 3 of 19 sites run under ai_app_user

- Base (pre-auth, 15 sites): request/verify registration and login codes
  (main.py 515-573, 757, 798-808, 829-843, 938, 951-956), admin disable fallback
  (main.py 1812, bare dis_conn).
- user-ctx (ai_app_user, 3 sites): admin_delete_account primary path deletes on the
  owner-checked conn (main.py 1819, 1830 - session got set_user_context at 1790);
  admin_purge.py:78 deletes after set_user_context at line 75.
- 1 more: db.py:933 is a schema compat ALTER, not data access.

Fix before RLS: in admin_delete_account and purge_user, run the email_login_codes
DELETE on a fresh base session (or before set_user_context). One-line moves.

## invite_codes - NOT ready: 4 of 7 sites run under ai_app_user (tenant-ctx)

- Base (pre-auth): register with invite (main.py 554, 610, 646).
- tenant-ctx (ai_app_user): owner invite management - create/list/revoke
  (main.py 1524, 1551, 1576, 1582; `db_session(tenant_id=ctx.tenant_id)`).

Fix before RLS: invite management does not need a tenant session (the table has no
tenant_id); switch those three routes to bare `db_session()` + owner check.

## mail_deliveries - NOT ready: 4 of 8 sites run under ai_app_user

- Base: security_digest worker count + insert (82, 127).
- Mixed by caller: _record_mail_delivery (main.py 741) and the transactional_mail
  rate guard (272, 279) run on the CALLER's session - sometimes bare (pre-auth sends),
  sometimes user-ctx (e.g. password-reset failure path at 1346, txmail sessions at
  146-158 of that file).
- user-ctx (ai_app_user): admin email log (main.py 1719) and admin retry-failed
  (1754, 1762) - both call `_require_owner_conn`, which sets user context.

Fix before RLS: the rate guard and delivery insert should take a dedicated base
connection (they are owner-level bookkeeping, never tenant data), and the two admin
routes can run the owner check on a separate short session so the log SELECT stays base.

## password_reset_tokens - NOT ready: 4 of 6 sites run under ai_app_user

- Base: confirm_reset token lookup (main.py 1417-1418).
- user-ctx: request flow update+insert (1382-1393), confirm flow update (1426-1434),
  failure-path cleanup (1343-1345).
- tenant-ctx: final per-membership loop then the closing UPDATE at 1467 runs under the
  last set_tenant_context.

Fix before RLS: reorder so token-table writes happen before set_user_context /
set_tenant_context, or on a dedicated base session. The user/tenant context in these
functions exists for the users/refresh_tokens/audit writes, not for the token table.

## Recommendation

Ship 0036 with contacts only (this branch). For each auth-token table, the code moves
above are small and mechanical; once a table's accesses are all base-session, the
"ENABLE + FORCE RLS, no policy for ai_app_user" step is a two-line migration per table.
One rehearsal note for the Neon branch: with FORCE RLS and no policy, the OWNER role is
also denied unless it has BYPASSRLS - verify `SELECT rolbypassrls FROM pg_roles WHERE
rolname = current_user` on the branch before declaring the no-policy shape safe for the
base-session flows. If it is false, add an explicit `TO <owner>` permissive policy
(capture the name from current_user in a DO block) instead.
