# Wave 1-5 security retrospective (read-only review)

Scope: the security surface the wave 1-5 ops built — authn/authz on every API
route, RLS, rate limits, input validation, PII in logs. Method: enumerated all
193 `/api/v1/` routes from the live FastAPI app object and walked each route's
full dependency tree (auth hides behind `require_perm`/`require_tier` closures,
so a shallow scan misses it), then read the code behind every exception, then
grep sweeps for dynamic SQL, PII in log calls, and dangerous primitives.

## Route authz coverage

- 193 routes total; 169 authenticated via `get_current_context` (directly or
  through `require_perm`/`require_tier`/`require_chat_user_scope` closures).
- 24 public routes, each verified intentional: health/ready probes, public
  status, analytics config (public write-only PostHog key by design), the auth
  flows themselves (register, login, email-code, Google OAuth, refresh, logout,
  password reset), device pairing/commands (own token model, below), Prometheus
  metrics, and the Google OAuth browser callback (state value is the proof).
- Every authenticated route carries a permission/tier/scope checker EXCEPT
  self-scoped routes (`/me`, `/onboarding`, `password/change`, `logout-all`,
  `sessions`) — correct by design — and the contacts + three admin routes below.

## Verified clean

- **Admin routes without `require_perm`** (`admin/invites/{id}/revoke`,
  `admin/email-log/retry-failed`, `admin/accounts/{user_id}` DELETE) each gate
  in-handler on the platform-owner allowlist (`_require_owner_allowlist` /
  `_require_owner_conn`), independent of the lockdown switch.
- **Contacts routes** (`apps/api/app/contacts_tags.py` etc.) have no
  `require_perm` but are user-scoped: every query filters `user_id = ?` and the
  session calls `set_user_context`, so the FORCE-RLS policy from migration 0036
  enforces isolation at the DB and fails closed.
- **Device pairing** (`app/device_pairing.py`): one-time 10-minute codes from an
  unambiguous alphabet, IP rate limit (10/min), atomic single-use flip, only
  SHA-256 hashes stored, device tokens scoped `commands` and accepted only on
  the two command routes, revocation kills tokens and fails queued commands.
- **Rate limits**: always-on auth limiter for login/register/password-reset;
  per-email login limiter; dedicated limiters for email-code verify, reset
  confirm, and device pairing; env-gated global + per-route table (S21) for
  staging/production.
- **Metrics endpoint**: counter names only, static label set — no PII.
- **PII in logs**: `log_event` redacts secret-shaped keys and values
  (`redact_fields`); no log call site passes email addresses or tokens. The
  gmail/mail log lines carry static messages or query-stripped URLs only.
- **SQLi**: the only f-string SQL builds clauses from static fragments with
  parameterized values (`documents_tags.py`, `contacts_tags.py`,
  `admin_purge.py` — the last discovers table names from information_schema and
  is owner-only); `like_pattern` escapes `%`, `_`, `\` with `ESCAPE '\\'`.
- **No** `subprocess`, `os.system`, `shell=True`, `eval`, or `exec` in app code.

## Findings

| # | Severity | File:line | Finding |
| --- | --- | --- | --- |
| 1 | LOW | apps/api/app/log_redaction.py:14 | `SENSITIVE_KEY_RE` omits `email`/`recipient`. No call site leaks today, but a future `log_event(..., email=...)` would write raw PII. Fix on branch fix-log-redaction-pii-keys (adds keys + regression test). |
| 2 | TRIVIAL | apps/api/app/log_redaction.py:3 | Module docstring says "Not yet wired into observability.log_event" — it is wired (observability.py:22). Corrected on this branch. |
| 3 | LOW | apps/api/app/services/transactional_mail.py:352 | The dev-only log channel logged the raw recipient address. Found by the widened S27 scan after finding 1 landed. Fixed on fix-log-redaction-pii-keys: logs `***@domain` only. |
| 4 | INFO | apps/api/app/services/transactional_mail.py:366,409 | The dev-only log channel intentionally prints login codes and reset URLs (no mail server in dev; strict mode raises in staging/prod before reaching it). By design, but dev logs carry live credentials — never point a dev instance at shared log storage. |
| 5 | INFO | apps/api/app/main.py:1580 | `revoke_invite` selects the invite by bare UUID without tenant scoping; `invite_codes` is not RLS-covered. Reachable only by the platform-owner allowlist, so no practical cross-tenant risk; add `AND tenant_id = ?` when the table next migrates. |
| 6 | INFO | apps/api/app/main.py:1138 | `/auth/refresh` and `/auth/google/exchange` rely on the env-gated global limiter, not the always-on auth limiter. Not brute-forceable (256-bit rotating tokens, hashes only), noted for completeness. |

Not re-litigated here: the RLS audit conclusion (contacts is the only table
where FORCE RLS fits; the four pre-auth tables are documented accepted risk)
stands as documented in docs/rls-audit-7-tables.md.
