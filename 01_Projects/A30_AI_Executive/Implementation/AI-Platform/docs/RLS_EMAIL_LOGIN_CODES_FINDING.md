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

## Review notes (2026-12-05)

- Reviewer: Muse, task 77 (batch 4), branch `muse/rls-audit-doc-review`. Docs only;
  finding unchanged; this doc stays unmerged.
- Verified live (HTTP 200 via raw.githubusercontent.com, main as fetched 2026-12-05):
  this file, and `apps/api/render_entrypoint.py`, which confirms the two-URL split
  the finding rests on — `alembic upgrade head` runs with MIGRATION_DATABASE_URL (the
  owner URL), then DATABASE_URL is rebuilt with the `ai_app_user` role for the API and
  the worker. The owner role name (`a30_app`) and BYPASSRLS were not visible in that
  file and were not re-verified; kept as written.
- Branch check (`git ls-remote --heads`, 2026-12-05): `wave7-rls-email-login-codes` is
  no longer listed in remote heads, and commit 78e1c0cd could not be resolved from the
  remote. This does not contradict the finding — the rehearsal record is dated
  2026-12-04 and branches are routinely deleted after review; the finding is kept as
  written. The migration-number chain it cites is partly verifiable live:
  `0036_contacts_rls` and `0037_agent_registry_m7` both exist on main; no 0038
  migration exists on main (expected — never merged).
- No Arabic strings in this doc; the tanwin-then-alef and sfStep2 rules were
  checked and do not apply.
- Not re-verified (no rehearsal run, no DB access — the lead verifies): the 401/200
  rehearsal results, the credential-sweep 0-rows observation, and the `rolbypassrls`
  check. Kept as written.
- Open item: the "What a working fix needs" rehearsal checklist is still the merge
  gate; if the branch was deleted, the fix must be rebuilt from this note before any
  retry.
- Second pass (task 206, batch 7, branch `muse/p3-rls-email-login-codes-finding`):
  re-read `apps/api/render_entrypoint.py` live from main (124 lines, fetched
  2026-12-05): `alembic upgrade head` runs with MIGRATION_DATABASE_URL (the
  owner URL) at lines 62-69, then DATABASE_URL is rebuilt with the `ai_app_user`
  netloc (lines 51-60) and the API and worker run with that URL — this
  corroborates the "Why it breaks sign-in" role split. The owner role name
  (`a30_app`) and BYPASSRLS still do not appear in that file; still unverified
  in code, kept as written. `db_session()` itself was not located in this pass;
  the verification is at entrypoint level only.
- Branch check (`git ls-remote --heads`, 2026-12-05): `wave7-rls-email-login-codes`
  is still absent; related branch `wave7-rls-audit-0036` still exists
  (9993fba8). No contradiction with the dated rehearsal record.
- Migration-number chain not re-verified in this pass (GitHub API rate-limited;
  migrations tree path not resolved); batch-4 check stands: 0036/0037 exist on
  main, no 0038. Rehearsal results, credential-sweep 0-rows observation, and
  the `rolbypassrls` check remain not re-verified (no DB access, no rehearsal
  run); kept as written.
- Correction: the branch is now confirmed deleted (two checks: batch 4 and this
  pass), so the open item above is no longer conditional — any retry of the fix
  must be rebuilt from this note.
