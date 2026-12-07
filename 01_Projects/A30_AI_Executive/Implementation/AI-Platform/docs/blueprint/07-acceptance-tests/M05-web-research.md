# Acceptance tests M05: web research with sources and citations

Source: `04-sections/M05-web-research/HANDOFF.md`, "Acceptance criteria" 1 to 9;
milestone text in `docs/POST_V1_PLAN.md`, section "M5 — Real research: web search
with sources and citations" (effort 4–7 days; the owner decision "SearXNG self-host
vs a free API quota" is still open). Written against origin/main `94e6466`.
Paths are relative to `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`.

A section counts as done only when every row is passed with evidence, after the
gate and a live probe. Evidence tags, one per row: `live` (deployed service),
`code-only` (unit test), `untested`. A row without a tag is not passed. Rows marked
`[owner]` need the owner's decision or account; if that is not available the row
stays `untested` and the report says so. Tests are read and listed here, not run —
no test result is claimed in this page. Never claim untested success.

Each run is reported as: section, base SHA, row number, result (`pass`, `fail`,
`untested`), evidence tag, one line of what was observed. A `fail` or `untested`
row blocks the section; it is not rounded up.

## What the checks cover

The research agent answers with fresh public web sources, citations and
contradiction notes instead of only tenant knowledge. There is no M05 screen of
its own (UI is a separate section; `apps/web/` is untouched by M05): the checked
surfaces are the gateway tools `web_search` and `web_fetch`
(`packages/providers/providers/tool_gateway.py`, `_register_defaults`), the
`research` agent entry (`apps/worker/worker/agents.py`, `AGENT_CATALOG["research"]`),
the task `result` JSON (`sources[]`, `web_search_note`) written by the worker
(`apps/worker/worker/main.py`), and the catalog route
`GET /api/v1/agents/catalog` (`apps/api/app/agents_api.py`, line 52).
The sibling tenant-citation shape is `GET /api/v1/knowledge/citations`
(`apps/api/app/knowledge_citations.py`); web citations are a sibling of that shape,
not a replacement.

## Checklist

| # | Check | Endpoint / screen | Expected result | Proof |
|---|---|---|---|---|
| 5.1 | Provider off changes nothing | Gateway tools; `GET /api/v1/agents/catalog` | With `A30_SEARCH_PROVIDER=off` (the default) the research agent runs as today: no web step is added to a research task, other agents' tool lists are unchanged, and a `web_search` call fails with a clear `SEARCH_UNAVAILABLE` error | code-only |
| 5.2 | Every factual claim cites a real source | Task `result` JSON (`sources[]`) | With a provider on, a research task result carries `sources[]` with at least one URL per factual claim, numbered from 1, each entry `{n, url, title, fetched_at, excerpt}` (excerpt at most 500 characters); every `claims[].source_ns` points to a real `sources[].n` | code-only |
| 5.3 | Disagreeing sources are named, not hidden | Task `result` JSON (`conflicts[]`); synthesis prompt | When two stubbed sources disagree on a number, the answer states both claims and names both sources in `conflicts[]` | code-only |
| 5.4 | `web_fetch` refuses unsafe targets | `web_fetch` gateway tool | Each of these is refused without any network use: `file:`, `ftp:`, `http://127.0.0.1`, `http://10.0.0.1`, `http://169.254.169.254`, a hostname that resolves to a private address, and a redirect that lands on a private address. Refusal surfaces as `FETCH_BLOCKED` | code-only |
| 5.5 | Fetched text stays untrusted data | Synthesis step in `apps/worker/worker/agents.py` | Fetched text is wrapped by `_escape_untrusted` before synthesis, and a fixture page containing prompt-injection text does not change the tool calls the agent makes | code-only |
| 5.6 | Daily quota is per tenant, per UTC day | Quota counter; task `result` (`web_search_note`) | The N+1th search returns `QUOTA_EXCEEDED` (429) with a user-readable message; counts are per tenant and reset by UTC day; tenant A's count never affects tenant B; when the quota is exhausted (or the provider is off) the task still answers from tenant knowledge and records `web_search_note` | code-only, db |
| 5.7 | No API key leaks anywhere | Logs, audit metadata, task results, error bodies | No API key appears in logs, audit metadata, task results or error bodies, including in provider-failure error text | code-only |
| 5.8 | Arabic and English questions both work | Research task answer | Arabic and English questions both return cited answers; source titles are shown as fetched; answer text follows the user's language [UNVERIFIED which language rule the web UI applies; check `docs/AR_EN_PARITY.md`] | code-only, live |
| 5.9 | Gate plus one live cited answer | Deployed service | The gate passes and a live probe on the deployed service answers one real question with citations (a free-quota call; do not burn the quota in CI) | live |
| 5.10 | Catalog and quota surface match the build | `GET /api/v1/agents/catalog`; `GET /api/v1/research/quota` (proposed) | The catalog lists `research` with `web_search` and `web_fetch` and no other agent with either tool. The quota route, if built, returns `{limit, used, resets_at}` with permission `task:read`, modelled on `GET /api/v1/skill-quota`; if it is not built, the row is reported as such, not passed | code-only |

