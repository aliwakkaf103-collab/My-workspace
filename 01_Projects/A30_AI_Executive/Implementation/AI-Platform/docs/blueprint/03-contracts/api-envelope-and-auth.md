# Contract: API envelope, headers, pagination and authentication

Shared contract for every milestone section (M1 to M12). A builder may add routes and fields. A builder may not change anything on this page without a lead-approved change to this file. Read at base `origin/main` `b59ecd23`. Sources are named inline; details live in the pages linked at the end.

## 1. Base

- Prefix `/api/v1`. OpenAPI 3.1.0, title "A30 AI Executive API", file `openapi.yaml` at the platform root (`openapi.yaml` lines 1 to 5). It holds 176 paths at this base (counted with `grep -c "^  /api/v1" openapi.yaml`).
- `scripts/openapi_contract_check.py` fails when routes and `openapi.yaml` drift. CI runs it (`.github/workflows/a30-source-validation.yml`, step "OpenAPI contract drift check"). A new route needs a `summary` and `tags` and a matching `openapi.yaml` entry.
- `python scripts/gen_api_reference.py` regenerates `docs/API_ENDPOINTS.generated.md` (`docs/API_REFERENCE.md` header).

## 2. Success and error envelope

Defined in `apps/api/app/envelope.py` (`ok_response`, `error_response`, schemas `ResponseMeta` and `ErrorEnvelope` near lines 140 to 168).

```json
{ "data": { }, "meta": { "request_id": "<uuid>", "schema_version": "1.0" } }
{ "error": { "code": "VALIDATION_ERROR", "message": "safe text", "details": { } },
  "meta": { "request_id": "<uuid>", "schema_version": "1.0" } }
```

Rules:

1. Every JSON response uses one of the two shapes. No bare arrays or bare objects at the top level.
2. `error.code` is a stable upper-case machine code. The list is [error-codes.md](error-codes.md). A new code needs a row there.
3. `error.message` is scrubbed: no stack trace, SQL, file path or exception name (`scrub_error_text`, `envelope.py`). Never put a secret or token in `message` or `details`.
4. List responses put their rows under `data.items` (for example `data.items` read by `phone_control_smoke.py` for `GET /device/commands`, and `postdeploy_smoke.py` for `/projects`).
5. `meta.request_id` echoes the client `X-Request-ID` when it is a safe token, else a generated UUID. The response also carries an `X-Request-ID` header (`apps/api/app/main.py`, request middleware near line 297).
6. Errors are raised as `ApiError(status_code, code, message, details)` (`apps/api/app/deps.py`) and turned into the envelope by the handler in `main.py`. FastAPI validation failures become 422 `VALIDATION_ERROR`. Unhandled exceptions become 500 `INTERNAL_ERROR` with the fixed message "An unexpected error occurred".
7. Body-size limits answer 413 `REQUEST_TOO_LARGE` from `apps/api/app/body_size_mw.py`, outside `error_response`.

## 3. Headers

CORS allows these request headers (`main.py` near lines 262 to 272): `Authorization`, `Content-Type`, `X-CSRF-Token`, `X-Request-ID`, `Idempotency-Key`, plus `X-Correlation-Id` and `X-Trace-Id`, which `get_current_context` reads (`deps.py` line 41 to 46) and puts in the request context.

| Header | Direction | Meaning |
|---|---|---|
| `Authorization: Bearer <access token>` | request | Access token for API clients, the Android app and the web fallback |
| `X-CSRF-Token` | request | Required on non-safe methods only when the cookie, not the Bearer header, authenticated the call |
| `X-Request-ID` | both | Correlation id, echoed |
| `X-Correlation-Id`, `X-Trace-Id` | request | Optional tracing ids stored in `TenantContext`; `X-Trace-Id` is also set on responses (`main.py` line 419) |
| `Idempotency-Key` | request | Honored only on four create routes, see section 5 |
| `Retry-After` | response | Set on 429 and on 503 `LLM_QUOTA_EXHAUSTED` |

## 4. Pagination

- Query parameters `limit` and `cursor`. Limits are per route; the project and task lists use `limit` default 25, range 1 to 100 (`list_projects`, `main.py` line 2032). Contacts allow up to 500 (line 1940). Do not assume one global maximum: read the route.
- Cursor: a URL-safe base64 composite of `<timestamp>|<id>`, built by `_encode_ts_cursor` and read by `_decode_ts_cursor` (`main.py` lines 2006 to 2025). The decoder also accepts the older raw `<ts>|<id>` and bare-timestamp forms. A raw `+` in a query string breaks timestamp comparison on Postgres, which is why the cursor is base64url.
- Sort: `sort_order` is `asc` or `desc`, default `desc`, on routes that offer it.
- Use the same cursor helpers for any new list route. Do not invent a second cursor format.

