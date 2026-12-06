# B066: Share-link expiry review (code read, 2026-12-05)

## Verdict: there are no share links to expire

A full-tree search (`share_token`, `share_link`, `shared_link`, `public_link`, `share_id`
across `apps/api`, `packages`, migrations) finds no share-link or public-URL feature. The
only sharing surface is `POST /api/v1/conversations/{id}/share-summary`
(`apps/api/app/share_summary.py`), which **emails** a plain-text transcript excerpt to the
caller's own address. It creates no URL, no token, no persistent share artifact, so there is
nothing that could outlive its welcome:

- tenant-scoped (`conversation:read` permission + `chat` user scope, tenant_id in the query);
- rate-guarded per kind (5/hour default via the transactional-mail cascade);
- capped content (newest 20 messages, 4000 chars, truncation marked);
- audited (`record_audit_event`).

## Residual notes (not expiry issues)

- The summary email contains conversation content in plain text; it lands only in the
  caller's own mailbox, same as the data they can already read in the app. Accepted.
- If a share-link feature is ever added, it must arrive with: token-hashed storage, an
  `expires_at`, single-tenant scoping, and an auth dependency. The new guard test
  (`tests/security/test_no_unauthenticated_share_routes_b066.py`) fails CI if a `share` or
  `public` route appears without this review.
