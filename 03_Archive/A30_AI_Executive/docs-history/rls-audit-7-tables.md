# RLS audit: the 7 prod tables without row-level security

Date: 2026-12-04 (v2), against main bc179dd7. Author: builder B2, for the lead.
Scope: contacts, users, tenants, email_login_codes, invite_codes, mail_deliveries, password_reset_tokens.

v2 supersedes the v1 session model. The lead verified on the live DB: the API and
worker connect AS `ai_app_user` (DATABASE_URL role); the owner role is used only by
alembic at migration time. v1 assumed bare sessions run as the owner role, and the
"FORCE RLS with no ai_app_user policy" design built on that would have denied the
runtime role outright - locking out email login and password reset. Drafts 0037/0038
were dropped unmerged for that reason.

## Session model (corrected)

Every runtime access is one of:

- **base** - ai_app_user, no GUCs (pre-auth flows, worker/system passes)
- **user-ctx** - ai_app_user + app.user_id (authenticated, pre-tenant discovery)
- **tenant-ctx** - ai_app_user + app.tenant_id (normal tenant work)

`set_user_context` / `set_tenant_context` set the GUCs (transaction-local,
re-applied after commit; SET LOCAL ROLE is a no-op when already ai_app_user).
The owner role appears only in alembic. Consequence: any RLS policy keyed on a GUC
denies base sessions, and FORCE RLS with no policy denies everything at runtime.
RLS therefore fits ONLY tables whose every access runs under a session carrying the
matching GUC.

RLS precedent: tenant tables use `tenant_id = NULLIF(current_setting('app.tenant_id', true),'')::uuid`;
contact_tags (0027) uses the same shape with app.user_id. ENABLE + FORCE everywhere.

## contacts - DONE, live via 0036

10 access sites, every one in a user-ctx session and filtered by `user_id = ?` in SQL:
- main.py 1887-1948: list/create/update/delete contacts (4 routes, each `db_session()` + `set_user_context`)
- contacts_tags.py: search (61), tag list (72), tag set (85) - all `set_user_context`
- contacts_import.py 87-110: import - `db_session()` + `set_user_context`

No base-session or tenant-ctx access exists, so the user_id-GUC policy changes no
runtime behavior. Shipped as migration 0036_contacts_rls (merged, main bc179dd7):
ENABLE + FORCE RLS, policy `user_id = NULLIF(current_setting('app.user_id', true),'')::uuid`
(USING + WITH CHECK), plus an idempotent GRANT to ai_app_user.

## The four pre-auth / bookkeeping tables - RLS does not fit; accepted risk, app-layer control

Common shape: these tables are touched on base sessions (ai_app_user WITHOUT any GUC),
because they are used before or outside any authenticated context. No GUC-keyed policy
can admit exactly the right rows for a base session, and a policy-free FORCE RLS would
lock the runtime role out of login, invites, mail logging and password reset. RLS is
therefore NOT applied to them. Mitigating facts: they store only hashes
(code_hash / token_hash), never plaintext secrets, and every access path is
application-layer controlled (rate limits, owner allowlist checks, generic
non-enumerating responses). Accepted risk, documented here; revisit only if the
session architecture changes (e.g. a dedicated pre-auth role).

Per-table site inventory (kept from the audit; session kinds still accurate):

### email_login_codes - 19 sites

- base (pre-auth, 15): request/verify registration and login codes
  (main.py 515-573, 757, 798-808, 829-843, 938, 951-956), admin disable fallback (1812).
- user-ctx (3): admin_delete_account deletes on the owner-checked conn
  (main.py 1819, 1830); admin_purge.py:78 after set_user_context at :75.
- db.py:933 is a schema compat ALTER, not data access.

### invite_codes - 7 sites

- base (pre-auth): register with invite (main.py 554, 610, 646).
- tenant-ctx: owner invite management - create/list/revoke
  (main.py 1524, 1551, 1576, 1582; `db_session(tenant_id=ctx.tenant_id)`).

### mail_deliveries - 8 sites

- base: security_digest worker count + insert (82, 127).
- mixed by caller: _record_mail_delivery (main.py 741) and the transactional_mail
  rate guard (272, 279) run on the caller's session - bare for pre-auth sends,
  user-ctx elsewhere (password-reset failure path 1346; txmail sessions 146-158).
- user-ctx: admin email log (main.py 1719) and admin retry-failed (1754, 1762),
  both behind `_require_owner_conn`.

### password_reset_tokens - 6 sites

- base: confirm_reset token lookup (main.py 1417-1418).
- user-ctx: request flow update+insert (1382-1393), confirm flow update (1426-1434),
  failure-path cleanup (1343-1345).
- tenant-ctx: closing UPDATE at 1467 runs under the last set_tenant_context.

## users - audit only, defer

53 access sites across 12 files: login/register (base, pre-auth), get_current_context
(base, resolves membership), sessions_api (user-ctx), admin/purge (mixed), workers (base).
The table is the identity backbone used BEFORE any context exists; any policy would have
to admit base + user-ctx + tenant-ctx sessions, which is no isolation at all. Defer until
the ADR-0002 backfill settles; 0036 did not touch it.

## tenants - audit only, defer

23 access sites across 10 files, all three session kinds (register creates tenants
base-side; device_pairing, workers, digest, retention, budget warnings run base or
tenant-ctx). Same reasoning as users: defer.

## Summary

| table | RLS status |
| --- | --- |
| contacts | LIVE (0036, user_id GUC policy) |
| email_login_codes, invite_codes, mail_deliveries, password_reset_tokens | no RLS by design: base-session access, hashes only, app-layer control (accepted risk) |
| users, tenants | deferred (identity backbone, pre-context access) |
