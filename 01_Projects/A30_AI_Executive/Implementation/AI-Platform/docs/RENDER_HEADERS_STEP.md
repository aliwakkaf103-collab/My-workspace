# Render dashboard: security response headers (optional, about 2 minutes)

Why: `render.yaml` headers are ignored because the static site is not managed by a Blueprint. Without them nothing stops another site from framing the app (clickjacking). The CSP `<meta>` in the page already covers scripts and connections, but `frame-ancestors` only works as a real header.

Where to click (Render dashboard, https://dashboard.render.com):
1. Open the static site `ai-platform-0f4e` (the web app).
2. Left menu: **Redirects/Rewrites** tab, then the **Headers** section (Render names the tab "Headers" on static sites).
3. Click **Add Header** five times. Path for all five: `/*`

| Path | Name | Value |
|---|---|---|
| `/*` | `Content-Security-Policy` | `frame-ancestors 'none'` |
| `/*` | `Content-Security-Policy-Report-Only` | `default-src 'self'; script-src 'self' 'unsafe-inline' https://*.i.posthog.com; connect-src 'self' https://a30-ai-platform-api.onrender.com https://*.i.posthog.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data: blob:; media-src 'self' blob: data:; worker-src 'self' blob:; manifest-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'` |
| `/*` | `X-Frame-Options` | `DENY` |
| `/*` | `Referrer-Policy` | `no-referrer` |
| `/*` | `Permissions-Policy` | `microphone=(self), camera=(), geolocation=(), payment=(), usb=()` |

The Report-Only header mirrors the enforced build-time CSP `<meta>` (see `apps/web/src/csp.ts`). A static header cannot carry per-build sha256 hashes, so `'unsafe-inline'` stands in for the two hashed inline bootstrap scripts. It never blocks anything; it only reports drift while the `<meta>` keeps enforcing the strict policy.

4. Save. Render applies headers on the next deploy; trigger "Manual Deploy > Deploy latest commit" if it does not apply on save.
5. Check: `curl -sI https://ai-platform-0f4e.onrender.com/` must show all five headers.

Safe for the Android app: it loads the site as a top-level page, not a frame. `microphone=(self)` keeps voice input working.
Live status: as of 2026-12-05 the four enforced headers are set (curl shows them with the values above), but `Content-Security-Policy-Report-Only` is not set yet — add it in the dashboard as above.

## Review notes (2026-12-05)

- The headers list now matches `render.yaml` exactly: five headers, including `Content-Security-Policy-Report-Only`. The other four headers were already identical to `render.yaml`.
- The Report-Only value was verified directive by directive against `apps/web/src/csp.ts` (`buildReportOnlyCsp`, with apiOrigin `https://a30-ai-platform-api.onrender.com`); every directive matches.
- Live `curl -sI https://ai-platform-0f4e.onrender.com/` on 2026-12-05 shows the four enforced headers with the exact values from `render.yaml`; Report-Only is absent, and HSTS plus `x-content-type-options: nosniff` are also present.
- The Render dashboard tab and section names in step 2 could not be verified without a Render login; they are unchanged.
