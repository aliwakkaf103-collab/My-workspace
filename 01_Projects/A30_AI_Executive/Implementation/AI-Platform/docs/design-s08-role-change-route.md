# S08 design: role-change route with instant token revocation

Status: proposal for the owner's review. Nothing here is built yet.
Date: 2026-12-04, against main 17bdcd03.

## Where things stand

The hard part already exists. `app/roles.py::set_membership_role` changes a
tenant membership role and, in the same transaction, bumps
`users.token_version`. `deps.get_current_context` compares the access token's
`ver` claim against the DB value, so every access token issued under the old
role dies on the very next request. The change is audited as
`member.role_changed` with old and new role. Two tests pin this
(`test_role_change_ver_s08.py`).

What does not exist: nothing calls `set_membership_role`. There is no route,
no permission name for member management, and no UI. This doc designs the route.

## Proposed route

```
PATCH /api/v1/tenants/{tenant_id}/members/{user_id}/role
body: { "role": "admin" }            # one of owner, admin, operator, developer, viewer (Role enum)
200: { "user_id", "tenant_id", "old_role", "new_role", "changed": true,  "audit_event_id" }
200: { "user_id", "tenant_id", "old_role", "new_role", "changed": false }  # same role, no event, no ver bump
400: VALIDATION_ERROR                # unknown role
403: POLICY_DENIED                   # caller lacks member:write, or breaks an invariant below
404: NOT_FOUND                       # no active membership for user_id in tenant_id
```

- New permission `member:write` in `ROLE_PERMISSIONS`: OWNER has `*` so it is
  covered; add it explicitly to ADMIN only if the owner wants admins to manage roles
  (open question 1). Route guard: `require_perm("member:write")`.
- `tenant_id` must equal the caller's active tenant (`ctx.tenant_id`). Cross-tenant
  role management does not exist anywhere else in the API and this route is not
  the place to start.
- The handler calls `set_membership_role` inside one `db_session` transaction.
  On `changed: false` it returns without a ver bump and without an audit row,
  matching the helper's contract.

## Invariants (checked in the same transaction)

1. No self-change: `user_id == ctx.user_id` → 403. Prevents accidental
   self-lockout; the owner who needs their own role changed asks another owner.
2. Last-owner protection: demoting an OWNER (new role != owner) is refused when
   they are the only active owner left in the tenant. Count active owners in the
   same transaction before applying.
3. Target must be an ACTIVE member of the caller's tenant. Invited-but-not-accepted
   memberships keep their invite-flow role; changing them happens through the
   invite resend, not this route.

## Revocation semantics (the S08 point)

- Access tokens: killed instantly by the ver bump. This is already proven.
- Refresh tokens: `set_membership_role` leaves every refresh family valid, so a
  demoted user's next refresh mints an access token carrying the NEW role. For a
  pure role change that is the intended behavior: the session survives, the
  privileges follow the new role within one token TTL (15 min) at worst.
- Open question 2: on DEMOTION (rank goes down, e.g. admin → viewer), should the
  route also revoke the target's refresh families (`sessions_api` already has
  that helper, used by S07 sign-out-everywhere) and force a fresh login? My
  recommendation: yes on demotion, no on promotion. A demotion is usually a
  trust event; making the person re-authenticate is cheap and reads clearly in
  the audit trail. It is one extra call in the same transaction.

## Related gap this doc does not fix (flagged, not built)

`tiers.py::set_access_tier` (S16) changes `users.access_tier` without bumping
`token_version`. A tier REVOCATION (e.g. subscriber → chat_user) therefore
leaves already-issued access tokens valid until they expire; the tier claim in
the token is informational only, but `require_tier` reads the DB on every
request, so enforcement is actually immediate. The only stale artifact is the
JWT claim shown to the client. Open question 3: bump `ver` in `set_access_tier`
when rank goes down, for the same reason as question 2. Low cost, same pattern.

## Test plan (to build after approval)

