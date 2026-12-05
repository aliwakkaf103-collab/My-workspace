# Accounts map — A30 AI Executive

Which services the project uses and what each is for. Service and setting
names only — no sign-in details, no passwords, no keys, no secret values.
Everything here is on a free plan unless stated otherwise
(`docs/FREE_TIER_LIMITS_AND_MONITORING.md`).

## Hosting — Render

Source: `render.yaml`; `docs/OPERATIONS_RUNBOOK.md`.

| Service | What it is for |
|---|---|
| Static web service `AI-Platform` | Serves the web app at `https://ai-platform-0f4e.onrender.com` (`docs/OPERATOR_RUNBOOK.md`). |
| Web service `a30-ai-platform-api` | Runs the API and, inside the same service, the background worker (`apps/api/render_entrypoint.py`). Region `virginia`, plan free, health check `/api/v1/readyz` (`render.yaml`). |
| Key Value `a30-ai-platform-redis` | Redis cache/coordination. Plan free, persistence off — volatile, treat as cache only (`render.yaml`; `docs/DISASTER_RECOVERY.md`, section 3). |
| Database `a30-ai-platform-db` | The old Render Postgres (Postgres 16, free). Suspended 2026-12-24, deleted about 2027-01-07; production does not use it (`docs/FREE_TIER_LIMITS_AND_MONITORING.md`). |

Notes: the free plan sleeps when idle; the first request can take up to a
minute (`docs/OPERATOR_RUNBOOK.md`). A push to `main` does not deploy by
itself — deploy from the Render dashboard or with `scripts/render_deploy.py`
(`docs/OPERATIONS_RUNBOOK.md`, section 2.1). Secrets live as environment
variables on the API service in the Render dashboard
(`docs/OPERATIONS_RUNBOOK.md`, section 4).

## Database — Neon

Source: `docs/DISASTER_RECOVERY.md`; `docs/FREE_TIER_LIMITS_AND_MONITORING.md`.

| Service | What it is for |
|---|---|
| Neon Postgres, project `A30 AI Executive`, region `aws-us-east-1` | Production database (database `a30_ai_platform_migrated`). Free plan: 100 CU-hours per project per month (see the review notes in `docs/FREE_TIER_LIMITS_AND_MONITORING.md` — the table there still says "account cap 360000 s per month"). |

The weekly encrypted dump runs from an external runner with
`scripts/neon_backup.py` (`docs/BACKUP_STATUS.md`). Project identifiers are
kept out of the repo and passed via environment variables
(`docs/DISASTER_RECOVERY.md`, status banner).

## AI model — Google Gemini

Source: `render.yaml` (`MODEL_PROVIDER` is `gemini`); `docs/FREE_TIER_LIMITS_AND_MONITORING.md`;
`docs/release/V0_1_KNOWN_LIMITS.md`.

| Service | What it is for |
|---|---|
| Google Gemini API (free tier, flash-lite models) | The model behind chat tasks. Over the free quota, users see a fallback message instead of a reply. Text-to-speech returned 429 last time it was tried. |

Key name only: `GEMINI_API_KEY` (Render env, `render.yaml`).

## Mail — SMTP and Gmail

Source: `render.yaml`; `apps/api/app/email.py`; `apps/api/app/services/transactional_mail.py`;
`docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md`.

| Service | What it is for |
|---|---|
| SMTP account (provider not named in the repo) | Transactional mail: sign-in codes, password resets, welcome mail, invites, digest. Settings are `SMTP_HOST`, `SMTP_PORT` 587, `SMTP_USE_SSL` false, `SMTP_STARTTLS` true (`render.yaml`; `apps/api/app/email.py`). |
| Google Gmail, via OAuth (`gmail.send` scope) | The owner's Gmail connection, used by the API to send transactional mail (`apps/api/app/services/transactional_mail.py`; `POST /api/v1/admin/gmail/send` in `apps/api/app/main.py`). Also the sign-in scopes (`openid`, `email`, `profile`) for "Sign in with Google" (`docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md`). |

The Google OAuth client is in Testing mode: refresh tokens expire after 7
days, which silently stops transactional mail until someone reconnects
(`docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md`). A maintenance job in the worker
checks the Gmail token every 6 hours and warns the owner
(`apps/worker/worker/main.py`, `A30_GMAIL_MAINTENANCE_INTERVAL_SECONDS`
default 21600; `apps/api/app/services/gmail_token_maintenance.py`).

