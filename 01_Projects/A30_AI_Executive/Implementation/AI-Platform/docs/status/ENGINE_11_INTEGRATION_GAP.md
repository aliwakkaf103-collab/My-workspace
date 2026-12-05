# Engine 11 — API & Integration Intelligence: integration gap

Status date: 2026-12-05. Base commit 39aaf91. Status: **Partial**.
Engine 11 is one of the 7 partial engines in
`docs/status/ENGINES_STATUS.md` and in `MASTER_PLAN_FULL_VERSION.md`
section 9 (the other partials are 07, 08, 14, 18, 19, 25). All paths
below are under `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`
unless stated otherwise. All code claims were checked against the files
fetched at 39aaf91; anything not read is marked "not verified".

## What the design promises

`01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`, section 3, row 11:

> Discover services, manage connectors, map schemas, authenticate, test
> compatibility, process webhooks, monitor and recover integrations.

That is 8 named capabilities. 3 exist in full or in part, 5 do not exist.

## What exists

### Manage connectors — exists

- `apps/api/app/main.py:4398` — `GET /api/v1/integrations`
  (`list_integrations`): lists the tenant's non-revoked rows from
  `tool_connections`, permission `integration:read`.
- `apps/api/app/main.py:4411` — `POST /api/v1/integrations`
  (`create_integration`): inserts a row into `tool_connections` with
  provider, name, credential reference, scopes, and status `active`;
  permission `integration:write`; audited as `integration.created`.
- `apps/api/app/main.py:4442` — `DELETE /api/v1/integrations/{integration_id}`
  (`revoke_integration`): marks the row `revoked`; audited as
  `integration.revoked`.
- Web UI: `apps/web/src/integrations/IntegrationsPanel.tsx` (85 lines) —
  Revoke calls `POST /integrations/{id}/revoke`, Disconnect calls
  `DELETE /integrations/{id}`; both confirm first, then reload.
- Test files exist for this area (`tests/unit/test_integration_crud_audit.py`,
  `tests/unit/test_integration_project_scope.py`,
  `tests/unit/test_integration_scopes_bound.py`); their contents were not
  read, so pass/fail is not verified.

### Authenticate — exists (OAuth 2.0 + PKCE, 2 providers only)

- `packages/providers/providers/oauth.py` (191 lines):
  `generate_pkce_pair`, `OAuthProviderConfig`, `StandardOAuth2Adapter`
  (authorization URL with S256 code challenge, code exchange, token
  refresh, token revocation), `get_oauth_adapter`. `OAUTH_PROVIDERS` holds
  exactly 2 providers: `google` and `microsoft`. No other provider is
  configured.
- `apps/api/app/main.py:173` imports `OAUTH_PROVIDERS`,
  `generate_pkce_pair`, and `get_oauth_adapter` from `providers.oauth`.
- `apps/api/app/main.py:5215` — `GET /api/v1/integrations/providers`
  (lists the supported OAuth 2.0 providers and allowed scopes).
- `apps/api/app/main.py:5224` — `POST /api/v1/integrations/connect`
  (starts the OAuth 2.0 + PKCE authorization flow; stores the state in
  `oauth_states`; fails with 503 when the provider's OAuth client id is
  not configured).
- `apps/api/app/main.py:5279` — `GET /api/v1/integrations/google/callback`
  (browser landing endpoint for the Google OAuth consent redirect).
- `apps/api/app/main.py:5397` — `POST /api/v1/integrations/callback`
  (completes the OAuth 2.0 callback and stores encrypted tokens in
  `oauth_tokens`, linked to a `tool_connections` row).
- `apps/api/app/main.py:5473` — `POST /api/v1/integrations/{integration_id}/revoke`
  (`revoke_oauth_integration`): revokes the token at the provider where
  supported, marks `oauth_tokens` revoked, marks the connection revoked,
  audited as `integration.revoked`.
- Note: Microsoft has no `revoke_url` in its provider config
  (`packages/providers/providers/oauth.py`: `revoke_url=None`), so
  `revoke_token` returns False for Microsoft and only the local record is
  revoked. Not verified live.

### Monitor integrations — partial (status display only)

- `apps/web/src/admin/security/IntegrationHealthPanel.tsx` (113 lines,
  B06) shows connection status from `GET /integrations` plus Gmail token
  expiry/failure alerts raised by the G01 maintenance job (notification
  type `gmail_token_maintenance`). It displays status; it does not probe
  an integration, test it, or recover it.

## What does not exist

### Discover services — not built

No service-discovery code exists. No file with `discover` in its path
exists under the platform tree at 39aaf91 (checked by listing the full
tree: 1501 paths). The only use of "discovery" in `apps/api/app/main.py`
is the chat model router (`main.py:3058`), which is model discovery, not
service discovery.

### Map schemas — not built

No schema-mapping module exists. No file with a schema-mapping name
exists in the platform tree at 39aaf91; the only `schema` matches are
database schema files and `tests/unit/test_tool_schema_bool_not_number.py`.
Adjacent but not the same: `packages/providers/providers/tool_gateway.py:60`
(`validate_json_schema`) validates a payload against a supplied JSON
schema, and `ProductionToolGateway` (`tool_gateway.py:111`) registers and
executes tools. That is validation, not mapping one provider's schema to
another's, and whether the gateway is used by the integration routes was
not verified.

