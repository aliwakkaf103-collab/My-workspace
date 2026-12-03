# Wave 3/4 + main-track status (2026-12-03, as of b6017329 + nits)

Two numbers, never merged: built+gated vs live-probed on the deployed build.

## Live PASS (probed on deployed build)
S12, S13 (non-owner), S18, S28, S29, P01, P05, P09 (PEM fix needs re-probe), P18, P26 (non-owner revoke 403),
W11, W12, W15, W19, W20, W16 (Tasks, Memory, Documents), tail paging API, P01/P05/P09/P18 web EN.

## Built + gated, NOT live-counted
- S21: unit-only (cheap low-limit route probe not designed; no TTS bursts in prod).
- W13, W14 (EN): partly by design, label unification shipped (USD); not counted.
- S14, S15 not wired; S16, S17, P25 retry, P26 owner paths, S13 owner paths, owner POST /admin/invites: owner-only, unit-only.
- Op 10 retry path unit-only. Op 15 Android local-only (30 JVM tests).
- 404 stale-conversation: unit-covered; live repro not achieved.

## Fixes shipped since the last probe
readyz async on own executor; voice cap 4 (503 + Retry-After info); PEM private-key refusal; DB close rollback (INTRANS);
approvals filter 44px; install banner hidden on login card; day pill non-interactive on phones.

## Findings (no action without plan, rollback, Ali's OK)
7 tables without tenant RLS: contacts, users, tenants, email_login_codes, invite_codes, mail_deliveries, password_reset_tokens.
P25 retry covers welcome mails only. ADR-0002 backfill decision pending.

## Questions for Ali
"$" vs "دولار" in AR; AR chart bar direction; Levantine wording for AR placeholders; ADR-0002.
