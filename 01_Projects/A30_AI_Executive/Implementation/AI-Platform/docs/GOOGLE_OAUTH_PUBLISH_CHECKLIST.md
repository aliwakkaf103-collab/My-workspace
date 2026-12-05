# G06 — Google OAuth publish checklist

The platform's Gmail send connection runs on a Google OAuth client in **Testing**
mode. In Testing mode refresh tokens expire after **7 days**, which silently
kills transactional mail (sign-in codes, password resets, welcome mail) until
someone reconnects. G01's maintenance job alerts the owner when that happens;
publishing the app to **Production** removes the 7-day expiry. This checklist is
the path from Testing to Production.

## Current state (as of Dec 2026)

- OAuth consent screen: Testing mode.
- Scopes requested: `gmail.send` (transactional mail), plus the sign-in scopes
  (`openid`, `email`, `profile`) for "Sign in with Google".
- Risk while in Testing: refresh tokens die after 7 days → mail outage →
  G01 maintenance job raises an owner notification.

## Checklist to publish (Production)

1. **Consent screen completeness** (Google Cloud Console → APIs & Services →
   OAuth consent screen)
   - [ ] App name, user-support email, developer contact email set.
   - [ ] App logo uploaded (optional but reduces review friction).
   - [ ] Authorized domains: `onrender.com` entry for the live web origin, or
         the custom domain when one exists.
   - [ ] Privacy policy URL reachable publicly (required for sensitive scopes).
   - [ ] Homepage URL set to the live web app.
2. **Scope justification**
   - [ ] `gmail.send` is a sensitive scope: write the justification text
         ("the platform sends transactional sign-in and notification emails
         the user explicitly requests, from their own connected Gmail").
   - [ ] Demo video prepared (unlisted YouTube) showing the connect flow and
         one transactional send. Required by Google for sensitive scope review.
3. **Verification**
   - [ ] Click "Publish app" → submit for verification.
   - [ ] Answer Google's review emails (they typically ask for the demo video
         and the privacy policy link).
   - [ ] Typical review time: 3–7 days for sensitive scopes; longer if they
         request changes.
4. **After approval**
   - [ ] Confirm status shows "In production".
   - [ ] Reconnect the owner's Gmail once to mint a long-lived refresh token.
   - [ ] Verify: request a sign-in code on the live site, confirm delivery in
         `mail_deliveries` (admin email log) with channel `gmail`.
   - [ ] Keep the G01 maintenance job running: it still catches revoked or
         password-change-invalidated tokens.

## Operational notes

- Until publishing completes, the 7-day Testing expiry is mitigated by
  `scripts/gmail_token_maintenance.py` (G01) run daily as a Render cron job.
- Redirect URIs registered on the client must include both:
  - `https://a30-ai-platform-api.onrender.com/api/v1/auth/google/callback`
  - `https://a30-ai-platform-api.onrender.com/api/v1/integrations/google/callback`
- Do not create a second OAuth client for staging on the free tier; one client,
  Testing mode for experiments, Production for the live connection.

## Review notes (2026-12-05)

Checked 2026-12-05 against Google's current public help pages and the live
repo code. No step was rewritten: facts, numbers and dates above stay as
written except where a checked source below says otherwise. Base commit
68c3855; the file is byte-identical on main @ 7adcab44.

### Confirmed — no change needed

- 7-day Testing expiry (intro, Current state, step 4): Google's Manage App
  Audience page: "Authorizations by a test user will expire seven days from
  the time of consent. If your OAuth client requests an offline access type
  and receives a refresh token, that token will also expire." The only
  exception is an app requesting only name, email address and profile — this
  app also requests `gmail.send`, so the exception does not apply.
  Source: https://support.google.com/cloud/answer/15549945
