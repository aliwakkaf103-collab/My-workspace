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
