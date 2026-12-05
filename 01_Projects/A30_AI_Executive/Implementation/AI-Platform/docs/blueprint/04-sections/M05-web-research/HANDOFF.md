# HANDOFF M5: Web research with sources and citations

Milestone source: `docs/POST_V1_PLAN.md`, section "M5 — Real research: web search with sources and citations" (effort 4-7 days; owner decision "SearXNG self-host vs a free API quota" is still open, see Risks).

## Scope

Give the research agent a way to fetch fresh public web sources and answer with citations and contradiction notes, instead of only tenant knowledge (`docs/POST_V1_PLAN.md`, M5 Outcome).

What exists today (verified):
- The research agent's tool allowlist is `{"knowledge_search", "document_reader"}`, 5 steps, 1.0 USD, 45 s, handoff to `knowledge` and `data_analysis` (`apps/worker/worker/agents.py`, `AGENT_CATALOG["research"]`). There is no web tool.
- The tool gateway registers four tools: `knowledge_search`, `calculator`, `document_reader`, `external_notify`. Adding a tool is `ProductionToolGateway.register(ToolDefinition(...))`; names `shell, bash, exec, eval, system, subprocess` are forbidden; payloads are JSON-schema checked, secret-scanned, rate limited per (tenant, tool) and gated by `authorize_action` (`packages/providers/providers/tool_gateway.py`).
- `document_reader` is a stub that returns `{"document_ref", "untrusted_content": true}` (same file). `knowledge_search` is rebound per tenant in the worker to `hybrid_knowledge_search` (`apps/worker/worker/main.py`, `_wire_knowledge_tool`).
- Citations for tenant documents exist: `GET /api/v1/knowledge/citations?query=&document_id=&limit=` returns `{query, items[{n, chunk_id, document_id, filename, page_number, section_title, chunk_index, score, text, truncated, untrusted_content}]}` (`apps/api/app/knowledge_citations.py`). Web citations must be a sibling of this shape, not a replacement.
- Synthesis treats all tool output as untrusted: `synthesize_with_agent` wraps outputs in `<untrusted_data>` and escapes `<` and `>` (`apps/worker/worker/agents.py`, `_escape_untrusted`).
- No outbound-fetch helper and no SSRF test exists. `docs/PENTEST_CHECKLIST.md` (lines 19 and 203-208) lists SSRF as a control but records "NOT matched to code found". The only deny-by-default egress control is the skill sandbox allowlist (`apps/worker/worker/skill_sandbox.py`, lines 287-315). `apps/api/app/services/monitors.py::default_fetch` uses `urllib` for operator-set URLs only and does not block private addresses.

Build (proposed):
1. A `web_search` tool (query to a ranked list of `{title, url, snippet, published?}`) and a `web_fetch` tool (url to cleaned text, size capped) registered in the gateway, both read-only, `RiskLevel.LOW`.
2. A search provider interface with one free provider selected by env. The plan lists Brave Search API free quota, Tavily free quota, `ddgs` (MIT, unofficial, spike only) and SearXNG (AGPL-3.0, self-host). Recommended first: one official free-quota API behind the interface, so SearXNG can be added later without touching callers. This is a recommendation; the owner decides (`docs/POST_V1_PLAN.md`, "Decisions that are the owner's").
3. A safe outbound fetch helper: http/https only, resolve DNS then reject private, loopback, link-local and cloud-metadata addresses, re-check after each redirect, cap redirects, bytes and seconds, strip scripts. This closes the SSRF gap above.
4. Research agent change: add the two tools to `allowed_tools` for `research` only, and require the final answer to list sources with URL, fetch time and a per-claim source index.
5. A contradiction note: when two fetched sources disagree on a claim, the answer states both and names the sources. Implementation is prompt-level plus a structured `sources[]` and `conflicts[]` field in the task result.
6. A per-tenant daily web-search quota with a clear user message when exhausted.

## Out of scope