1. Route exists, owner can change a member's role; response carries old/new and
   the audit id; the audit row is `member.role_changed`.
2. Old access token of the target is rejected (403/401) immediately after the
   change; a fresh login or refresh yields a token with the new role.
3. Self-change → 403. Last-owner demotion → 403 and role unchanged.
4. Unknown role → 400; non-member → 404; member without `member:write` → 403.
5. No-op change → `changed: false`, no ver bump, no audit row.
6. (If question 2 lands as recommended) demotion revokes refresh families:
   target's refresh token returns 401; promotion does not.

## Open questions for the owner

1. Does ADMIN get `member:write`, or is role management owner-only?
2. Demotion also revokes refresh sessions (recommended yes)?
3. Also bump `ver` on tier revocation in `set_access_tier` (recommended yes)?
4. Route shape OK (`PATCH /tenants/{t}/members/{u}/role`), or prefer
   `/api/v1/memberships/{user_id}/role` scoped to the active tenant implicitly?

## Implementation note (when approved)

New module `apps/api/app/member_roles_api.py` with `register_member_roles(app)`,
one import + one register line in `main.py`, contract class
`MembershipRoleChangeRequest` appended to `contracts/__init__.py`, openapi path
appended, tests in `tests/unit/test_member_roles_route_s08.py`. No migration
needed (all columns exist).

## Review notes (2026-12-05)

Checked against live main 3211453d (2026-12-05). This doc is a 2026-12-04 proposal; the route has since been built, and the route and role names below have drifted from the code.

1. Role list is wrong. The doc says the body role is "one of owner, admin, operator, developer, viewer (Role enum)". The live `Role` enum (`packages/domain/domain/__init__.py`) is owner, admin, operator, developer, reviewer, member — there is no `viewer`, and `reviewer` and `member` are missing from the doc. The `MembershipRoleChangeRequest` contract comment and the route's `_ROLE_RANK` table agree on the six values.
2. "Nothing here is built yet" / "There is no route" is stale. The route exists: `apps/api/app/member_roles_api.py` implements `PATCH /api/v1/tenants/{tenant_id}/members/{user_id}/role`, imported and registered in `apps/api/app/main.py` (lines 128, 5748). The contract `MembershipRoleChangeRequest` exists in `packages/contracts/contracts/__init__.py`, and the route is pinned by `tests/unit/test_member_roles_route_s08.py` (7 tests).
3. The guard is not the proposed `member:write`. No `member:write` permission exists in `ROLE_PERMISSIONS` (`packages/policies/policies/__init__.py`). The built route guards with `require_tier("super_admin")` plus the lockdown allowlist (`_require_owner_allowlist`), so role management is platform-owner-only. Open question 1 is therefore answered in code as owner-only, not as tenant-owner/admin delegation.
4. Open question 2 is answered in code as recommended: on demotion the route revokes the target's refresh families in the same transaction (`sessions_api.revoke_all_for_user_conn`, audit action `member.role_changed.demotion_revoke`); a revoke failure rolls the role change back. Pinned by route tests 02 and 07. The live 200 response also carries `demoted` and `sessions_revoked`, which the doc's response shape does not show.
5. Open question 3 is answered in code: `tiers.py::set_access_tier` now bumps `users.token_version` on tier revocation (comment cites "S08 (Ali, 2026-12-04)"), so the "Related gap" section is closed, not open. Pinned by `tests/unit/test_tier_revoke_ver_s08.py`.
6. Still accurate, verified live: `app/roles.py::set_membership_role` bumps `token_version` in the same transaction, audits `member.role_changed` with old/new role, returns `None` on no-op, raises `ValueError` on unknown role and `LookupError` with no active membership; `deps.get_current_context` rejects a stale `ver` claim with 401; `test_role_change_ver_s08.py` pins this with exactly two tests; `sessions_api.revoke_all_for_user_conn` is the helper S07 sign-out-everywhere uses.
