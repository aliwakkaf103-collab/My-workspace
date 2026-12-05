# Support quick card — how users reach support

One page for the owner. Full detail: `docs/SUPPORT_CONTACT_SETUP.md`.

## How users reach support

- In the app, users open the Help & Support screen («المساعدة والدعم»).
  It shows a support email address and a WhatsApp number.
  Source: `docs/SUPPORT_CONTACT_SETUP.md`.
- The screen is the only place the contact is shown. The public privacy
  page (`apps/web/public/privacy.html`) points every user to this in-app
  screen instead of listing a contact.
  Source: `docs/SUPPORT_CONTACT_SETUP.md`.
- The values are served by `GET /api/v1/support-contact` to any signed-in
  user. Anonymous callers get 401.
  Source: `docs/SUPPORT_CONTACT_SETUP.md`; `apps/api/app/support_api.py`;
  `tests/unit/test_support_contact_p17.py`.

## Where the values live

- In environment variables on the API service in the Render dashboard,
  never in the repo:
  - `SUPPORT_EMAIL` — the support email address.
  - `SUPPORT_WHATSAPP` — the support WhatsApp number, international format.
  Source: `docs/SUPPORT_CONTACT_SETUP.md`.
- The real values are NOT in the source. Never commit them: not in
  Markdown, not in test fixtures, not in Git history. Owner rule,
  2026-12-05.
  Source: `docs/SUPPORT_CONTACT_SETUP.md`.
- A variable that is not set comes back as `null` and the web app hides
  that row. Nothing falls back to a hardcoded or invented contact.
  Source: `docs/SUPPORT_CONTACT_SETUP.md`;
  `apps/web/src/screens/GuideScreens.tsx` (`SupportScreen()`).

## Change the contact

1. Edit the variable(s) on the API service in the hosting dashboard and
   save.
2. Saving environment variables restarts/redeploys the service; wait for it
   to come back (free plan: the first request after idle can take up to a
   minute).
3. Verify: sign in and open «المساعدة والدعم», or call the endpoint with a
   session token and check the `data.email` / `data.whatsapp` fields show
   the new values.
   Source: `docs/SUPPORT_CONTACT_SETUP.md`.

## If the screen shows nothing

- Both variables unset: the screen shows no contact rows. Set them as
  above.
  Source: `docs/SUPPORT_CONTACT_SETUP.md`.
- Set but not visible: confirm the deploy that includes P17 is live — a
  signed-in call to `GET /api/v1/support-contact` returns 200, or
  `GET /api/v1/readyz` reports `"status": "ready"` — then re-check.
  Source: `docs/SUPPORT_CONTACT_SETUP.md`.
- Any signed-in user can see the contact, not only the owner — a tenant
  member gets 200 with only the two fields.
  Source: `docs/SUPPORT_CONTACT_SETUP.md` review notes;
  `tests/security/test_support_contact_authz_b7.py`.

## Review notes (2026-12-05)

- The endpoint and screen behaviour are cited from
  `docs/SUPPORT_CONTACT_SETUP.md` and its review notes, which checked them
  against code on 2026-12-05 (`apps/api/app/support_api.py`,
  `apps/web/src/screens/GuideScreens.tsx`,
  `tests/unit/test_support_contact_p17.py`,
  `tests/security/test_support_contact_authz_b7.py`). The code was not
  re-read line by line in this task.
- Open drift, not fixed here: `openapi.yaml` still summarises
  `GET /api/v1/support-contact` as "owner session only", though the code
  serves any signed-in user. Flagged for the lead.
  Source: `docs/SUPPORT_CONTACT_SETUP.md` review notes.
- This card names no real contact values — only the setting names and the
  labelled example shapes from the source doc (`support@YOUR_DOMAIN`,
  `+15551234567`, not real values).
- No Arabic wording added beyond the screen name «المساعدة والدعم» quoted
  from the source doc; `apps/web/src/i18n/arCopy.test.ts` was read first
  per protocol (tanwin-then-alef, `sfStep2` has no "(manifest)").