- SearXNG hosting and any new always-on service (decision pending with the owner).
- Paid search or paid model tiers (`docs/POST_V1_PLAN.md`, "Explicitly not planned").
- Browsing that logs in, fills forms or executes page scripts.
- Giving `web_search` or `web_fetch` to any agent other than `research` (handoff targets keep their current allowlists).
- Changing the tenant knowledge search, document upload or chunking code.
- Telegram, voice, email or phone features (M2-M4, M9).
- Storing full web pages long term. Only the cited excerpt and URL are kept with the task result.

## Interface contracts with API shapes

All routes use the shared envelope and error shape; see [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md) and [error-codes](../../03-contracts/error-codes.md). Roles and permissions: [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md).

Existing, must stay unchanged:
- `GET /api/v1/knowledge/citations` (shape above). Permission `document:read`.
- `GET /api/v1/agents/catalog` lists the specialized catalog (`apps/api/app/main.py`, route at line ~5074). Its output for `research` gains the two tool names; field names do not change.

Proposed gateway tools (Python, in `packages/providers/providers/tool_gateway.py` registration style):
```
web_search  input : {"query": str (<=300), "limit": int 1..8 (default 5), "step_id"?: str}
            output: {"query": str, "provider": str, "results": [{"title": str, "url": str, "snippet": str,
                     "published": str|null, "untrusted_content": true}], "quota_remaining": int|null}
web_fetch   input : {"url": str (<=2000), "step_id"?: str}
            output: {"url": str, "final_url": str, "status": int, "fetched_at": str (ISO UTC),
                     "text": str (<= 20000 chars), "truncated": bool, "untrusted_content": true}
```
Both use `additionalProperties: false`, side_effect false, rate limit set per tool. Errors come back as `ToolExecutionOutcome(ok=False, error=...)` like the existing tools.

Proposed task result addition (inside the existing task `result` JSON, no new route):
```
"sources": [{"n": 1, "url": str, "title": str, "fetched_at": str, "excerpt": str (<=500)}],
"claims":  [{"text": str, "source_ns": [int]}],
"conflicts": [{"claim": str, "source_ns": [int], "note": str}]
```

Proposed read route for the UI (optional, second patch): `GET /api/v1/research/quota` returns `{"data": {"limit": int, "used": int, "resets_at": str}}`, permission `task:read`. Modeled on `GET /api/v1/skill-quota` (`apps/api/app/skill_foundry_api.py`, `quota_state`).

Proposed error codes (add to the shared list through the lead, not by editing it here): `FETCH_BLOCKED` (403, private or disallowed address), `SEARCH_UNAVAILABLE` (503). Existing codes to reuse: `QUOTA_EXCEEDED` (429, used for the skill daily quota in `apps/api/app/skill_foundry_api.py`, `skill_quota_guard`), `VALIDATION_ERROR`, `POLICY_DENIED`, `SERVICE_UNAVAILABLE` (seen in `apps/api/app/main.py` and `apps/api/app/skill_foundry_api.py`). Check `packages/contracts/api-error-codes.json` before adding.

## Data it owns

Proposed, additive migration (next free revision after `0039_perf_indexes.py`; confirm the head with `ls migrations/versions` on the base):
- `web_search_usage(id UUID PK, tenant_id UUID FK, day DATE, count INTEGER, UNIQUE(tenant_id, day))` with `ENABLE` and `FORCE ROW LEVEL SECURITY` and the standard `tenant_isolation` policy used by every tenant table (pattern: `migrations/versions/0037_agent_registry_m7.py`).
- Optional: `web_fetch_cache(tenant_id, url_hash, fetched_at, text)` with short expiry. Skip if quota allows.

It does not own: `tasks`, `documents`, `document_chunks`, `agent_definitions`. It writes only to its own tables and to the task `result` JSON through the normal worker path.

## Env names (names only)

