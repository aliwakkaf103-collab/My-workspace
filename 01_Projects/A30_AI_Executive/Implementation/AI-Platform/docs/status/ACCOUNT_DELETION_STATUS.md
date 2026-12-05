# Account deletion status

Status date: 2026-12-05. Account deletion is NOT self-service. There is no
"delete my account" button in the app and no `DELETE /me` route in the API.
Deletion is an owner-only action.

## What exists today

- The only account-deletion route is `DELETE /api/v1/admin/accounts/{user_id}`
  (`apps/api/app/main.py:1835`). It is owner-only: the caller's email must be on
  the owner allowlist, or the call is refused with 403 `POLICY_DENIED`
  (`apps/api/app/main.py:1843-1844`, `admin_delete_account`). It refuses to delete an owner-allowlisted
  account with 409 `CONFLICT` (`apps/api/app/main.py:1848-1849`, `admin_delete_account`).
- On PostgreSQL the route calls `purge_user`
  (`apps/api/app/services/admin_purge.py`, `purge_user`), which deletes the user's solo-tenant
  data. Shared-tenant handling is `detach_user_references` in the same file.
  A tenant with audit rows is kept as a tombstone (`name` and `slug`
  become `deleted-<first 12 hex chars of the tenant id, dashes removed>`,
  `status` is `deleted`); a tenant without audit rows is
  deleted. Verified in `purge_tenant` (`apps/api/app/services/admin_purge.py:104-107`).
  In shared tenants the user's personal memory is deleted, rows the
  user authored in NOT NULL columns are deleted, and nullable approver/reviewer
  columns are set to NULL, so other members keep their data.
  Source: `docs/DATA_SAFETY.md:14-18`.
- `audit_events` is append-only and is never deleted. Audit rows keep `actor_id`
  (a bare UUID, no longer linked to a user) and `metadata`; free-text fields in
  `metadata` can hold user-typed text. Source: `docs/DATA_SAFETY.md:18`.
- If the hard delete fails (for example a tenant with audit history cannot be
  deleted because audit rows are immutable), the route falls back to disabling
  the account instead: it sets `users.status = 'disabled'` and deletes the
  user's refresh tokens and email login codes, and returns `deleted: false,
  disabled: true` (`apps/api/app/main.py:1857-1864`, `1875-1882`). A disabled
  account keeps its data; only its login is stopped.

## What does NOT exist

- No self-service delete route: there is no `DELETE /api/v1/me` anywhere in
  `apps/api/app/main.py`. The only `GET /api/v1/me` is the profile read
  (`apps/api/app/main.py:1528`, `get_me`).
- No "delete my account" button in the web app: no screen in `apps/web/src`
  mentions deleting an account (checked 2026-12-05: all 233 files under
  `apps/web/src` at base 64bee44 searched for delete-account wording; the only
  hit is a comment in `screens/ConversationsScreen.tsx:709` about a stale
  conversation id, not an account feature).
- No user-facing account-deletion flow in the Arabic privacy note either:
  `docs/PRIVACY_NOTE_AR.md:15` says there is no button in the app and the
  request is handled manually by the owner.

## What users can do today

- Delete their own conversations: `DELETE /api/v1/conversations/{conversation_id}`
  soft-deletes a conversation (`apps/api/app/main.py:3674-3704`, `delete_conversation`);
  soft-deleted
  conversations are purged after 30 days by the worker retention sweep
  (`docs/DATA_SAFETY.md:30`).
- Delete their own memory items: `DELETE /api/v1/memory/items/{item_id}`
  (`apps/api/app/main.py:4041`, `delete_memory_item`).
- Export their own data before asking for deletion: `GET /api/v1/memory/export`
  and the per-conversation export (`apps/api/app/main.py:3859`, `export_memory_items`;
  `2960`, `export_conversation`).
- To delete a whole account, a user must ask the owner. The owner runs the
  admin route above. That is the documented path in `docs/DATA_SAFETY.md:19`:
  "There is no self-service 'delete my account' route in v0.1. Deletion is an
  owner action."

## Review notes (2026-12-05)

- Checked against the code at base 64bee44: `apps/api/app/main.py`
  (`admin_delete_account`, `get_me`, `delete_conversation`,
  `delete_memory_item`, `export_memory_items`, `export_conversation`),
  `apps/api/app/services/admin_purge.py` (`purge_user`, `purge_tenant`,
  `detach_user_references`), `docs/DATA_SAFETY.md`,
  `docs/PRIVACY_NOTE_AR.md`, `docs/DATA_SAFETY_AR.md`, and all 233 files
  under `apps/web/src`.
- Changed: the tombstone name/slug was `deleted-<id>`; the code builds it from
  the first 12 hex chars of the tenant id with dashes removed
  (`admin_purge.py:104-107`), so the claim now says that. `docs/DATA_SAFETY.md:16`
  carries the same `deleted-<id>` shorthand; fixing that page is for the lead,
  not this page.
- Changed: corrected line numbers — 403 check `1842-1844` to `1843-1844`,
  409 check `1849-1850` to `1848-1849`, disable fallback `1857-1864` /
  `1875-1882` to `1861-1864` / `1879-1882`, conversation delete `3674-3697`
  to `3674-3704` — and added the function name to each citation.
- Verified, unchanged: no `DELETE /me` route exists (the only `/api/v1/me`
  route is `GET`, `get_me` at `main.py:1528`); the only account-deletion route
  is the admin one; a disabled account cannot log in (login paths require
  `users.status = 'active'`, `main.py:755`, `888`, `971`, `1007`, `1056`).
- Whether a disabled account can still be re-enabled, and by whom, is still
  open: no re-enable route exists among the admin routes (`main.py:1564`,
  `1621`, `1790`, `1835`, `1886`) and no statement in `main.py` sets
  `users.status` back to `'active'`; re-enabling would need direct database
  access or a new route, which is a decision for the lead.
- The Arabic data-safety page (`docs/DATA_SAFETY_AR.md:31`) lists a
  self-service delete button as an open owner decision for v0.1; this page
  does not decide it.
