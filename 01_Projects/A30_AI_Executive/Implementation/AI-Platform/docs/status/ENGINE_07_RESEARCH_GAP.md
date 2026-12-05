# Engine 07 research gap

Status date: 2026-12-05. Checked against the code at base commit 39aaf91,
in `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`. Design:
`01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`, section 3, engine 07.
Summary record: `docs/status/ENGINES_STATUS.md` (Partial).

## Design promise

MASTER_ARCHITECTURE.md section 3, engine 07, "Knowledge Research &
Intelligence": "Discover sources, retrieve, compare, verify, cite, detect
contradictions, and refresh stale knowledge."

## Status: Partial

Status words follow MASTER_PLAN_FULL_VERSION.md section 9 (built / built,
not live-tested / in progress / not built / held). "Built" below means code
present at 39aaf91; whether the routes are deployed and live-tested was not
verified in this task (no live API call was made).

| Design capability | Status | Evidence |
|---|---|---|
| Discover sources | not built | No module. Search covers only already-stored documents and memories; no web or external fetch in the files read |
| Retrieve | built | `hybrid_knowledge_search` in `apps/api/app/services/knowledge.py` (see below) |
| Compare | not built | No compare logic in the files read; the ranking score is relevance, not cross-source comparison |
| Verify | not built | No verify logic in the files read |
| Cite | built | `GET /api/v1/knowledge/citations` in `apps/api/app/knowledge_citations.py` (see below) |
| Detect contradictions | not built | No contradiction logic in the files read; no contradiction module in the tree at 39aaf91 |
| Refresh stale knowledge | not built | No refresh logic in the files read; expired memories are only skipped, never refreshed |

## What exists (read at 39aaf91)

- **Hybrid retrieval** — `hybrid_knowledge_search`
  (`apps/api/app/services/knowledge.py:75-184`): hybrid semantic (vector,
  1536-d embeddings) plus keyword search across indexed document chunks
  (`document_chunks`, joined to `documents` with `status = 'indexed'`) and
  active memories (`memory_items`, `status = 'active'`). Document scoring is
  0.65 vector plus 0.35 keyword, memory scoring 0.6 plus 0.4, with a minimum
  vector similarity of 0.15; results carry a 320-character snippet. Above
  2000 eligible rows on PostgreSQL it scores ANN candidates (pgvector HNSW,
  200 nearest) plus keyword matches instead of a full scan.
- **Search route** — `GET /api/v1/knowledge/search`
  (`apps/api/app/main.py:4877-4910`): query, project, document, category and
  limit (default 20, max 100), permission `memory:read`, returns the hybrid
  search items.
- **Memory recall for chat** — `recall_memories`
  (`apps/api/app/services/knowledge.py:186-252`): memory-only hybrid recall
  used to ground chat replies (`apps/api/app/main.py:3197`, limit 5), plus up
  to 2 document hits from `hybrid_knowledge_search` (limit 6). Only
  `status = 'active'` memories are eligible; expired memories are skipped
  (`knowledge.py:222`); pinned items are always included first.
- **Citations** — `GET /api/v1/knowledge/citations`
  (`apps/api/app/knowledge_citations.py:1-69`, `get_citations`): ranks
  document chunks with the same hybrid search, but returns the whole stored
  chunk (up to 2000 characters) with filename, page number, section title
  and chunk index, so the UI can show exactly what a passage came from.
  Retrieval only: no answer is generated. Chunk text is flagged
  `untrusted_content: True`. The route is registered through
  `apps/api/app/wave8_routes.py:8,15` (`register_knowledge_citations`) and
  wired from `apps/api/app/main.py:5212` (`register_wave8`).

## What does not exist

- **Source discovery.** No discovery module exists: the full tree listing at
  39aaf91 (1639 entries, not truncated) has no `research`, `discover` or
  `source`-discovery code file under `Implementation/AI-Platform/`, and
  `knowledge.py` contains no web or external fetch — it reads only the
  tenant's own stored documents and memories. The only "Research" file in
  the repo is `02_Knowledge/Prompt_Library/Research_Analyst.md`, a prompt
  template, not engine code.
- **Compare and verify.** No compare or verify logic exists in the files
  read: `knowledge.py` and `knowledge_citations.py` contain no matches for
  `compar`, `verify`, `conflict`, `agree` or `disagree`. A result's score
  measures relevance to the query, not agreement between sources.
- **Contradiction detection.** No contradiction logic exists in the files
  read (no matches for `contradict`), and no contradiction module appears
  in the tree listing at 39aaf91. Two stored items that disagree are never
  flagged.
- **Stale-knowledge refresh.** No refresh or revalidation logic exists in
  the files read. `recall_memories` only skips an expired memory
  (`knowledge.py:222`); nothing updates or re-checks it. The worker file
  `apps/worker/worker/stale_recovery.py` is stale-*agent* recovery (F04:
  stale running agents go degraded, then failed) — it is not knowledge
  refresh. `apps/api/app/services/memory_retention.py` (engine 06) was not
  read, so whether it refreshes anything is not verified here.

## What this gap means

- The engine today is retrieval over the owner's own stored documents and
  approved memories, with citations. It cannot find new sources, check a
  claim against a second source, flag two stored items that disagree, or
  refresh an out-of-date item.
- The missing verification step has no downstream consumer either: engine 24
  (Knowledge-to-Action & Decision Governance) has no code
  (`docs/status/ENGINES_STATUS.md`).

## Not verified

- The web UI files listed in the tree (`apps/web/src/screens/KnowledgeScreen.tsx`,
  `apps/web/src/screens/KnowledgeAndGovernanceScreens.tsx`,
  `apps/web/src/wave8/Citations.tsx`) were not read; their behaviour is not
  verified here.
- `apps/api/app/services/memory_retention.py` was not read.
- Live behaviour of `GET /api/v1/knowledge/search` and
  `GET /api/v1/knowledge/citations` was not probed; no live API call was
  made in this task.
- Absence of the missing capabilities rests on the tree filename listing at
  39aaf91 and the files read above, not on a full-text search of every file.

## Review notes (2026-12-05)

- New page (batch 10, task 356). Base commit 39aaf91; the file did not
  exist at that commit (raw.githubusercontent.com returned HTTP 404).
- Sources fetched at 39aaf91: `MASTER_ARCHITECTURE.md`,
  `docs/status/ENGINES_STATUS.md`, `apps/api/app/services/knowledge.py`,
  `apps/api/app/knowledge_citations.py`, `apps/api/app/wave8_routes.py`,
  `apps/api/app/main.py` (knowledge routes and chat grounding only), the
  GitHub tree listing (1639 entries), and
  `apps/worker/worker/stale_recovery.py` (header and `plan_recovery`
  signature, to confirm it is agent recovery, not knowledge refresh).
- One correction to the first draft of the "What exists" section: the
  citations route is not registered in `main.py` directly (no `citation`
  match in `main.py` at all); it is registered via
  `wave8_routes.py:8,15` and wired from `main.py:5212`. The page states
  the wired path, not the direct one.
- Open: whether the search and citations routes are deployed and live
  tested on Render is undecided — no live probe was run for this task.
  The owner or lead decides whether a live probe is wanted and when the
  four "not built" capabilities (discovery, compare/verify, contradiction
  detection, stale refresh) are scheduled.