## 5. Idempotency

`Idempotency-Key` is honored on four routes: `POST /projects`, `POST /agents/instances`, `POST /tasks`, `POST /memory/items` (`docs/IDEMPOTENCY.md`). Records live in `idempotency_records`, unique on `(tenant_id, idempotency_key)`. Same key and same payload replays the first response. Same key and a different payload gives 409 `CONFLICT`. Records expire after 24 hours. Every other route ignores the header. A milestone that needs another idempotent create must say so in its HANDOFF and add the route to that page.

## 6. Authentication

Full flow: `docs/dev/AUTH_FLOW_OVERVIEW.md`. Contract points:

- Two token types from `apps/api/app/security.py`. Access token: HS256 JWT with `sub`, `tenant_id`, `role`, `ver`, `tier`, `jti`, `iat`, `exp`, default 900 seconds (`ACCESS_TOKEN_TTL_SECONDS`). Refresh token: `r1.<body>.<sig>`, default 2592000 seconds (`REFRESH_TOKEN_TTL_SECONDS`), only its SHA-256 hash is stored in `refresh_tokens`.
- Sign-in responses set cookies `ai_access_token` (HttpOnly, path `/`), `ai_refresh_token` (HttpOnly, path `/api/v1/auth`) and `ai_csrf_token` (readable by script), and also return `access_token`, `refresh_token`, `csrf_token`, `token_type`, `expires_in`, `tenant_id`, `user_id`, `role` in the JSON body (`_set_auth_cookies`, `_issue_session` in `main.py`).
- Security schemes in `openapi.yaml` (line 10956 on): `BearerAuth`, `CookieAuth` (cookie `ai_access_token`), `CSRFHeader`.
- Per request, `get_current_context` (`deps.py` line 41): Bearer header first, else the cookie. No token gives 401 `UNAUTHENTICATED`. Cookie auth on a mutating call needs `X-CSRF-Token` equal to the `ai_csrf_token` cookie, else 403 `CSRF_FAILED`. The token's `ver` must equal `users.token_version`, else 401 (this is how logout-all and password reset kill live tokens). A missing active membership, user or tenant gives 403 `POLICY_DENIED`.
- Refresh (`POST /auth/refresh`): rotates the token in the same family. Reusing a rotated token revokes the family and answers 401.
- Sign-in methods: password (`POST /auth/session`), email code (`/auth/email-code/*`, server side only), Google (`/auth/google/*`, 501 `GOOGLE_SIGNIN_NOT_CONFIGURED` when off). Registration (`POST /auth/register`) returns ids only and does not sign in.
- Device clients use a different credential: `Bearer dvt.<tenant>.<secret>` from `POST /devices/pair`, accepted only by device routes (`get_device_context`, `apps/api/app/device_pairing.py` line 249). A user JWT is refused there, and a device token is refused on user routes.
- A new milestone must not add a new sign-in method, a new token type or a new cookie without a lead-approved change to this page.

## 7. Rules for new routes

1. Add the route under `/api/v1` with `summary`, `tags` and the envelope.
2. Protect it with `Depends(get_current_context)` or a stricter dependency from [tenancy-and-roles.md](tenancy-and-roles.md).
3. Put every SQL read and write inside `db_session(tenant_id=ctx.tenant_id)` so row-level security applies.
4. Use only codes from [error-codes.md](error-codes.md), or add one there.
5. Update `openapi.yaml`, keep `scripts/openapi_contract_check.py` clean, and add the route to `docs/API_REFERENCE.md` if it needs a screen mapping.
6. Write the failing test first (see each section's HANDOFF).

## Related

[tenancy-and-roles.md](tenancy-and-roles.md), [data-models.md](data-models.md), [events-and-queue.md](events-and-queue.md), [env-names.md](env-names.md), [error-codes.md](error-codes.md), `docs/dev/API_ERROR_CODES.md`, `docs/dev/AUTH_FLOW_OVERVIEW.md`, `docs/IDEMPOTENCY.md`, `docs/API_REFERENCE.md`.

## Not verified

Line numbers are at `b59ecd23` and drift; use the function names. The 176 path count was counted by grep, not by loading the spec. The per-route `limit` ranges were read on three routes only.
