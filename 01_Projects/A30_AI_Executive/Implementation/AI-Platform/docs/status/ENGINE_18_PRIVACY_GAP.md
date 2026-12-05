# Engine 18 privacy gap — Privacy, Data Governance & Digital Rights

Status date: 2026-12-05. Engine 18 is **Partial**: some of its designed
capabilities have code, some have none. This page records, capability by
capability, what exists and what is missing, checked against the code at
base commit 39aaf91 in
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/`. Status words
follow `01_Projects/A30_AI_Executive/MASTER_PLAN_FULL_VERSION.md` section 9:
**built** (merged, gated, deployed), **built, not live-tested**,
**in progress**, **not built**, **held** (owner decision or risk).

## Design (what engine 18 is supposed to do)

`01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md` section 3, row 18:

> Privacy, Data Governance & Digital Rights — Classification, consent,
> purpose limitation, data lifecycle, retention, access governance, user
> rights, and lineage.

Section 5, item 6 adds a cross-cutting control, the **Privacy Gateway**:
classify and minimize data before model/provider or connector transfer.
Consent also appears in the row for engine 25 (Human Control &
Transparency), which lists consent among owner-visibility controls.

## Coverage by capability

| Capability (design row 18) | Status | Evidence |
|---|---|---|
| Classification | not built | No classification module found. No file named `*classif*`, `*consent*`, `*lineage*` or `*purpose_limit*` exists in the tree at 39aaf91. The only `classify` match is `apps/web/src/attachments/classify.test.ts`, an attachment test, not data classification. The Privacy Gateway rule (classify and minimize before provider transfer) was not verified in code. |
| Consent | not built | No general consent module exists. The only `consent` match in the fetched OAuth code is the Google consent-screen parameter `"prompt": "consent"` (`packages/providers/providers/oauth.py:137`). That is the OAuth consent flow, not user consent for data use. |
| Purpose limitation | built, not live-tested | Purpose labelling exists: `apps/api/app/usage_purpose.py` (`tracked_generate`, `flush_usage`) tags every API-side model call with a purpose (`chat_reply`, `chat_title`, `chat_search`, `memory_extraction`, `task_run`) and records it in `usage_records` with `agent_key = "purpose:<purpose>"`. That is labelling for usage accounting. Enforcement — blocking a use that falls outside its consented purpose — was not verified: no such check was found in the fetched file, and whether `tracked_generate` runs in production was not verified. |
| Data lifecycle | built, not live-tested | No single lifecycle module exists. The lifecycle pieces that do exist are the retention and purge machinery listed below; they cover the end of the lifecycle, not its start (no classification, no consent record to drive it). |
| Retention | built | Two sweeps are wired into the worker loop (`apps/worker/worker/main.py`): soft-deleted conversations are purged after 30 days by `sweep_soft_deleted_conversations` (`apps/api/app/services/conversation_retention.py`, `RETENTION_DAYS` default 30, `A30_CONVERSATION_RETENTION_DAYS`; worker interval 21600 s / 6 h, `main.py:874,1009-1011`), and expired credential/replay rows are deleted by `sweep_expired_credentials` (`apps/api/app/services/credential_sweep.py`, 14-day margin, 5000 rows per table per run; worker interval 86400 s / 24 h, `main.py:889,1012-1014`). Exception: memory-item retention is not wired — see below. |
| Access governance | built | Covered under engine 05 (Permission & Governance Engine): `apps/api/app/roles.py`, `apps/api/app/tiers.py`, approvals and audit routes, per `docs/status/ENGINES_STATUS.md`. Not re-verified here; engine 18 has no access-governance module of its own. |
| User rights | built | Export: `export_memory` (`apps/api/app/services/memory_export.py`) exports a tenant's own memory as JSON, withholding `confidential`/`restricted` items unless `include_sensitive` is set; `docs/DATA_SAFETY.md` records the user-facing routes `GET /api/v1/memory/export` and `GET /api/v1/conversations/{id}/export`. Deletion: `purge_user` / `purge_tenant` (`apps/api/app/services/admin_purge.py`) purge a user and their solo tenants, owner only. Gap inside this capability: there is no self-service "delete my account" route (owner action only) — see `docs/DATA_SAFETY.md`. |
| Lineage | not built | No data-lineage module exists. The nearest thing is a `provenance` field carried on memory rows (`apps/api/app/services/memory_export.py`, `_FIELDS` includes `provenance`): a field on a row, not lineage tracking. A content search for lineage across the repo was not run; the filename check only is stated here. |

## What exists (the partial coverage)

Per `docs/status/ENGINES_STATUS.md` (checked at a0ebc176; the three code
modules re-verified at 39aaf91 for this page), engine 18 has:

- `apps/api/app/services/memory_retention.py` — `run_retention` retires
  expired memory items (status `superseded`) and rejects stale unreviewed
  candidates. Dry-run by default. Caveat, stated in the file's own
  docstring: "no production caller yet". Confirmed at 39aaf91: zero
  references to `memory_retention` in `apps/worker/worker/main.py`. So
  memory-item retention is **built, not live-tested** — it is not wired
  into any loop.
- `apps/api/app/services/conversation_retention.py` —
  `sweep_soft_deleted_conversations`, wired into the worker loop (see the
  Retention row above).
- `apps/api/app/services/credential_sweep.py` —
  `sweep_expired_credentials`, wired into the worker loop (see the
  Retention row above).
- `docs/DATA_SAFETY.md` — the privacy record this page links to: backup,
  restore, export, account deletion, retention, and the credential sweep,
  with evidence date 2026-12-04 from a local PostgreSQL 16 run, not
  production. See [Data safety](../DATA_SAFETY.md).

## What is missing

- A general consent module: no record of what a user consented to, no
  consent withdrawal, no per-purpose consent. "Consent" in code is only
  the Google OAuth consent-screen parameter.
- A data-lineage module: nothing tracks where a piece of data came from,
  where it went (model, provider, connector), or what derived from it.
- A classification module: nothing labels data by sensitivity before use,
  so the Privacy Gateway rule (classify and minimize before transfer)
  has no code behind it that was verified here.
- Memory-item retention is written but never called in production.
- Self-service account deletion: deletion exists only as an owner action
  (`DELETE /api/v1/admin/accounts/{id}`); the user cannot delete their
  own account from the app.
- Still not cleaned up by any job, per `docs/DATA_SAFETY.md`: image
  uploads (`chat_attachments`) that were never attached to a message.

## Review notes (2026-12-05)

- `docs/status/ENGINES_STATUS.md` lists engine 18 as Partial with the
  same three code modules and the same missing pieces (general consent,
  data lineage); this page re-checked the three modules at 39aaf91 and
  they are all present. The status page itself was checked at a0ebc176,
  an earlier base than 39aaf91.
- Path correction: `docs/status/ENGINES_STATUS.md` cites
  `apps/api/app/providers/oauth.py` (engine 11 row). That path returns
  404 at 39aaf91; the file is
  `packages/providers/providers/oauth.py` (191 lines, fetched). The
  single `consent` match in it is line 137, `"prompt": "consent"`.
- `apps/api/app/services/usage_purpose.py` does not exist at 39aaf91;
  the file is `apps/api/app/usage_purpose.py`. It is cited at the
  correct path in `docs/status/ENGINES_STATUS.md` (engine 09 row).
- Not verified: whether the deployed Render worker actually runs
  commit 39aaf91 (the sweeps are wired in the code; the production run
  was not checked). Not verified: the Privacy Gateway
  classify-and-minimize rule in code. Not verified: a repo-wide content
  search for `lineage` or `consent` — the checks here were a filename
  listing of the tree at 39aaf91 plus the files actually fetched and
  read, listed in the table above.
- `docs/DATA_SAFETY.md` review notes record that audit-row `metadata`
  free-text fields (`reason`, `title`, `key`) can hold user-typed text
  and should be treated as possibly personal; audit rows are kept when
  an account is purged (`actor_id` only, no longer linked to a user).
