# Support contact setup (Help & Support screen)

B100 / P17. The in-app Help & Support screen («المساعدة والدعم») shows a support email
and a WhatsApp number. This repo is public, so the real values are NOT in the source:
they live in environment variables on the API service, and `GET /api/v1/support-contact`
serves them to any signed-in user (anonymous callers get 401). This file names no values.

## Environment variables

Set on the hosting provider's API service (Render dashboard -> the API service ->
Environment):

| Variable | Holds | Example shape (not a real value) |
|---|---|---|
| `SUPPORT_EMAIL` | The support email address | `support@YOUR_DOMAIN` |
| `SUPPORT_WHATSAPP` | The support WhatsApp number, international format | `+15551234567` |

- A variable that is not set comes back as `null` and the web app hides that row. Nothing
  falls back to a hardcoded or invented contact.
- Never commit the real values: not in Markdown, not in test fixtures, not in Git history.
  Owner rule, 2026-12-05.
- The public privacy page (`apps/web/public/privacy.html`) points every user to this
  in-app screen instead of listing a contact.

## Change the contact

1. Edit the variable(s) on the API service in the hosting dashboard and save.
2. Saving environment variables restarts/redeploys the service; wait for it to come back
   (free plan: the first request after idle can take up to a minute).
3. Verify: sign in and open «المساعدة والدعم», or call the endpoint with a session token:
   `curl -H "Authorization: Bearer <token>" https://<api-host>/api/v1/support-contact`
   and check the `data.email` / `data.whatsapp` fields show the new values.

## If the screen shows nothing

- Both variables unset: the screen shows no contact rows. Set them as above.
- Set but not visible: confirm the deploy that includes P17 is live — a signed-in call to
  `GET /api/v1/support-contact` returns 200, or `GET /api/v1/readyz` reports
  `"status": "ready"` — then re-check.

## Review notes (2026-12-05)

Second pass, claims checked against code on main (2026-12-05). One wrong statement fixed
above: no version is shown on any health page — `GET /api/v1/readyz` returns status/db
only, with no version field (`apps/api/app/main.py`, `health_ready` / `_readiness_check`),
and the web app shows no version display either — so the old "(the version on the health
page)" check was replaced with verifiable checks.

- Endpoint serves env vars to any signed-in user; anonymous callers get 401:
  `apps/api/app/support_api.py`, `register_support_contact()` / `support_contact()`
  (reads `SUPPORT_EMAIL` / `SUPPORT_WHATSAPP` via `os.environ.get(...) or None`, guarded
  by `get_current_context`); pinned by `tests/unit/test_support_contact_p17.py`
  (`test_unauthenticated_is_401`, `test_owner_gets_env_values`,
  `test_unset_env_returns_nulls`).
- Any signed-in user includes a tenant member, not only the owner:
  `tests/security/test_support_contact_authz_b7.py`
  (`test_member_session_gets_200_with_only_the_two_fields`; Ali decision 2026-12-05).
- Unset variable comes back as `null` and the web app hides that row:
  `apps/web/src/screens/GuideScreens.tsx`, `SupportScreen()` (fetches `/support-contact`,
  renders `mailto:` / `https://wa.me/` links only for set values, shows the
  "unavailable" message when both are unset).
- Privacy page points users to the in-app screen and lists no contact:
  `apps/web/public/privacy.html` (points users to the in-app «المساعدة والدعم» screen).
- The variables are dashboard-only: `render.yaml` declares no `SUPPORT_EMAIL` /
  `SUPPORT_WHATSAPP` keys (API service, `plan: free`, `healthCheckPath: /api/v1/readyz`),
  and they are absent from `.env.example` too.
- No real personal data in this file: the only values are the labelled example shapes
  `support@YOUR_DOMAIN` and `+15551234567`.
- Open drift (not changed here — different file): `openapi.yaml` still summarises
  `GET /api/v1/support-contact` as "owner session only", though the code serves any
  signed-in user; flagged for the lead.
