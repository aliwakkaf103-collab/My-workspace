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

## Review notes (2026-12-05)

Task 169, branch `muse/nums-live-audit`, base main 3211453d (this file last changed in 8410fbe). Numbers and dates only; no numbers, facts or dates in the body were changed.

### Recomputed sums — all check out
- B059: 0 low + 0 moderate + 0 high + 0 critical = 0 vulnerabilities.
- B055/B063: 900 s = 15 minutes; refresh 30 days in both sections.
- B052: three origins listed (web origin, evil.example, localhost:5173); six methods listed (GET, POST, PUT, PATCH, DELETE, OPTIONS).
- B055: eight JWT claims listed (exp, iat, jti, role, sub, tenant_id, tier, ver); four tamper cases listed.
- B065: five error cases listed (404, 401, 422, malformed JSON, non-UUID device_id).
- B063: four cookies named (ai_access_token, ai_refresh_token, ai_csrf_token, a30_session_hint).
- B053: API HSTS max-age 31536000 s = 365 days = 1 year.

### Verified live on 2026-12-05 (~08:23 UTC)
- B052 preflight re-run (curl OPTIONS /api/v1/auth/login): web origin 200 with allow-origin echo and credentials allowed; https://evil.example 400; http://localhost:5173 400. Live allow-methods are exactly the six listed above; allow-headers is a fixed list.
- B053 headers re-read live: API HSTS max-age=31536000 with includeSubDomains, CSP default-src 'none'; frame-ancestors 'none', nosniff, DENY, referrer-policy strict-origin-when-cross-origin — all as stated. Web: HSTS preload, DENY, nosniff, no-referrer, permissions-policy microphone self with camera/geolocation/payment/usb off, CSP frame-ancestors 'none' — all as stated. Live web HSTS max-age is 315360000 s (10 years); the body states no web duration, so no conflict.
- Live API readyz: status ready, db ok, degraded empty.
- Dates: the file history page lists exactly three commits (8166538, 6d5e048, 8410fbe) building this file, part of the lead's 2026-12-05 audit work, matching the title date.

### Not verified in this pass (unverified, not disproven)
- Deployed build `f924a500`: no build or commit id is exposed by the live web homepage body or the readyz response, so it could not be tied to the live deployment.
- B059 (0 vulnerabilities), B060 (pattern scan), B061 ("two legal-page tests"): re-running the audits or scans was out of scope for this pass (no build or test run), so the counts stand as stated, unchecked.
- B065 "0 hits" grep and the B055/B063 live token and cookie checks: these need response bodies or a throwaway-account login, not re-run in this pass.

### Cross-doc note
- `docs/RENDER_HEADERS_STEP.md` says the four web headers were "not set as of 2026-12-04" — the 2026-12-05 audit above records them live, so that line is now stale by date, not wrong. No other checked doc states a conflicting number: `docs/counts-reconciliation.md` covers op counts only, and `docs/SECURITY_SOC_ARCHITECTURE.md` states no token or header values.