Existing and read by this feature: `MODEL_PROVIDER`, `GEMINI_API_KEY`, `OPENAI_API_KEY`, `APP_ENV` (`packages/providers/providers/router.py`, `apps/worker/worker/main.py`).
Proposed new: `A30_SEARCH_PROVIDER` (values such as `off`, `brave`, `tavily`), `A30_SEARCH_API_KEY`, `A30_SEARCH_DAILY_LIMIT`, `A30_FETCH_MAX_BYTES`, `A30_FETCH_TIMEOUT_SECONDS`. Default must be `off`, matching how `A30_MONITORS_ENABLED` and `A30_SUPERVISOR_SCAN_ENABLED` default to off (`apps/worker/worker/main.py`). Register names in [env-names](../../03-contracts/env-names.md) and in `docs/ENV_VARS_REFERENCE.md` (the lead owns that file). Never commit values.

## Files it owns

New (proposed): `packages/providers/providers/search.py` (provider interface and the one provider), `packages/providers/providers/safe_fetch.py` (SSRF-safe fetch), `apps/api/app/research_quota.py` (only if the quota route is built), one migration file, `tests/unit/test_web_search_tool.py`, `tests/unit/test_safe_fetch.py`, `tests/unit/test_research_citations.py`, `tests/security/test_safe_fetch_ssrf.py`, `docs/RESEARCH_WEB.md`.
Small edits allowed (named lines only): the tool registration in `packages/providers/providers/tool_gateway.py` (`_register_defaults`), and the `research` entry's `allowed_tools` in `apps/worker/worker/agents.py`.

## Files it must not touch

`apps/api/app/main.py` (huge shared file; register new routes in a new module the way `apps/api/app/knowledge_citations.py` does, one registration line is the lead's), `apps/api/app/deps.py`, `apps/api/app/envelope.py`, `packages/policies/policies/__init__.py` (permission sets are the lead's), `apps/api/app/services/knowledge.py`, the document pipeline (`apps/worker/worker/documents.py`), `apps/skill_runner/`, `apps/android/`, `apps/web/` (UI is a separate section), `migrations/versions/0001` to `0039`, `openapi.yaml` (regenerated by the lead), `render.yaml`, CI workflows, and every file under `docs/blueprint/` except this section's folder.

## Acceptance criteria

1. With `A30_SEARCH_PROVIDER=off` nothing changes: the research agent runs as today and the tool list is unchanged for other agents.
2. With a provider on, a research task returns `sources[]` with at least one URL per factual claim, and every `claims[].source_ns` points to a real `sources[].n`.
3. When two stubbed sources disagree on a number, `conflicts[]` names both.
4. `web_fetch` refuses: `file:`, `ftp:`, `http://127.0.0.1`, `http://10.0.0.1`, `http://169.254.169.254`, a hostname that resolves to a private address, and a redirect that lands on one.
5. Fetched text is treated as untrusted: it is wrapped by `_escape_untrusted` before synthesis, and a page containing prompt-injection text does not change the tool calls made (test with a fixture page).
6. Daily quota: the N+1th search returns `QUOTA_EXCEEDED` (429) with a user-readable message; counts are per tenant and reset by UTC day. Tenant A's count never affects tenant B (RLS test).
7. No API key appears in logs, audit metadata, task results or error bodies (`apps/api/app/log_redaction.py` and the `contains_secret` guard cover patterns; add a test).
8. Arabic and English questions both work; source titles are shown as fetched, answer text follows the user's language [UNVERIFIED which language rule the web UI applies; check `docs/AR_EN_PARITY.md`].
9. The gate passes and a live probe on the deployed service answers one real question with citations (a free-quota call; do not burn the quota in CI).

## Tests first

Write these failing tests before code, in this order:
- `tests/security/test_safe_fetch_ssrf.py`: table of blocked URLs from criterion 4, using a fake resolver so no network is used.
- `tests/unit/test_web_search_tool.py`: gateway rejects unknown fields, over-long query, secret-looking query; returns `requires`-nothing for a normal call; respects rate limit. Pattern: existing gateway tests (search `tests/unit` for `ProductionToolGateway`).
- `tests/unit/test_research_citations.py`: given stubbed search and fetch results, task result has `sources`, `claims`, `conflicts` in the shapes above.
- `tests/unit/test_research_quota.py` (and a Postgres RLS case if the Postgres CI lane is available: `docs/POSTGRES_CI.md`).
- A catalog test that `research` is the only agent whose `allowed_tools` contains `web_search` (pattern: `apps/worker/worker/catalog_validation.py` and `gateway_allowlist_review.py`).
All provider calls are mocked; no test may reach the internet.