## How each check is run

- **5.1** — Unit: `tests/unit/test_web_research_m5.py`, `TestGatewayTools.test_search_off_is_a_clear_error`
  and `test_off_by_default_and_without_key` (provider selection in
  `packages/providers/providers/search.py`, `get_provider` / `provider_name`:
  off unless `A30_SEARCH_PROVIDER` is `brave` or `tavily` with `A30_SEARCH_API_KEY`
  set). Also read `GET /api/v1/agents/catalog` output and confirm no agent other
  than `research` lists a web tool. The default-off rule matches how
  `A30_MONITORS_ENABLED` and `A30_SUPERVISOR_SCAN_ENABLED` default to off.
- **5.2** — Unit: `tests/unit/test_web_research_m5.py`, `TestRunWebSearch`,
  with stubbed search and fetch results (no test may reach the internet). Assert
  the task result has `sources[]` in the shape above and that every
  `claims[].source_ns` resolves. The worker writes `sources[]` into the task
  result (`apps/worker/worker/main.py`, `result_payload["sources"] = web_sources`).
  The web step is injected only for research tasks
  (`apps/worker/worker/web_research.py`, `wanted` / `run_web_search`).
- **5.3** — Unit: same file, `TestRunWebSearch`, with two stubbed sources that
  disagree on a number; assert `conflicts[]` names both. The synthesis prompt
  already carries the conflict instruction for `research`
  (`apps/worker/worker/agents.py`, `synthesize_with_agent`: "when two sources
  disagree say so, state both claims and name both sources"). See Review notes:
  the structured `claims[]` / `conflicts[]` fields were not confirmed in the
  worker result path at this base, so this row must verify the shape, not assume it.
- **5.4** — Unit: `tests/unit/test_web_research_m5.py`,
  `TestGatewayTools.test_fetch_blocks_private_and_non_http_targets_without_network`
  and `TestFetchIpFallback`, plus the existing
  `tests/unit/test_safe_fetch.py`. Use a fake resolver so no network is used.
  The fetch path is `apps/api/app/services/safe_fetch.py`, `fetch_text` /
  `assert_public_url`; the gateway converts `UnsafeUrlError` to `FETCH_BLOCKED`
  (`packages/providers/providers/tool_gateway.py`, `_web_fetch_handler`).
  `FETCH_BLOCKED` is a registered code in `packages/contracts/api-error-codes.json`.
  Background: `docs/PENTEST_CHECKLIST.md`, line 19, lists SSRF as a control.
- **5.5** — Unit: `tests/unit/test_web_research_m5.py`,
  `TestHtmlText.test_scripts_dropped_injection_text_stays_plain_data` and
  `TestRunWebSearch.test_sources_are_numbered_and_injected_pages_do_not_change_calls`.
  The wrapper is `_escape_untrusted` in `apps/worker/worker/agents.py`, applied to
  all step outputs inside `<untrusted_data>` in `synthesize_with_agent`. Reading
  the web also taints the task (`apps/worker/worker/web_research.py`,
  `mark_task_tainted`), so nothing derived from it can auto-approve above read-only.
- **5.6** — Unit: `tests/unit/test_web_research_m5.py`, `TestQuota`
  (`test_limit_per_tenant_and_utc_day`: tenant A at the limit, tenant B unaffected,
  next UTC day resets) and `TestRunWebSearch.test_quota_exhausted_raises_clear_error`
  (message starts with `QUOTA_EXCEEDED`). The counter is
  `apps/api/app/services/research_quota.py`, `consume`, over table `web_search_usage`
  (migration `0044_web_search_usage`, RLS forced with the standard
  `tenant_isolation` policy). RLS case in the Postgres lane if available
  (`docs/POSTGRES_CI.md`). `QUOTA_EXCEEDED` (429) is the code already used by the
  skill daily quota (`apps/api/app/skill_foundry_api.py`, `skill_quota_guard`).
  The N+1th search must not silently fall back to tenant knowledge without the
  `web_search_note` in the task result.
- **5.7** — Unit: `tests/unit/test_web_research_m5.py`,
  `TestProviders.test_error_text_never_contains_the_key`, plus the gateway
  secret guard: `contains_secret` (from `policies`, used in
  `packages/providers/providers/tool_gateway.py`) rejects secret-looking payloads,
  and `apps/api/app/log_redaction.py` covers log patterns. Check a failed
  provider call's error body and one task result by hand for the key.
- **5.8** — Unit first: a research task in Arabic and one in English against
  stubbed sources, asserting titles are shown as fetched and the answer follows
  the question language. Then live: the same two questions in the 5.9 probe.
  The language rule itself is [UNVERIFIED] in the handoff and stays so until
  `docs/AR_EN_PARITY.md` is checked; do not pass this row on the unit half alone.
- **5.9** — Live only, after the gate: the section's pytest files
  (`tests/unit/test_web_research_m5.py`, `tests/unit/test_safe_fetch.py`) and
  `tests/unit/test_docs_b7.py` for this docs page. Then one real question on the
  deployed service with a free-quota provider, recording the answer, its sources
  and the provider name — model name only, no key, no quota figures. One call
  only; do not burn the quota in CI. Note: `docs/RESEARCH_WEB.md` records the
  mirror as running with the worker off (`A30_WORKER_DISABLED=true`), so no
  research task executes there — the probe needs a deployment with the worker
  enabled, or the row stays `untested` and the report says so.
- **5.10** — Code-only: read `GET /api/v1/agents/catalog`
  (`apps/api/app/agents_api.py`, `_list_specialized_agents`) and assert `research`
  is the only agent whose `allowed_tools` contains `web_search`
  (`tests/unit/test_web_research_m5.py`,
  `TestGatewayTools.test_only_the_research_agent_gets_web_tools`; pattern:
  `apps/worker/worker/catalog_validation.py` and
  `apps/worker/worker/gateway_allowlist_review.py`). The quota route is proposed
  only: no route module exists at this base (`apps/api/app/research_quota.py`
  is absent; only the service `apps/api/app/services/research_quota.py` exists),
  so report it as not built unless the builder adds it.

## Cost and env guardrails the checks must respect

- The research agent ceiling is 5 steps, 1.0 USD, 45 s
  (`apps/worker/worker/agents.py`, `AGENT_CATALOG["research"]`); a research task
  that fetches many pages must stay under it. Each synthesis call counts against
  the tenant budget (`apps/api/app/services/budget.py`).
- Env names (names only, never values): existing `MODEL_PROVIDER`,
  `GEMINI_API_KEY`, `OPENAI_API_KEY`, `APP_ENV`; new `A30_SEARCH_PROVIDER`
  (values `off`, `brave`, `tavily`), `A30_SEARCH_API_KEY`,
  `A30_SEARCH_DAILY_LIMIT` (default 20), `A30_FETCH_MAX_BYTES`,
  `A30_FETCH_TIMEOUT_SECONDS`. Default is `off`. The names are registered in
  `docs/ENV_VARS_REFERENCE.md` (lines 231–235); they were not in
  `docs/blueprint/03-contracts/env-names.md` at this base — see Review notes.
- Proposed error codes: `FETCH_BLOCKED` and `QUOTA_EXCEEDED` are already in
  `packages/contracts/api-error-codes.json`; `SEARCH_UNAVAILABLE` (503, proposed
  in the handoff) is not in that file at this base — the gateway raises it as a
  `RuntimeError` string (`_web_search_handler`), so the row that needs it (5.1)
  checks the string, and adding the code to the shared list is the lead's call.
- Quota figures for Brave and Tavily are [UNVERIFIED]; re-check at setup, as the
  plan does for Resend. The owner decision (SearXNG self-host vs a free API
  quota) is still open (`docs/POST_V1_PLAN.md`, "Decisions that are the owner's").

## Review notes (2026-12-07)

- The same checks already appear in substance in
  `docs/blueprint/07-acceptance-tests/M01-M06.md` (M05 section: rows 5.1–5.8
  code-only, row 5.9 live). This page is the per-milestone split of that section,
  following the sibling per-milestone pages (M07–M12); it does not change the
  checks, it names the endpoint or screen, the expected result and the proof
  for each one.
- Base drift: the M05 handoff was written against `b59ecd2`, where no web tool
  existed. At this base (`94e6466`) most of M5 has already landed: the gateway
  registers `web_search` and `web_fetch`, the research allowlist already contains
  them, `packages/providers/providers/search.py` (Brave and Tavily behind one
  interface), `apps/worker/worker/web_research.py`, the quota service and
  migration `0044_web_search_usage`, and `docs/RESEARCH_WEB.md`, which records
  deployment on 2026-12-06 with the Tavily free tier on the mirror — but also
  records that a live search and fetch have NOT been probed there (worker off).
  This page checks the landed build against the handoff criteria; it does not
  re-argue the design.
- Test-file names from the handoff's "Tests first" list
  (`tests/security/test_safe_fetch_ssrf.py`, `tests/unit/test_web_search_tool.py`,
  `tests/unit/test_research_citations.py`, `tests/unit/test_research_quota.py`)
  do not exist at this base. The real coverage is
  `tests/unit/test_web_research_m5.py` (providers, gateway tools, HTML text,
  quota, run, fetch-IP fallback) plus `tests/unit/test_safe_fetch.py`. The rows
  above cite the files that exist.
- Two paths in the handoff differ from what landed: the safe fetch lives at
  `apps/api/app/services/safe_fetch.py`, not the proposed
  `packages/providers/providers/safe_fetch.py`; and `contains_secret` lives in
  `policies` (imported by the gateway), not in `apps/api/app/log_redaction.py`.
  The catalog route lives in `apps/api/app/agents_api.py`, not in
  `apps/api/app/main.py` (which is now a 444-line module registry).
- Open items for the checker, not claims in this page: (a) whether the task
  result carries structured `claims[]` and `conflicts[]` fields, or only
  `sources[]` plus the prompt-level conflict instruction — row 5.3 must verify
  the shape; (b) whether `GET /api/v1/tools` exists and lists both tools
  (`docs/RESEARCH_WEB.md` says it does; the route location was not confirmed
  at this base); (c) the `A30_SEARCH_*` names are missing from
  `docs/blueprint/03-contracts/env-names.md`; (d) the Arabic/English answer
  language rule is [UNVERIFIED]; (e) whether `docs/PRIVACY_NOTE_AR.md` covers
  that search queries leave the platform to a third party [UNVERIFIED in the
  handoff]; (f) the free-quota figures for Brave and Tavily [UNVERIFIED].
