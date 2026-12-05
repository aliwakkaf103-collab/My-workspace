# Contract: error codes

Shared contract for M1 to M12. Read at base `origin/main` `b59ecd23`. The full list with the first place each code is raised is `docs/dev/API_ERROR_CODES.md`; that page is the source and this one is the frozen contract. Envelope shape and headers are in [api-envelope-and-auth.md](api-envelope-and-auth.md).

## 1. Shape

```json
{"error": {"code": "VALIDATION_ERROR", "message": "...", "details": {}},
 "meta": {"request_id": "...", "schema_version": "1.0"}}
```

Built by `error_response` in `apps/api/app/envelope.py`. `code` is a stable machine string. `message` is scrubbed by `scrub_error_text` so it never carries stack traces, SQL, file paths or exception class names. Routes raise `ApiError(status_code, code, message, details)` (`apps/api/app/deps.py`).

## 2. Rules for builders

1. Clients branch on `code`, never on `message`.
2. Reuse an existing code when its meaning fits. Add a code only when a client must act differently on it.
3. A new code needs, in the same patch: a row in `docs/dev/API_ERROR_CODES.md`, an HTTP status that matches the table below, and a test that asserts the code.
4. Never change the HTTP status of an existing code.
5. `VALIDATION_ERROR` is used at both 400 (route-level checks) and 422 (FastAPI request validation). Clients must accept both.
6. `REQUEST_TOO_LARGE` (413) comes from the body-size middleware, by route KiB limit, before the route runs. `PAYLOAD_TOO_LARGE` (413) is raised inside a route for a domain limit such as rows per import or image size. Both are 413 and have different codes.
7. `RATE_LIMITED` (429) and `LLM_QUOTA_EXHAUSTED` (503) set `Retry-After`.
8. Codes marked "no route raises it directly" come only from the generic status map in `main.py`. Do not raise them by hand.
9. Do not put secrets, tokens or user data in `message` or `details`.

## 3. The 37 codes at this base

| Code | HTTP | Meaning |
|---|---|---|
| `ACCESS_LOCKED` | 403 | Access is temporarily restricted |
| `BAD_REQUEST` | 400 | Generic 400 from the status map; no route raises it directly |
| `CHILD_CAP_REACHED` | 409 | A plan can have at most N child tasks |
| `COMMAND_NOT_ALLOWED` | 400 | Command kind is not on the device-command allowlist |
| `CONFLICT` | 409 | The request conflicts with current state, e.g. "Archived definitions cannot be disabled" |
| `CSRF_FAILED` | 403 | Missing or invalid CSRF token |
| `EMAIL_VERIFICATION_REQUIRED` | 403 | Enter the verification code sent to your email |
| `GONE` | 410 | Generic 410 from the status map; no route raises it directly |
| `GOOGLE_SIGNIN_NOT_CONFIGURED` | 501 | Sign in with Google is not configured yet |
| `HANDOFF_CAP_REACHED` | 409 | A task can receive at most N handoffs |
| `HTTP_ERROR` | any | Fallback for a status with no entry in the status map |
| `INTERNAL_ERROR` | 500 | An unexpected error occurred (fixed message) |
| `INVALID_CREDENTIALS` | 403 | Current password is incorrect |
| `INVALID_PAIRING_CODE` | 400 | Pairing code is invalid, expired or already used |
| `INVALID_RESET_TOKEN` | 400 | The reset link is invalid, expired, or already used |
| `LLM_QUOTA_EXHAUSTED` | 503 | The assistant is temporarily unavailable. Please try again soon. Sets `Retry-After` |
| `MAINTENANCE_MODE` | 503 | The service is temporarily unavailable for a scheduled database migration |
| `METHOD_NOT_ALLOWED` | 405 | Generic 405 from the status map; no route raises it directly |
| `NOT_FOUND` | 404 | The named thing does not exist, e.g. "Agent definition not found" |
| `NO_RESULT` | 409 | Task has no result to review |
| `PAYLOAD_TOO_LARGE` | 413 | A limit was exceeded, e.g. "At most N rows per import", "Image is larger than 4 MB" |
| `PLAN_APPROVAL_REQUIRED` | 409 | The plan needs approval before any task can run |
| `PLAN_NOT_PENDING` | 409 | Plan is not awaiting approval |
| `POLICY_DENIED` | 403 | The caller lacks permission, e.g. "Owner account only" |
| `RATE_LIMITED` | 429 | Too many requests; sets a `Retry-After` header |
| `REGISTRATION_CLOSED` | 403 | Registration is temporarily closed |
| `REQUEST_TIMEOUT` | 408 | Generic 408 from the status map; no route raises it directly |
| `REQUEST_TOO_LARGE` | 413 | Request body exceeds the route's KiB limit; built by the body-size middleware, not `error_response` |
| `REVIEW_EXHAUSTED` | 409 | Review already failed after the one allowed retry; no further retry |
| `SERVICE_UNAVAILABLE` | 503 | A dependency is not ready, e.g. "Database is not ready" |
| `UNAUTHENTICATED` | 401 | Invalid or expired credentials, code, ticket, or token |
| `UNSUPPORTED_MEDIA_TYPE` | 415 | Generic 415 from the status map; no route raises it directly |
| `UPSTREAM_ERROR` | 502 | An upstream call failed, e.g. "Embedding failed; the previous index was kept" |
| `UPSTREAM_TIMEOUT` | 504 | Generic 504 from the status map; no route raises it directly |
| `UPSTREAM_UNAVAILABLE` | 502 | An upstream service is unavailable, e.g. voice transcription |
| `VALIDATION_ERROR` | 400 or 422 | Bad input; 422 is also used for FastAPI request-validation failures |
| `WEAK_PASSWORD` | 422 | Password is too common or contains your email address |

## Not verified

Counts and statuses were copied from `docs/dev/API_ERROR_CODES.md`, not re-derived from code. First-seen file and line cites were left out on purpose, since they drift. Nothing was run.
