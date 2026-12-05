# B056: Password-reset flow review (code read, 2026-12-05)

Scope: `POST /api/v1/auth/password-reset/request`, `POST /api/v1/auth/password-reset/confirm`,
`_deliver_password_reset_email` in `apps/api/app/main.py`. Code read only, no live runs.

## What the flow does right

- **No account enumeration.** The request endpoint returns the identical generic 202 for
  registered, unknown and malformed addresses. Email-key throttling is deliberately silent
  (returns the generic 202) so the limiter cannot become an oracle. The only non-generic
  path is 503 when delivery is not configured at all, which reveals nothing about accounts.
- **Tokens are never stored raw.** Only `hash_token(raw)` (SHA-256) is persisted; the raw
  256-bit token (`secrets.token_urlsafe(32)`) exists only in the email link.
- **Single active token per user.** A new request invalidates all older unused tokens, and
  confirm consumes atomically (`UPDATE ... WHERE used_at IS NULL AND expires_at > ?`,
  rowcount checked, `FOR UPDATE` on Postgres) so a token cannot be replayed or raced.
- **30-minute expiry**, checked both at select and at consume time.
- **Full session kill on reset.** Confirm bumps `token_version` (kills access tokens),
  revokes refresh tokens across every active membership, clears auth cookies, and writes an
  `auth.password_reset` audit event per tenant.
- **Abuse controls.** Request: 10/IP + 5/email (silent). Confirm: 10/IP with a real 429 and
  Retry-After. Weak-password check runs against the account's own email.
- **Delivery failure is safe.** If the email cannot be sent, the minted token is invalidated
  and the failure is recorded and metered (`password_reset_email_failures_total`).

## Findings

1. **Low - timing side channel on the request endpoint.** Requests for registered users do
   two DB writes (invalidate + insert) before responding; unknown addresses skip them. The
   response body is identical, but a timing difference is measurable in principle. Accepted
   risk: exploitation requires many samples per address, the email-key limiter (5/address)
   caps probing per account, and fixing it means doing dummy writes for unknown accounts,
   which adds write load on an endpoint that is free to hit. Not fixed; documented here.
2. **Low - confirm throttling is IP-only.** There is no per-token-attempt counter. With a
   256-bit token space this is not brute-forceable; noted for completeness.

## Test gap closed

`tests/security/test_password_reset.py::test_failed_email_delivery_invalidates_the_token`
pins finding-path behaviour that was previously untested: when delivery raises, the endpoint
still answers generic 202 and no unused token remains for the user. Existing coverage already
pinned non-enumeration + digest-only storage, single-use + refresh revocation + token_version
invalidation, and expired-token / mismatched-confirmation rejection.
