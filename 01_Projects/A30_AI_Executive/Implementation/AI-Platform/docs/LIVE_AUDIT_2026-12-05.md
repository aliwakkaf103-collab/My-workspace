# Live audit, 2026-12-05 (read-only probes against production)

Probes ran against the deployed build (web f924a500). No login, no writes, no model calls.

## B052 CORS allowlist (live)
Preflight `OPTIONS /api/v1/auth/login` with three origins:
- The web app origin: 200, `access-control-allow-origin` echoes it, credentials allowed.
- `https://evil.example`: 400, no `access-control-allow-origin` header.
- `http://localhost:5173`: 400, no `access-control-allow-origin` header.
Result: PASS. Only the deployed web origin is allowed. Allowed headers are a fixed list; methods are GET, POST, PUT, PATCH, DELETE, OPTIONS.

## B053 Security headers (live)
- API: strict-transport-security (1 year, includeSubDomains), content-security-policy `default-src 'none'; frame-ancestors 'none'`, x-content-type-options nosniff, x-frame-options DENY, referrer-policy strict-origin-when-cross-origin.
- Web: strict-transport-security (preload), x-frame-options DENY, nosniff, referrer-policy no-referrer, permissions-policy (camera, geolocation, payment, usb off; microphone self), CSP header with `frame-ancestors 'none'` plus a full CSP in the page meta tag (script-src limited to self, two hashes and PostHog; object-src none; base-uri self).
Result: PASS. Note: the full CSP lives in a meta tag, so `frame-ancestors` only comes from the header (meta CSP cannot set it); both are present.

## B065 Error messages leak nothing (live)
- 404 on an unknown route, 401 on a bad token, 422 on a missing-field body, malformed JSON, and a non-UUID `device_id` all return the standard error envelope with a request id.
- No traceback, file path, library name or SQL text in any body (grep for traceback, site-packages, psycopg, sqlalchemy: 0 hits).
Result: PASS.

## B063 Cookie flags (live, throwaway QA account, one login)
- `ai_access_token`: HttpOnly, Secure, SameSite=Lax, Path=/, 900 s.
- `ai_refresh_token`: HttpOnly, Secure, SameSite=Lax, Path=/api/v1/auth (not sent to other routes), 30 days.
- `ai_csrf_token` and `a30_session_hint`: Secure, SameSite=Lax, not HttpOnly (by design: the CSRF double-submit value and a UI hint, neither grants access).
Result: PASS. Note: the login response body also carries the access and refresh tokens (for the app's bearer flow), so XSS protection (the CSP above) matters.

## B055 JWT expiry and refresh (live, throwaway QA account)
- Access token lifetime 900 s; refresh token 30 days. Claims: exp, iat, jti, role, sub, tenant_id, tier, ver.
- Tampered signature, `alg=none`, a payload edited to role owner with the old signature, and a refresh token used as a bearer: all 401.
- Refresh rotates: the new access token works (200), reusing the old refresh token gives 401.
- `logout-all` on the throwaway account cleaned its sessions (200).
Result: PASS. The natural 15-minute expiry itself was not waited out; only lifetime claims were read.

Not covered: rate-limit brute force (B054), kept off on purpose because repeated login attempts could lock the throwaway account.

## B059 Dependency audit (report only)
- npm audit, production deps (apps/web): 0 vulnerabilities (0 low, moderate, high, critical).
- pip-audit on requirements.txt: no known vulnerabilities.
Result: PASS. No pins changed.

## B060 Secret scan of the current tree (report only)
Pattern scan (GitHub tokens, Render keys, cloud keys, private-key blocks, Slack tokens, JWT-shaped strings) over tracked files. Only hits are test fixtures that assert the redaction logic (fake PEM headers, a fake password string). No real secret found. Git history not scanned and not rewritten.
Result: PASS.

## B061 Public-repo personal data check
Searched tracked files for the owner's full name, phone number and mail domains. The only hits outside the public repository handle in URLs and workflow guards are two legal-page tests that assert those values are NOT in the page. No phone number or email address present.
Result: PASS. The repository owner handle appears in URLs and cannot be removed without renaming the repo.
