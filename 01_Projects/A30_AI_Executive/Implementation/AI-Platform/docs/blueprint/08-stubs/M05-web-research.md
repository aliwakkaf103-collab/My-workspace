# Stubs M05: web research

Source: `04-sections/M05-web-research/HANDOFF.md`, "Tests first" and criteria 1 to 9. All provider calls are mocked; no test may reach the internet.

## Existing tests to keep green
Gateway tests found by searching `tests/unit` for `ProductionToolGateway`; the catalog checks in `apps/worker/worker/catalog_validation.py` and `gateway_allowlist_review.py`.

## New test stubs (in the handoff's order)
| File | Test names | Asserts | Fakes |
|---|---|---|---|
| `tests/security/test_safe_fetch_ssrf.py` | `test_blocked_urls` | Refused: `file:`, `ftp:`, `http://127.0.0.1`, `http://10.0.0.1`, `http://169.254.169.254`, a hostname that resolves to a private address, a redirect that lands on one. | Fake resolver, fake redirect chain. |
| `tests/unit/test_web_search_tool.py` | `test_unknown_field_rejected`, `test_overlong_query_rejected`, `test_secret_looking_query_rejected`, `test_normal_call_ok`, `test_rate_limit` | The gateway rules for the new tool. | Fake provider. |
| `tests/unit/test_research_citations.py` | `test_sources_claims_shape`, `test_source_ns_points_to_real_n`, `test_conflicts_name_both_sources`, `test_injection_page_changes_no_tool_call` | Result has `sources[]`, `claims[]`, `conflicts[]`; two stubbed sources disagreeing on a number are both named; a fixture page with injection text changes no tool call and is wrapped by `_escape_untrusted`. | Stubbed search and fetch. |
| `tests/unit/test_research_quota.py` | `test_nplus1_is_quota_exceeded_429`, `test_utc_day_reset`, `test_tenant_isolation` | N+1th search gives `QUOTA_EXCEEDED` (429); count resets by UTC day; tenant A never affects tenant B (add a Postgres RLS case if the lane in `docs/POSTGRES_CI.md` is available). | Injected clock. |
| catalog test | `test_only_research_has_web_search` | `research` is the only agent whose `allowed_tools` has `web_search`. | None. |
| flag test | `test_provider_off_changes_nothing` | With `A30_SEARCH_PROVIDER=off` the research agent and every other tool list are as today. | None. |
| redaction test | `test_no_api_key_in_logs_audit_results_errors` | No API key in logs, audit metadata, task results or error bodies (`contains_secret`). | Capturing logger. |

## Not stubbable
One real question answered with citations on the deployed service (a free-quota call, never in CI); the Arabic and English answer-language rule, marked unverified in the handoff (check `docs/AR_EN_PARITY.md`); the owner's choice between SearXNG and a free API quota.

## Not verified
The names of the existing gateway tests were not looked up for this page.