## Analytics — PostHog

Source: `docs/POSTHOG_INTEGRATION.md`.

| Service | What it is for |
|---|---|
| PostHog, US Cloud, host `https://us.i.posthog.com` | Product analytics and exception tracking for web, API and Android. It is not uptime monitoring. Session replay is disabled; click/text autocapture is disabled by design. |

Key names only: `VITE_POSTHOG_PROJECT_TOKEN` (web), `POSTHOG_PROJECT_TOKEN`
(API). The project token is a client-side ingestion key, not a personal API
key (`docs/POSTHOG_INTEGRATION.md`).

## Code and CI — GitHub

Source: repo root `.github/workflows/`; `render.yaml` (repo
`aliwakkaf103-collab/My-workspace`, branch `main`).

| Service | What it is for |
|---|---|
| GitHub (repo `aliwakkaf103-collab/My-workspace`) | Source code, pull requests, and GitHub Secrets holding workflow secrets (`A30_PROD_DATABASE_URL`, `A30_BACKUP_PASSPHRASE`, `A30_DIGEST_TO`, SMTP secrets) (`docs/OPERATIONS_RUNBOOK.md`, section 4). |
| GitHub Actions | CI and scheduled jobs: daily uptime monitor (`a30-uptime-monitor.yml`, cron `23 5 * * *`), Android smoke and APK builds, source validation, weekly backup and weekly digest workflows (both manual-only today — their schedules are commented out). |

## Frontend host — Cloudflare Pages

Source: `.github/workflows/a30-uptime-monitor.yml`;
`docs/PRODUCTION_DEPLOYMENT_GUIDE.md`.

| Service | What it is for |
|---|---|
| Cloudflare Pages (`https://a30-ai-executive.pages.dev`) | A second frontend host for the web app, with a Pages-to-API proxy (`/api/v1/readyz`). The daily uptime monitor still checks it and the proxy. The web app also serves the PostHog public config through the Pages Function `/analytics-config` (`docs/POSTHOG_INTEGRATION.md`). |

## Android testing — Firebase Test Lab

Source: `docs/RUNBOOK_QUICKSTART.md`; `docs/FINISH_LINE.md`.

| Service | What it is for |
|---|---|
| Firebase Test Lab (Robo test) | Runs the Android app on a virtual Pixel 5 (API 30) and checks the site renders. Run 4 on 2026-12-03. No physical-device acceptance test has been done; the owner's own phone check is still open. |

## Support contact

Source: `docs/SUPPORT_CONTACT_SETUP.md`.

The in-app Help & Support screen shows a support email and a WhatsApp
number. The values are not in the repo: they live in `SUPPORT_EMAIL` and
`SUPPORT_WHATSAPP` on the API service in the Render dashboard, and
`GET /api/v1/support-contact` serves them to signed-in users.

## Review notes (2026-12-05)

- The SMTP provider is not named in the repo: `render.yaml` and
  `apps/api/app/email.py` carry only the `SMTP_*` setting names, and the
  weekly-digest workflow refers to "the transactional mail account". The
  provider name has to come from the owner's Render dashboard; it is not
  guessed here.
- Two frontend hosts exist in the sources: Render static
  (`https://ai-platform-0f4e.onrender.com`, named as the web address in
  `docs/OPERATOR_RUNBOOK.md`) and Cloudflare Pages
  (`https://a30-ai-executive.pages.dev`, still probed daily by
  `a30-uptime-monitor.yml`). Which one is the current canonical frontend is
  not settled in the docs — the lead should confirm.
- `docs/PRODUCTION_DEPLOYMENT_GUIDE.md` line 69 notes
  `PUBLIC_APP_URL=https://a30-ai-executive.pages.dev` while `render.yaml`
  sets `PUBLIC_APP_URL` to the Render web URL; that mismatch is the same
  open question as above.
- The Neon cap wording: `docs/FREE_TIER_LIMITS_AND_MONITORING.md` says
  "account cap 360000 s per month" in its table and corrects it to 100
  CU-hours per project per month in its review notes; this page uses the
  corrected wording and says so.
- No Arabic text in this file, so the tanwin rule in
  `apps/web/src/i18n/arCopy.test.ts` does not apply here; the file was read
  first per task rules.
