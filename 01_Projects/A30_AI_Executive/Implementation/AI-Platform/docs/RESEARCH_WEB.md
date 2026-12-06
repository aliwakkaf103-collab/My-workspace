# Web research (M5)

The research agent can search the web and read pages. Off by default.

- Enable: `A30_SEARCH_PROVIDER=brave|tavily`, `A30_SEARCH_API_KEY=<free-tier key>`. Daily cap per tenant: `A30_SEARCH_DAILY_LIMIT` (default 20, UTC day, table `web_search_usage`, migration 0044).
- Flow: a `research` task gets a `web_search` step, then `web_fetch` of the top 3 results. Fetches go through the SSRF-safe fetcher (private, loopback, link-local and non-http targets are blocked).
- Fetched text is untrusted data. Reading it taints the task (`policies.taint`), so nothing derived from it can auto-approve above read-only.
- Result carries `sources[]` = `{n, url, title, fetched_at, excerpt<=500}`. The synthesis prompt asks for `[n]` citations and for conflicts to be named. That part is prompt-level, not deterministic.
- Quota exhausted or provider off: the task still answers from tenant knowledge and records `web_search_note`.
- Keys never appear in errors or logs (`safe_error`).
- Status: built and unit-tested with stubs. Live search NOT probed until a key is set.