- `gmail.send` is a sensitive scope (step 2): Google's Gmail scopes page
  lists `https://www.googleapis.com/auth/gmail.send` ("Send email on your
  behalf") under Sensitive scopes, not Restricted — so no third-party
  security assessment (CASA) is required for this scope, unlike
  `gmail.readonly` / `gmail.modify`.
  Source: https://developers.google.com/workspace/gmail/api/auth/scopes
- Publishing ends the 7-day expiry, and a reconnect afterwards is correct
  (step 4): in Production the app is available to any Google Account and the
  7-day rule no longer applies; tokens issued while in Testing still expire
  on their original schedule, so the owner's reconnect after publishing mints
  the long-lived token. Source: https://support.google.com/cloud/answer/15549945
- Consent-screen fields (step 1): app name, user support email, developer
  contact email, homepage URL and privacy policy URL are the branding fields
  Google requires for external production apps; the homepage must be publicly
  accessible, describe the app (not just a login page) and link the privacy
  policy, which must live on the same domain and disclose how Google user
  data is used. Source: https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification
- Demo video required for sensitive scopes (step 2): Google's demo-video
  guidance requires the end-to-end flow including the OAuth grant, the
  complete consent screen and the app functionality using the requested
  scopes. Source: https://support.google.com/cloud/answer/13804565?authuser=35&hl=hi
- Redirect URIs and mail log verified in code (Operational notes, step 4):
  both URIs exist as routes — GET `/api/v1/auth/google/callback`
  (`apps/api/app/main.py:941`, sign-in) and GET
  `/api/v1/integrations/google/callback` (`apps/api/app/main.py:5279`,
  integrations); the integrations URI is also in the default allowed list
  (`packages/providers/providers/oauth.py`). `gmail.send` is in the Google
  provider's allowed scopes there; sign-in requests only
  `openid email profile` (`apps/api/app/services/google_signin.py`). The mail
  log stores the channel (`INSERT INTO mail_deliveries (id, recipient, kind,
  channel, ...)` in `apps/api/app/main.py:783`) and transactional mail reports
  the channel used (`gmail` | `smtp` | `log`).
  `scripts/gmail_token_maintenance.py` exists live (HTTP 200).
- "In production" status (step 4): a project is In production after
  selecting Publish app. Source: https://support.google.com/cloud/answer/15549945

### Changed — update these steps when the checklist is next edited

1. Step 1 header, console path renamed: Google's console now calls it
   Google Auth Platform, with Branding / Audience / Data Access pages
   instead of "APIs & Services → OAuth consent screen". "Publish app" is on
   the Audience page. The old path still redirects in the console, but the
   current docs use Google Auth Platform.
   Sources: https://support.google.com/cloud/answer/15549945 and
   https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification
2. Step 3, "Publish app → submit for verification" merges two separate
   submissions: (a) Publish app flips publishing status to In production
   (Audience page); (b) verification is a separate flow — Verify Branding
   (automated check, usually minutes; manual review 2–3 business days) →
   Publish branding → then a data-access request in the Verification Center
   for the sensitive scope. Google: "you must have a published branding
   status before you can request verification for data access." Publishing
   while still unverified is possible; the unverified-app warning and the
   100-user cap remain until verification completes.
   Source: https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification
3. Step 3, "Typical review time: 3–7 days for sensitive scopes": Google now
   publishes two different figures — "up to 10 days" on the sensitive-scope
   verification page, and 3–5 business days on another developer page (the
   verification FAQ figure quoted in secondary summaries is 10 business
   days). The checklist's 3–7 days matches neither exactly, so it is kept
   as written; plan against the longer figure (up to 10 days) and keep brand
   verification (2–3 business days; automated check usually minutes) as a
   separate wait. Sources:
   https://developers.google.com/identity/protocols/oauth2/production-readiness/sensitive-scope-verification
   and https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification
4. Step 1, authorized domains "onrender.com entry": imprecise. Google
   requires Authorized domains to contain the top private domains used in
   the App-domain URIs and redirect URIs, verified in Search Console by a
   project owner/editor account. `onrender.com` is a public suffix, so the
   project cannot verify the bare domain; the entry must be the full app
   subdomain (`ai-platform-0f4e.onrender.com`), Search Console-verified.
   Source: https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification
5. Step 2, demo video: the checklist omits three of Google's requirements —
   the consent screen language must be set to English, the browser address
   bar must show the OAuth client ID, and the video must show the feature
   using each requested scope for every OAuth client in the project. Google
   also accepts a YouTube, Google Drive or otherwise accessible link —
   unlisted YouTube is the usual form, not the only one.
   Source: https://support.google.com/cloud/answer/13804565?authuser=35&hl=hi

### Open items (not verifiable from the repo)

- Daily G01 run: `render.yaml` (fetched live) defines no cron service or
  schedule, and the script's own docstring says "Render cron job or local
  cron" — confirm where the daily run is actually scheduled (Render
  dashboard cron vs local cron) before relying on the mitigation in
  Operational notes.
- Personal mode (Google's newer single-account user type: no verification,
  no 7-day expiry, no user cap) was considered and ruled out: it is a
  one-time selection for new apps — an existing External app cannot switch
  to it — and this app's Sign in with Google serves multiple users.
  Sources: https://support.google.com/cloud/answer/15549945 and
  https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification
- Reviewer follow-ups go to the developer contact information and the
  support email on the consent screen (step 3): keep both inboxes watched.
  Source: https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification

### Second pass — links and paths (2026-12-05)

Re-checked 2026-12-05 against live main @ 3211453d ("MUSE_TASKS: batch 7
(179-228)"). Links and paths only; no checklist step was changed. The
first-pass base line above ("Base commit 68c3855 … byte-identical on main @
7adcab44") is superseded by this base.

- File paths, all HTTP 200 on raw.githubusercontent.com/main:
  `scripts/gmail_token_maintenance.py`, `render.yaml`,
  `apps/api/app/main.py`, `packages/providers/providers/oauth.py`,
  `apps/api/app/services/google_signin.py`.
- Code references re-confirmed at the same line numbers: GET
  `/api/v1/auth/google/callback` (`apps/api/app/main.py:941`, POST at :1030),
  GET `/api/v1/integrations/google/callback` (`apps/api/app/main.py:5279`);
  `INSERT INTO mail_deliveries (… channel …)` at `apps/api/app/main.py:783`;
  integrations callback in the default allowed list
  (`packages/providers/providers/oauth.py:69`); `gmail.send` in the allowed
  scopes there (`:45`); sign-in scopes `openid email profile`
  (`apps/api/app/services/google_signin.py:26`).
- Redirect URIs live on the deployed API: GET
  `https://a30-ai-platform-api.onrender.com/api/v1/auth/google/callback`
  returns 200; GET `…/api/v1/integrations/google/callback` returns 400
  (route exists — it rejects the request for the missing OAuth `code`
  parameter; a missing route would be 404).
- Google help URLs, all live: Manage App Audience
  (https://support.google.com/cloud/answer/15549945 — curl returned 429
  rate-limit, confirmed by fetched page text instead), Gmail scopes
  (https://developers.google.com/workspace/gmail/api/auth/scopes — 200),
  brand verification
  (https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification
  — 200), sensitive-scope verification
  (https://developers.google.com/identity/protocols/oauth2/production-readiness/sensitive-scope-verification
  — 200), demo video
  (https://support.google.com/cloud/answer/13804565 — curl 429, confirmed by
  fetched page text instead).

### Open items (second pass — links/paths only)

- None: no plainly wrong path or URL was found, so nothing was fixed and
  nothing is left undecided. The first-pass open item stands unchanged:
  `render.yaml` (fetched live) still defines no cron service or schedule,
  so where the daily G01 run is actually scheduled remains unconfirmed.