### Test compatibility — not built

No compatibility-test, ping, or health-check route exists among the 8
integration routes in `apps/api/app/main.py`, and no file with `compatib`
in its path exists in the platform tree at 39aaf91.

### Process webhooks — not built

No webhook code exists. The word "webhook" occurs 0 times in
`apps/api/app/main.py` (5748 lines), and no file with `webhook` in its
path exists anywhere in the platform tree at 39aaf91. There is no
endpoint that receives, verifies, or dispatches an incoming webhook.

### Recover integrations — not built

No recovery or reconnect route exists. The only terminal action is
revoke: a failed or expired integration can be revoked and re-connected
from scratch, not recovered in place. The word "recover" has no
integration-related match in `apps/api/app/main.py`.

## Capability table

| # | Designed capability | State | Evidence (fetched at 39aaf91) |
|---|---|---|---|
| 1 | Discover services | Not built | No `discover` file in the tree; `main.py:3058` is model-router discovery only |
| 2 | Manage connectors | Built | `main.py:4398, 4411, 4442`; `IntegrationsPanel.tsx` |
| 3 | Map schemas | Not built | No schema-mapping module; `tool_gateway.py:60` validates, does not map |
| 4 | Authenticate | Built | `packages/providers/providers/oauth.py`; `main.py:5215-5510` (OAuth block; 8 integration routes total across `main.py:4398-5510`) |
| 5 | Test compatibility | Not built | No test/ping route; no `compatib` file in the tree |
| 6 | Process webhooks | Not built | 0 matches for "webhook" in `main.py`; no `webhook` file in the tree |
| 7 | Monitor integrations | Partial | `IntegrationHealthPanel.tsx` displays status and Gmail token alerts only |
| 8 | Recover integrations | Not built | No recovery/reconnect route; revoke is the only terminal action |

Count: 2 built (manage connectors, authenticate), 1 partial (monitor),
5 not built (discover, map schemas, test compatibility, webhooks,
recover), out of 8 designed capabilities.

## Live-test status

Not verified. No live probe of the integration routes against the
deployed API was run for this page, so nothing here is claimed as
live-tested. The OAuth flow additionally depends on provider client ids
being configured (`main.py:5239-5241` returns 503 when one is missing);
whether they are configured on the deployed build was not verified.

## What would close the gap

Each item below is not built; building any of them is an owner/lead
decision, not promised inside the 4 to 6 week full-version window —
`MASTER_PLAN_FULL_VERSION.md` section 9 states that building all 25
engines as designed is a separate, longer program.

1. Service discovery: a registry or discovery flow for services beyond
   the 2 configured OAuth providers.
2. Schema mapping: mapping provider payloads/schemas to A30's internal
   shape (not just `validate_json_schema`).
3. Compatibility testing: a test/ping route that checks a connected
   integration still works.
4. Webhook processing: an endpoint that receives, verifies, and
   dispatches incoming webhooks.
5. Recovery: reconnect/refresh handling that restores a failed
   integration in place instead of revoke-and-reconnect.

## Review notes (2026-12-05)

- Correction to `docs/status/ENGINES_STATUS.md`: its engine-11 row cites
  `apps/api/app/providers/oauth.py`. That path returns HTTP 404 at
  39aaf91 — the file is `packages/providers/providers/oauth.py`. The
  "Partial" verdict itself still stands. This page does not edit
  `ENGINES_STATUS.md`; the correction is recorded here for the lead.
- `ENGINES_STATUS.md` also understates the auth half: it lists only the
  list/connect/revoke routes, while the full OAuth 2.0 + PKCE flow
  (`main.py:5215-5510`: providers list, connect, Google callback,
  callback with encrypted token storage, OAuth revoke) exists and was
  verified by reading the code at 39aaf91.
- The request models (`IntegrationCreateRequest`, `OAuthConnectRequest`,
  `OAuthCallbackRequest`) are imported from the `contracts` module
  (`main.py:97-101`); the contracts file itself was not read, so field
  details beyond what the routes use (provider, name, credential
  reference, scopes, project id) are not verified.
- The web panels (`IntegrationsPanel.tsx`, `IntegrationHealthPanel.tsx`)
  were read; the subscriber page
  (`apps/web/src/subscriber/SubscriberIntegrationsPage.tsx`) was not
  read, so its behaviour is not verified.
- `tool_gateway.py` (272 lines) was read for its public surface only
  (`validate_json_schema`, `ProductionToolGateway`); whether any
  integration route calls it was not verified.
- Status words follow `MASTER_PLAN_FULL_VERSION.md` section 9, which
  lists engine 11 among the 7 partial engines. The plan's defined status
  words (built / built, not live-tested / in progress / not built /
  held) have no single word for a partial engine, so this page keeps the
  plan's own word, "partial", and states the per-capability state in the
  table above instead of forcing one plan word onto the whole engine.
- No Arabic copy appears in this page, so no Arabic wording decision
  arose. All numbers use Western digits.
