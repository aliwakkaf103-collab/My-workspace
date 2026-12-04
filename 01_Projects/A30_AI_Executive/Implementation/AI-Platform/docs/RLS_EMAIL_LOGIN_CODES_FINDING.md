# email_login_codes RLS (wave7-rls): rehearsal finding

Branch `wave7-rls-email-login-codes` (commit 78e1c0cd) makes `email_login_codes` FORCE RLS with no policy for `ai_app_user`. It is NOT merged, on purpose.

## Why it breaks sign-in
- Prod runs `alembic upgrade head` as the owner role (`a30_app`, BYPASSRLS) at API start (`apps/api/render_entrypoint.py`), but the API and the worker connect as `ai_app_user`.
- The branch assumes the pre-auth code flows (register code, email-code request/verify, Google hand-off) run on "owner sessions". In prod they do not: every `db_session()` is `ai_app_user`.
- With FORCE RLS and no `ai_app_user` policy, `ai_app_user` sees 0 rows and cannot insert or update.

## Rehearsal (2026-12-04, free Neon branch from main, deleted after)
- Migration renumbered to 0038 on top of `0037_agent_registry_m7` (0036_contacts_rls is already in main).
- Migrated branch, API run as `ai_app_user`, qa account with a planted valid code:
  - password login 200, /me 200, /projects 200
  - `POST /auth/email-code/verify` with the valid code: 401, code not consumed; wrong codes no longer count attempts
- Control (same branch, migration downgraded): verify 200, code consumed, attempts count.
- The credential sweep also sees 0 rows of this table under the migration.

## What a working fix needs
- Keep RLS enabled but add a policy that lets `ai_app_user` reach only what the flows need, or move the flows into SECURITY DEFINER functions owned by the owner role.
- Re-run the same rehearsal (login with password, email-code verify, wrong-code attempts, registration code, admin delete-account purge) before merging.
- Check `SELECT rolbypassrls FROM pg_roles WHERE rolname = current_user;` for the owner role (it was true on the rehearsal branch).

Status: keep unmerged until after v1.
