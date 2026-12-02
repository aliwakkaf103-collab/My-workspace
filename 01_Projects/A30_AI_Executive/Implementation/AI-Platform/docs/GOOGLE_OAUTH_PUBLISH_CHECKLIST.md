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
