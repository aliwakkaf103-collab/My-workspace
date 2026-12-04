# Render dashboard: security response headers (optional, about 2 minutes)

Why: `render.yaml` headers are ignored because the static site is not managed by a Blueprint. Without them nothing stops another site from framing the app (clickjacking). The CSP `<meta>` in the page already covers scripts and connections, but `frame-ancestors` only works as a real header.

Where to click (Render dashboard, https://dashboard.render.com):
1. Open the static site `ai-platform-0f4e` (the web app).
2. Left menu: **Redirects/Rewrites** tab, then the **Headers** section (Render names the tab "Headers" on static sites).
3. Click **Add Header** four times. Path for all four: `/*`

| Path | Name | Value |
|---|---|---|
| `/*` | `Content-Security-Policy` | `frame-ancestors 'none'` |
| `/*` | `X-Frame-Options` | `DENY` |
| `/*` | `Referrer-Policy` | `no-referrer` |
| `/*` | `Permissions-Policy` | `microphone=(self), camera=(), geolocation=(), payment=(), usb=()` |

4. Save. Render applies headers on the next deploy; trigger "Manual Deploy > Deploy latest commit" if it does not apply on save.
5. Check: `curl -sI https://ai-platform-0f4e.onrender.com/` must show all four headers.

Safe for the Android app: it loads the site as a top-level page, not a frame. `microphone=(self)` keeps voice input working.
Not live-proven yet: the headers are not set as of 2026-12-04 (curl showed only HSTS and x-content-type-options).
