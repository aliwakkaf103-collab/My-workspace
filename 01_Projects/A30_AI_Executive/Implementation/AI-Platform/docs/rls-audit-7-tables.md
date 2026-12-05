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

## Review notes (2026-12-05)

- Reviewer: Muse, task 77 (batch 4), branch `muse/rls-audit-doc-review`. Docs only;
  findings unchanged; no body text rewritten.
- Files verified live (HTTP 200 via raw.githubusercontent.com, main as fetched
  2026-12-05): this file, `docs/RLS_EMAIL_LOGIN_CODES_FINDING.md`, and
  `apps/web/src/i18n/arCopy.test.ts` (read first, before any Arabic wording decision).
  Neither doc contains Arabic strings, so the tanwin-then-alef rule and
  the sfStep2 "(manifest)" rule do not apply here; no Arabic wording was changed.
- Path disambiguation (checked live): every "main.py" line ref means
  `apps/api/app/main.py`; "db.py" means `apps/api/app/db.py`; "contacts_tags.py" /
  "contacts_import.py" mean `apps/api/app/contacts_tags.py` /
  `apps/api/app/contacts_import.py`; "admin_purge.py" means
  `apps/api/app/services/admin_purge.py`.
- Line-number drift (checked against live main as fetched 2026-12-05; the body refs
  were written against main bc179dd7 on 2026-12-04 and are kept as written): contacts
  routes now at main.py 1937-2010 (list 1937, create 1953, update 1969, delete 1989)
  vs 1887-1948 in the body; email-code request 821 / verify 860; register/code 573;
  admin invites create 1564, list 1597, revoke 1621; password-reset confirm route
  1456 (token lookup inside it); `_record_mail_delivery` def 779;
  `admin_delete_account` 1836; admin_purge service deletes `email_login_codes` at
  :137 after `set_user_context` at :133/:136; contacts_tags `set_user_context` at
  :61/:74/:88; db.py schema-compat ALTERs around :933 confirmed (conversations /
  invite_codes columns).
- Claims spot-checked live and confirmed (sources named):
  `migrations/versions/0036_contacts_rls.py` has ENABLE + FORCE RLS, policy
  `user_isolation` with the exact user_id GUC expression quoted in the body, plus the
  idempotent GRANT to ai_app_user; `migrations/versions/0027_contact_tags.py` exists;
  `db.py:798-815` `set_user_context` / `set_tenant_context` set the GUCs
  transaction-locally and re-apply after commit via `_restore_context`; the contacts
  list route still runs `db_session()` + `set_user_context`.
- Not re-verified (no DB access, no build/test run — the lead verifies): the per-table
  site counts (19 / 7 / 8 / 6, 53, 23, 10) beyond the anchors above, and the
  users/tenants deferral reasoning. Kept as written.
- Open item: when the lead next edits this doc, re-anchor the main.py line numbers to
  the then-current main, or drop line numbers in favour of route/function names —
  they survive refactors, while line numbers drifted ~+15-50 lines in one day.
- Second pass (task 173, branch `muse/code-rls-audit`), checked against live
  main 3211453d ("MUSE_TASKS: batch 7 (179-228)", 2026-12-05T11:16:22+03) as
  fetched 2026-12-05 via raw.githubusercontent.com. Body line refs are kept as
  written (anchored to bc179dd7); the current-main anchors are recorded here.
  No body text changed: every claim spot-checked still holds in substance.
- Current-main anchors (all in `apps/api/app/main.py` unless stated):
  contacts routes 1937/1953/1969/1989 (unchanged since the task-77 pass), each
  `db_session()` + `set_user_context` with `user_id = ?` in SQL, and no other
  contacts-table access exists (`admin_purge.py` has none); contacts_tags
  `set_user_context` :61/:74/:88; contacts_import :87-88; `admin_purge.py`
  deletes `email_login_codes` at :137 after `set_user_context` at :133/:136;
  `db.py` `set_user_context` :798, `set_tenant_context` :806, `_restore_context`
  :813 (all unchanged); schema-compat ALTER block ~:924-937, invite_codes
  access_tier ALTER at :936.
- email_login_codes: `request_email_code` def 822, `verify_email_code` def 861
  (both bare `db_session()`, no GUCs — base); INSERTs store `code_hash` only
  (:607/:850/:983). `admin_delete_account` def 1836, deletes at 1870/1881 on
  the owner-checked conn; disable-fallback DELETE at 1863.
- invite_codes: register lookups 588/644/684 (base); create 1565, list 1598,
  revoke 1622 — all `db_session(tenant_id=ctx.tenant_id)` (tenant-ctx). Raw
  count in main.py is 7 occurrences, matching the doc's 7 sites.
- mail_deliveries: `_record_mail_delivery` def 779; `admin_email_log` def 1759
  and `admin_email_retry_failed` def 1791, both behind `_require_owner_conn`;
  retry SELECT :1805, UPDATE :1813. The rate guard has moved out of main.py
  into `apps/api/app/services/transactional_mail.py`: `check_mail_rate_guard`
  def :252, COUNT queries :274/:281 (main.py 272-279 today is CORS config, not
  the guard). `security_digest.py` COUNT :82 (unchanged), INSERT :129 (body
  says 127). `transactional_mail.py` `owner_gmail_token` :135-166 opens a bare
  session then a tenant session, matching the mixed-session note.
- password_reset_tokens: request def 1406 (UPDATE :1436, INSERT :1444, token
  stored as `token_hash`); failure-path cleanup UPDATE :1396; confirm def 1457
  (lookup SELECT :1469, `set_user_context` :1477, UPDATE :1485,
  `set_tenant_context` :1501, closing UPDATE :1518). Raw count in main.py is 6
  occurrences, matching the doc's 6 sites.
- Migrations (checked live): no migration after 0036 touches RLS on the 7
  tables; latest is 0039_perf_indexes. `0036_contacts_rls.py` still has ENABLE
  + FORCE, policy `user_isolation` with the exact GUC expression quoted in the
  body, and the idempotent GRANT; `0027_contact_tags.py` the same shape.
  Caution: the numbers 0037/0038 were reused — `0037_agent_registry_m7` (RLS
  only on the new agent_evaluations/agent_messages/supervisor_findings tables)
  and `0038_drop_duplicate_indexes` now exist on main, so the body's "Drafts
  0037/0038 were dropped unmerged" means the RLS drafts of that day, not that
  no 0037/0038 migration exists.
- Checked, no impact on this doc: the B057 audit change, the CSP Report-Only
  header and the phone-control kinds that landed 2026-12-05 — none appears in
  `main.py` and none touches the 7 tables' RLS status.
- Not re-verified (no DB access, no build/test run — the lead verifies): the
  per-table site counts (19 / 8, 53, 23) beyond the raw-occurrence checks above
  (invite_codes 7 and password_reset_tokens 6 match exactly; email_login_codes
  has 19 occurrences in main.py plus admin_purge.py:137 plus the db.py ALTER,
  so its "19 sites" groups statements per flow), and the users/tenants
  deferral reasoning. No Arabic strings in this file, so the tanwin-then-alef
  rule does not apply here.
