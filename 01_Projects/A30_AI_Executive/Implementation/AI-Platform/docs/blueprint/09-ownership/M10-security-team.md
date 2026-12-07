# 09 Ownership: M10 Security team — independent auditor, incident playbooks, scoped telemetry

Source: the "Files it owns", "Files it must not touch" and "Data it owns" headings of
`docs/blueprint/04-sections/M10-security-team/HANDOFF.md` (the HANDOFF stays the source; if it
changes, this page is stale). Milestone text: `docs/POST_V1_PLAN.md`, section "M10"
(effort 6–10 days). Written against `origin/main` `94e6466`. Paths are relative to
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/`. Nothing was run; tests are
read and listed, not run, and no test result is claimed. Line numbers are not used
because they drift.

## 1. Scope

- Independent auditor: a Security Auditor path that can read Cyber Defense evidence
  (assets, events, incidents, responses, audit events) and record its own finding or
  block, without being able to change them
  (`docs/blueprint/04-sections/M10-security-team/HANDOFF.md`, Scope).
- Incident playbooks: written playbooks for the incident types the SOC rules produce,
  and one rehearsal run, recorded as evidence (same source).
- App-layer telemetry: security events from the app itself (auth failures, rate limits,
  lockdown refusals) feed the existing SOC event ingest for an authorized asset, scoped
  per tenant (same source).
- Outcome, per `docs/POST_V1_PLAN.md` M10: the Security Auditor role can independently
  inspect Cyber Defense evidence, incident response playbooks exist and are rehearsed
  once, and security telemetry covers the app layer.

Status at this base: partly landed. The playbook routes and doc exist
(`apps/api/app/soc_playbooks.py`, `docs/PLAYBOOKS_M10.md`), but that doc's own status
line says NOT done: the one rehearsal on a real authorized asset, the independent
read-only Auditor role (needs a migration and a new permission), app-layer telemetry,
and no live probe. A playbook never rehearsed is marked untested
(`docs/blueprint/04-sections/M10-security-team/HANDOFF.md`, Acceptance criteria 5).

## 2. Data it owns

- New tenant table with RLS and a migration
  (`docs/dev/HOWTO_MIGRATIONS.md`): `security_audit_findings`. It does not exist at
  this base — no file in the tree mentions `audit_finding` — so the migration number
  comes from the lead. Migration head at this base is
  `migrations/versions/0050_opportunity_sheets.py`.
- Reads, does not own: `security_incidents`, `incident_responses`,
  `approval_requests`, `audit_events`, and the SOC event tables
  (`docs/blueprint/04-sections/M10-security-team/HANDOFF.md`, "Data it owns").
- The SOC tables were created by migration 0007
  (`migrations/versions/0007_p8_defensive_soc.py`, verified in the tree at this base;
  the HANDOFF marked this [UNVERIFIED]).
- Audit events to add through `record_audit_event` (imported in
  `apps/api/app/soc_api.py` from `app.helpers`): `soc.audit_finding`,
  `soc.response_blocked`.

## 3. Files it owns

New (do not exist at this base; the HANDOFF proposes them):

- Auditor module and routes: `GET /api/v1/soc/audit/evidence?incident_id=` (read-only
  bundle for one incident), `POST /api/v1/soc/audit/findings` (body `{incident_id,
  verdict: "confirmed"|"disputed"|"escalate", note}`), `GET /api/v1/soc/playbooks`.
  New permission `soc:audit`, held by a new auditor role and not by the role that
  holds `soc:respond`.
- The `security_audit_findings` migration and its tests.
- `docs/playbooks/` (one file per incident type) — the directory does not exist at
  this base.
- A `docs/dev/api/` page for the new module — no SOC page exists under `docs/dev/api/`
  at this base.

Already landed at this base (M10 work; owned from here on):

- `apps/api/app/soc_api.py` — `register_soc(app)` wires all `/api/v1/soc/` routes:
  assets, events, rules, incidents, `propose-response` (`_propose_soc_response`) and
  `responses/{id}/execute` (`_execute_soc_response`). Execution requires an approved
  approval row, else 403 `POLICY_DENIED`. (The HANDOFF, written at `2b65507`, said the
  routes live in `main.py`; at this base they live here.)
- `apps/api/app/soc_playbooks.py` — `register_soc_playbooks(app)`,
  `playbook_route` (requires `soc:read`).
- `docs/PLAYBOOKS_M10.md` — playbook content and status, including the Postgres
  finding that `tenant_memberships.role` had a CHECK that did not list `auditor`.
- `migrations/versions/0048_soc_proposed_by.py`,
  `migrations/versions/0049_auditor_role_check.py` (widens the role CHECK; no data
  change).
- Tests: `tests/unit/test_soc_playbooks_m10.py`,
  `tests/unit/test_soc_telemetry_m10.py`,
  `tests/security/test_soc_separation_m10.py`, `tests/rehearsal/soc_rehearsal.py`.
  Existing SOC tests to keep green: `tests/unit/test_soc_asset_window.py`,
  `test_soc_incident_newest_events.py`, `test_soc_pg_types.py`,
  `test_soc_rules_and_oauth_providers_b6.py`.

Related, already exists, not owned by this page's list: the weekly digest
(`docs/dev/services/security_digest.md`) and the credential sweep
(`docs/dev/services/credential_sweep.md`).

## 4. Files it must not touch

- `apps/worker/worker/soc_agent.py` correlation and MITRE classification rules —
  `assert_asset_authorized`, `classify_event_mitre`, `ingest_security_event`,
  `correlate_incident` — except a failing test that proves a bug.
- The approval check in `_execute_soc_response` (`apps/api/app/soc_api.py`) beyond
  adding the block rule: a `disputed` or `escalate` finding blocks execution until a
  human clears it (403 `POLICY_DENIED`).
- `apps/api/app/security.py`, auth, cookies, rate limiters.
- Role tables for existing roles: adding a role or permission goes through the lead.
  At this base `packages/policies/policies/__init__.py` holds `soc:read`, `soc:write`
  and `soc:respond` only — `soc:audit` does not exist yet. Admin and Reviewer hold
  all three SOC permissions; Owner holds `*`; Operator, Developer and Member hold
  none of them (same file).
- `apps/worker/worker/agents.py`: the `security_audit` catalog agent lives there
  (`AGENT_CATALOG["security_audit"]`, tools `knowledge_search` and
  `document_reader` only, 5 steps, 1.5 USD). M07 owns that file
  (`docs/blueprint/09-ownership-m07-m12.md`, M07 row); M10 does not edit it.

## 5. Shared files: nobody owns them, the lead reviews

These four files are shared across milestones. M10 never edits them inside a feature
patch. Each change is a separate small patch, rebased on current main, reviewed by
the lead, and described in its own cover note. All four exist at this base (verified
in the tree at `94e6466`):

- `apps/api/app/main.py` — one registration line only, the same pattern as the
  existing `register_soc(app)` and `register_soc_playbooks(app)` calls. The builder
  never merges and never deploys.
- `openapi.yaml` (AI-Platform root) — the three proposed audit/playbook routes must
  be added here when they land; M10 does not own the file. M07 and M08 are also
  barred from it (`docs/blueprint/09-ownership-m07-m12.md`, gap 1), so the lead
  decides who writes the update, and the patch is separate from the route code.
- `apps/web/src/i18n/translations.ts` — auditor UI strings only (evidence bundle,
  findings, playbook list), as one small patch. No other strings in the same patch.
- `apps/web/src/styles/global.css` — auditor screen styles only, as one small patch.
  No unrelated style changes in the same patch.

## 6. Overlaps and decisions the lead must make first

1. **Auditor role design.** A user must not hold both `soc:respond` and `soc:audit`
   by accident, and the same user or agent that proposed or executed a response
   cannot file the audit finding for it (403 `POLICY_DENIED` otherwise). The
   `soc:audit` permission and the role that holds it are a lead decision
   (`docs/blueprint/09-ownership-m07-m12.md`, M10 row, "Open").
2. **Migration number** for `security_audit_findings` (head at this base is `0050`;
   the combined ownership page still says `0042` — stale).
3. **M12 must not touch sections owned by M10**
   (`docs/blueprint/09-ownership-m07-m12.md`, M12 row).
4. **Scheduled image scans (Trivy)** depend on the CI setup; the workflow files were
   not found at the AI-Platform root, so their location and current Trivy config are
   [UNVERIFIED] (HANDOFF, Risks). Still unverified at this base.
5. **Env name (name only):** proposed `A30_APP_TELEMETRY_ENABLED`, default off, like
   `A30_MONITORS_ENABLED`. Register in the env-names contract and
   `docs/dev/ENV_VARS_REFERENCE.md` through the lead. Never commit values.

## 7. Out of scope (from the HANDOFF)

- A SIEM. Wazuh is rejected for the free tier; osquery only if a real host needs
  telemetry (`docs/POST_V1_PLAN.md` M10).
- Any offensive testing, or any asset not in the authorized asset list.
- Automatic containment. Responses stay human-approved.
- Paid scanners or hosted services.

## 8. Acceptance criteria (from the HANDOFF; unchanged)

1. A user with only `soc:audit` can read the evidence bundle and file findings, and
   cannot create assets, events, rules, incidents or responses (403).
2. The proposer or executor of a response cannot audit it.
3. A `disputed` or `escalate` finding makes `_execute_soc_response` return 403 until
   cleared by a human with the right permission.
4. Tenant A never sees tenant B evidence or findings (RLS test).
5. One playbook rehearsal is run on a test tenant and the record is stored as a doc:
   steps taken, time, what failed. A playbook never rehearsed is marked untested.
6. With `A30_APP_TELEMETRY_ENABLED` off, no new events are written. With it on, an
   auth-failure burst produces one normalized event on an authorized asset, and no
   password, token or email address is in the event text.
7. No existing SOC test changes.
8. Gate passes and a live probe of the three new routes is recorded, or marked
   untested.

## Review notes (2026-12-07)

- The same ownership is already covered in substance in
  `docs/blueprint/09-ownership-m07-m12.md` (M10 row: `security_audit_findings`,
  auditor module/routes/migration/tests, `docs/playbooks/`, the `docs/dev/api/`
  page, the `soc_agent.py` / `execute_soc_response` / `security.py` forbiddens, and
  the open `soc:audit` role-design item). This per-milestone page is consistent
  with it; the HANDOFF stays the source for both.
- Differences found while verifying this page against the tree at `94e6466`:
  - Migration head is `0050_opportunity_sheets.py`, not `0042` as the combined page
    says.
  - The SOC routes live in `apps/api/app/soc_api.py` (`register_soc`), not in
    `main.py` as the HANDOFF (written at `2b65507`) says; `main.py` only holds the
    registration calls.
  - The SOC tables' migration number is no longer [UNVERIFIED]: it is
    `migrations/versions/0007_p8_defensive_soc.py`.
  - Playbook routes, playbook doc, telemetry/separation tests and migrations
    `0048`/`0049` have already landed; the rehearsal, the Auditor role and the
    telemetry are still not done, per the status line in `docs/PLAYBOOKS_M10.md`.
  - `soc:audit` still does not exist in `packages/policies/policies/__init__.py`.

## Not verified

- No test was run and no live probe was made; every claim here is code-only or
  tree-verified, never live-proven.
- Whether the lead has decided the auditor role design or assigned the
  `security_audit_findings` migration number.
- Trivy scheduled-scan workflow location (see section 6, item 4).