## Risks

- Free quotas cap daily volume; scraping libraries break without notice; AGPL obligations apply if SearXNG is modified and offered as a service (`docs/POST_V1_PLAN.md`, M5 Risks). Quota figures for Brave and Tavily are [UNVERIFIED]; re-check at setup, as the plan does for Resend.
- SSRF is the largest technical risk because no safe fetch helper exists today (`docs/PENTEST_CHECKLIST.md`). DNS rebinding means checking the resolved IP at connect time, not only before it.
- Prompt injection through fetched pages. Mitigation is the existing untrusted-data wrapper plus a read-only tool set for `research`; do not add side-effect tools to this agent.
- Cost: each synthesis call counts against the tenant budget (`apps/api/app/services/budget.py`); a research task that fetches many pages must stay under `max_cost_usd=1.0` and 5 steps for the agent (`AGENT_CATALOG["research"]`).
- Personal data: queries may contain private text. Search queries leave the platform to a third party; show this in the privacy note (`docs/PRIVACY_NOTE_AR.md` is the lead's file) [UNVERIFIED that the note covers it today].
- Free-tier compute: no new always-on service in the first patch.

## How to deliver patches back

- Base: `git am` target is `origin/main` of `github.com/aliwakkaf103-collab/My-workspace`. This handoff was written against commit `b59ecd2394263b92c10b8473dd44b444c7ed998d`. Build on that commit or a newer `origin/main`; name the exact base SHA in the cover note of every patch. All paths below are relative to `01_Projects/A30_AI_Executive/Implementation/AI-Platform/` (called AI-Platform).
- Format: one or more patches made with `git format-patch --stdout <base>..HEAD > <section>.patch`. Each patch must apply with `git am --3way` on the named base with no conflicts. Do not send a pull request or push to `main`.
- Our gate decides. The reviewer applies the patch on a throwaway branch and runs the gate: tsc, vitest and pytest, with a docs-only change covered by `tests/unit/test_docs_b7.py` (source: `docs/BACKLOG_PROCESS.md` line 10, `CONTRIBUTING.md` line 20). `scripts/pre_push_gate.sh` exists in the repo; whether it is the exact gate command is [UNVERIFIED], ask the lead.
- Every patch includes tests. A patch without a test is not reviewed (same two sources).
- The builder never merges. Merge into `main` is done only by the lead after the gate passes and a live probe is done. A section is "done" only after both.
- If `origin/main` moves, rebase and resend against the new SHA. Do not resolve conflicts in files this section must not touch; report them instead.
- No secrets, tokens or personal data in a patch, in test fixtures or in the cover note.
- Shared contracts live in the sibling Front 2 documents. This section links to them by name and does not redefine them: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [data-models](../../03-contracts/data-models.md), [events-and-queue](../../03-contracts/events-and-queue.md), [env-names](../../03-contracts/env-names.md), [error-codes](../../03-contracts/error-codes.md). If a contract file disagrees with the code cited here, the code wins and the disagreement goes in the cover note.

## Conventions used in this document

- "Verified" means the claim cites a file in the repo at the base SHA above. `[UNVERIFIED]` means it was not confirmed against code or docs in this pass.
- "Existing" means already in the repo. "Proposed" means a design for the builder to confirm or change with the lead; it is not in the repo.
- Response envelope for every JSON route: `{"data": ..., "meta": {"request_id": str, "schema_version": "1.0"}}` (`apps/api/app/envelope.py`, `ok_response`). Errors raise `ApiError(status, code, message, details)` (`apps/api/app/deps.py`). Permission check is `require_perm("<resource>:<action>")` (`apps/api/app/deps.py`), with role-to-permission sets in `packages/policies/policies/__init__.py`.
