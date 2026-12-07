# Ownership: M05 — Web research with sources and citations

Base `origin/main` `94e6466` (checked 2026-12-07). All paths are relative to
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/` (AI-Platform).

Source: the "Files it owns", "Files it must not touch" and "Data it owns"
headings of `docs/blueprint/04-sections/M05-web-research/HANDOFF.md` (written
against base `b59ecd2394263b92c10b8473dd44b444c7ed998d`), plus
`docs/POST_V1_PLAN.md`, section "M5 — Real research: web search with sources
and citations". If this page disagrees with the section HANDOFF, the HANDOFF
wins. Nothing was run; tests are read/listed, not run. Line numbers are not
used because they drift.

Scope in one line: the research agent answers with fresh public web sources,
citations and contradiction notes instead of only tenant knowledge
(`docs/POST_V1_PLAN.md`, M5 Outcome; effort 4–7 days).

## 1. Files it owns

### 1a. Already in the repo at base `94e6466` (verified in the tree)

These were proposed as new in the section HANDOFF but already exist at this
base — the milestone's core code has landed since the HANDOFF was written.
M05 remains their owner for follow-up fixes.

| File | What it is | Evidence at base |
|---|---|---|
| `packages/providers/providers/search.py` | Provider interface plus Brave and Tavily providers; `SearchProvider`, `BraveProvider`, `TavilyProvider`, `get_provider()`, `search_enabled()`, `safe_error()`; default `off` | File exists; `provider_name()` reads `A30_SEARCH_PROVIDER`, `daily_limit()` reads `A30_SEARCH_DAILY_LIMIT` (default 20) |
| `packages/providers/providers/tool_gateway.py` | Gateway registration of `web_search` and `web_fetch` | `_web_search_handler` (line ~113) and `_web_fetch_handler` (line ~125) exist; `_register_defaults()` registers both tools; `FORBIDDEN_TOOL_NAMES` includes `shell, bash, exec, eval, system, subprocess` |
| `apps/worker/worker/agents.py` | `research` agent entry | `AGENT_CATALOG["research"].allowed_tools` is `{"knowledge_search", "document_reader", "web_search", "web_fetch"}` (line ~37); `max_steps=5`, `max_cost_usd=1.0` |
| `apps/api/app/services/safe_fetch.py` | SSRF-safe page fetch (stdlib only) | File exists (629 lines); used by `_web_fetch_handler` via `from app.services.safe_fetch import UnsafeUrlError, fetch_text` |
| `tests/unit/test_safe_fetch.py` | Unit tests for the safe fetcher | File exists |
| `migrations/versions/0044_web_search_usage.py` | The milestone's migration (see §4) | File exists; `revision = "0044_web_search_usage"`, `down_revision = "0043_audit_hash_chain"` |
| `docs/RESEARCH_WEB.md` | Operator doc for the feature | File exists; states the feature is deployed 2026-12-06 with Tavily free tier on the mirror, and that a live search/fetch is NOT probed (mirror runs with the worker off) |

Note the location difference: the HANDOFF proposed the safe fetcher as
`packages/providers/providers/safe_fetch.py`. That path does NOT exist at base
`94e6466`; the fetcher that landed is `apps/api/app/services/safe_fetch.py`
(see "Review notes (2026-12-07)"). Do not create a second copy under
`packages/providers/` without a lead decision.

### 1b. Still proposed — not in the repo at base `94e6466` (verified missing)

| File | What it is |
|---|---|
| `apps/api/app/research_quota.py` | Quota route module, only if the `GET /api/v1/research/quota` route is built; modeled on `GET /api/v1/skill-quota` (`apps/api/app/skill_foundry_api.py`, `quota_state`) |
| `tests/unit/test_web_search_tool.py` | Gateway tests for `web_search` (unknown fields, over-long query, secret-looking query, rate limit) |
| `tests/unit/test_research_citations.py` | Stubbed search/fetch results produce `sources`, `claims`, `conflicts` in the task result |
| `tests/unit/test_research_quota.py` | Daily quota: N+1th search returns `QUOTA_EXCEEDED` (429); per-tenant, resets by UTC day |
| `tests/security/test_safe_fetch_ssrf.py` | Table of blocked URLs (criterion 4 of the HANDOFF acceptance criteria), fake resolver, no network |

## 2. Narrow edits only

- The tool registration in `packages/providers/providers/tool_gateway.py`
  (`_register_defaults`) — done at this base (see §1a); further edits stay
  inside the `web_search` / `web_fetch` registrations.
- The `research` entry's `allowed_tools` in `apps/worker/worker/agents.py` —
  done at this base (see §1a); no other agent's allowlist changes.
- One new migration file (see §4). No edits to existing migrations.

## 3. Files it must not touch

All verified to exist at base `94e6466` unless noted.

| File / area | Why |
|---|---|
| `apps/api/app/main.py` | Huge shared file; register new routes in a new module the way `apps/api/app/knowledge_citations.py` does. One registration line is the lead's. |
| `apps/api/app/deps.py`, `apps/api/app/envelope.py` | Shared envelope/auth; the lead's. |
| `packages/policies/policies/__init__.py` | Permission sets are the lead's. |
| `apps/api/app/services/knowledge.py` | Tenant knowledge search; changing it is out of scope. |
| `apps/worker/worker/documents.py` | Document pipeline; out of scope. |
| `apps/skill_runner/` | Separate app (1 file at base). |
| `apps/android/` | Separate app (53 files at base); UI/device work is not M05. |
| `apps/web/` | UI is a separate section (319 files at base). |
| `migrations/versions/0001` to `0039` | Historical migrations; never edited. (At this base the head is `0050_opportunity_sheets.py`; the `0001`–`0039` range is still frozen.) |
| `openapi.yaml` | Regenerated by the lead. |
| `render.yaml`, CI workflows | Deployment and CI are the lead's. |
| Every file under `docs/blueprint/` except this section's folder (`docs/blueprint/04-sections/M05-web-research/`) | Blueprint docs are owned per section; this ownership page itself lives in `docs/blueprint/09-ownership/`. |

## 4. Data it owns

- `web_search_usage(tenant_id UUID FK, day TEXT, count INTEGER, PRIMARY KEY (tenant_id, day))` — created by migration `0044_web_search_usage.py` at this base, with `ENABLE` and `FORCE ROW LEVEL SECURITY` and the standard `tenant_isolation` policy. One row per tenant and UTC day.
- Optional, not built at this base: `web_fetch_cache(tenant_id, url_hash, fetched_at, text)` with short expiry. Skip if the quota allows. No migration at base `94e6466` creates this table.
- It does not own: `tasks`, `documents`, `document_chunks`, `agent_definitions`. It writes only to its own tables and to the task `result` JSON through the normal worker path (proposed `sources[]`, `claims[]`, `conflicts[]` fields inside the existing task `result` JSON; no new route for that part).
- Next migration, if one is ever needed: confirm the head with `ls migrations/versions` on the base before writing it (head at base `94e6466` is `0050_opportunity_sheets.py`; the HANDOFF's "next free revision after `0039_perf_indexes.py`" is stale). Never two migrations with the same number; the lead assigns numbers.

## 5. Shared files: nobody owns them, the lead reviews

All four verified to exist at base `94e6466`. M05 must not edit any of them
directly. If M05 work needs a change in one, the builder delivers it as a
separate small patch for lead review, with the reason and the exact lines
stated in the cover note — never bundled silently inside an M05 patch.

| Shared file | Location at base | How M05 delivers a change to it |
|---|---|---|
| `apps/api/app/main.py` | `apps/api/app/main.py` | Only a one-line route registration, and only if the lead asks for it. New routes live in a new module (e.g. `apps/api/app/research_quota.py`); the registration line is the lead's. See also §3. |
| `apps/web/src/i18n/translations.ts` | `apps/web/src/i18n/translations.ts` | UI strings are a separate section (`apps/web/` is forbidden to M05, §3). If a research UI string is needed, send it as its own small patch naming the keys, for the lead / UI owner to apply. |
| `openapi.yaml` | `openapi.yaml` (AI-Platform root) | Regenerated by the lead. M05 never edits it; a new route (`GET /api/v1/research/quota`, if built) is picked up by regeneration. |
| `apps/web/src/styles/global.css` | `apps/web/src/styles/global.css` | Web styling is a separate section. M05 sends any needed style change as its own small patch for the lead / UI owner, never inside a research patch. |

General rule for shared files: one file per patch, small, named in the cover
note, applied only after the lead reviews it. If a shared-file change
conflicts with another milestone's patch, report the conflict; do not resolve
it inside an M05 patch.

## 6. Overlaps with other milestones

From `docs/blueprint/09-ownership/README.md` §3, restated for M05:

1. `apps/worker/worker/agents.py`: M05 may edit only the `research` entry's
   `allowed_tools`; M07 owns the file. M05 sends that one-line change as its
   own commit so the lead can apply it before M07 starts. (At base `94e6466`
   the change is already in: `allowed_tools` includes `web_search` and
   `web_fetch`.)
2. `packages/providers/providers/tool_gateway.py`: M05 may edit
   `_register_defaults`; M06 and M07 must not touch it. M05 is the only
   writer in this group. (At base `94e6466` both tools are already
   registered there.)
3. `packages/policies/policies/__init__.py`: permission sets belong to the
   lead (M05 forbidden). Proposed new error codes (`FETCH_BLOCKED`,
   `SEARCH_UNAVAILABLE`) go to the shared list through the lead; check
   `packages/contracts/api-error-codes.json` before adding. Existing codes to
   reuse: `QUOTA_EXCEEDED` (429), `VALIDATION_ERROR`, `POLICY_DENIED`,
   `SERVICE_UNAVAILABLE`.

## 7. Env names (names only)

Existing and read by this feature: `MODEL_PROVIDER`, `GEMINI_API_KEY`,
`OPENAI_API_KEY`, `APP_ENV` (`packages/providers/providers/router.py`,
`apps/worker/worker/main.py`). Proposed new (names only, never commit values):
`A30_SEARCH_PROVIDER` (values such as `off`, `brave`, `tavily`),
`A30_SEARCH_API_KEY`, `A30_SEARCH_DAILY_LIMIT`, `A30_FETCH_MAX_BYTES`,
`A30_FETCH_TIMEOUT_SECONDS`. Default must be `off`, matching how
`A30_MONITORS_ENABLED` and `A30_SUPERVISOR_SCAN_ENABLED` default to off
(`apps/worker/worker/main.py`). Register names in
`docs/blueprint/03-contracts/env-names.md` and in
`docs/ENV_VARS_REFERENCE.md` (the lead owns that file).

## 8. Rule when a file is not on this page

If a builder needs a file that no section lists, they stop and ask the lead
through the parent. They do not edit it and note it afterwards.

## 9. Review notes (2026-12-07)

- The same ownership is already covered in substance in
  `docs/blueprint/09-ownership/README.md` §1 (the M05 row of the "Who owns
  what" table), §2 (shared files) and §3 (overlaps). This page is the
  per-milestone detail for M05; the section HANDOFF
  (`docs/blueprint/04-sections/M05-web-research/HANDOFF.md`) stays the
  source. If this page and the README disagree, the HANDOFF wins and the
  disagreement goes to the lead.
- The README was built at base `2b65507a` from the six section files; this
  page was verified against base `94e6466`. Two README statements are stale
  at this base: "head at this base is `0039_perf_indexes`" (§2 — the head is
  now `0050_opportunity_sheets.py`) and the M05 row's "new" files, several of
  which already exist (see §1a).
- Discrepancies found while verifying at base `94e6466` (all checked against
  the repo tree via the GitHub API and targeted raw fetches; nothing was run):
  1. `packages/providers/providers/search.py` exists (116 lines; Brave and
     Tavily providers, `get_provider()`, `safe_error()`). The HANDOFF listed
     it as proposed-new.
  2. `web_search` and `web_fetch` are already registered in
     `packages/providers/providers/tool_gateway.py`
     (`_web_search_handler`, `_web_fetch_handler`, `_register_defaults`),
     and `research` already lists both tools in
     `apps/worker/worker/agents.py` (`AGENT_CATALOG["research"]`).
  3. Migration `0044_web_search_usage.py` already creates the
     `web_search_usage` table with forced RLS and the `tenant_isolation`
     policy. The HANDOFF's "next free revision after `0039`" is stale.
  4. The safe fetcher landed at `apps/api/app/services/safe_fetch.py`,
     not at the HANDOFF-proposed `packages/providers/providers/safe_fetch.py`
     (that path does not exist at base). `docs/RESEARCH_WEB.md` also exists
     and records deployment 2026-12-06 with Tavily on the mirror, with a
     live search/fetch NOT probed (worker off on the mirror).
  5. Still missing at base: `apps/api/app/research_quota.py`,
     `tests/unit/test_web_search_tool.py`,
     `tests/unit/test_research_citations.py`,
     `tests/unit/test_research_quota.py`,
     `tests/security/test_safe_fetch_ssrf.py`.
  6. Two function names the HANDOFF cites in `apps/worker/worker/agents.py`
     — `synthesize_with_agent` and `_escape_untrusted` — were NOT found by
     grep of that file at base `94e6466`; they may have moved or been
     renamed since the HANDOFF's base. Not re-verified; do not cite them as
     current without checking.
  7. The owner decision "SearXNG self-host vs a free API quota" is still
     open (`docs/POST_V1_PLAN.md`, M5; HANDOFF Risks). The code at base
     selects Brave or Tavily by `A30_SEARCH_PROVIDER`; SearXNG is not wired.
- Tests are read/listed, not run — no test result is claimed here. No live
  probe is claimed: the feature's own doc (`docs/RESEARCH_WEB.md`) says a
  live search and fetch are NOT probed.
