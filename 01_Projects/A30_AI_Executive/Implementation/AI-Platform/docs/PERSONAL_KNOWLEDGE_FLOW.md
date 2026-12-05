# Personal knowledge flow — how the owner's knowledge fills the empty DB

Status: design, 2026-12-02. Grounded in code that already exists and is deployed; each mechanism below names its implementation. Goal: the AI copy stops answering generically and starts answering like someone who knows the owner.

## What already exists (verified in code)

- **Memory items with an approval gate.** `POST /api/v1/memory/items` creates a `candidate` item, embeds it (`text-embedding-004` via the Gemini key — free tier), blocks secrets (`contains_secret`), and flags conflicts (same subject + category, different content → `conflict_with_id`). `POST /api/v1/memory/items/{id}/approve` promotes to `active`. Search: `GET /api/v1/memory/search`. (apps/api/app/main.py:1605-1741)
- **Documents with chunk embeddings.** `POST /api/v1/documents` registers a document; the worker chunks it and stores pgvector embeddings (`apps/worker/worker/documents.py`).
- **Hybrid retrieval.** `GET /api/v1/knowledge/search` and the worker's `knowledge_search` tool combine semantic + keyword search across documents and memory (`apps/api/app/services/knowledge.py`). This is the tool the worker already calls on every task — it returned 0 matches in production only because the DB is empty.

So no new pipeline is needed. The flow is: put knowledge in through the two existing doors, approve it, and every future task retrieves it automatically.

## The flow

```
sources                    ingestion                      gate              retrieval
--------                   ----------                     ----              ---------
the owner chats with A30    ->   POST /memory/items        ->   candidate    ->   knowledge_search
"teach A30" entries   ->   (subject, content,             (nothing active     in every task
His documents (PDF,        category, source)              without approval)
    notes, exports)   ->   POST /documents           ->   worker chunks
                           (worker embeds)                + embeds
```

Rules of the flow:
1. **Approval is the gate, per the owner's rule that important things need his OK.** Everything enters as `candidate`; the owner (or a rule he explicitly delegated) approves to `active`.
2. **Provenance always.** Every item records `source` (e.g. `chat`, `seed-persona-v1`, `document:<id>`) so the Memory Center can show where each fact came from (decision U-009, U-026).
3. **Conflicts surface, never silently overwrite.** The existing conflict flag handles "the owner said X, later said Y".
4. **Secrets never enter memory.** `contains_secret` already blocks them at the API.
5. **Tenant isolation is enforced by RLS** (`ai_app_user` role) — his knowledge never crosses accounts.

## Stage 2a — seed batch (proposed first fill)

Seed the persona facts from `../../../../AI_PERSONA.md` as memory items: identity, language, communication style, his seven rules, constraints (free tier, Syria). Method: call `POST /api/v1/memory/items` per fact with `source: "seed-persona-v1"`, then approve each — approval is the owner's gate, so the seed list is shown to him first (a candidate list he approves in one pass). Result: the very next task can retrieve "who the owner is" and answer in his style.

## Stage 2b — the teach loop

The natural ongoing source is conversation: when the owner tells A30 something worth keeping, A30 creates a candidate memory item and asks for a one-tap approve. This maps to the existing conversations + memory endpoints; the missing piece is the worker deciding "this is worth remembering" and the UI approve affordance. Keep it conservative: few, high-value candidates, never a stream of approval noise (decision U-012).

## Free-tier fit

- Embeddings: Gemini `text-embedding-004` on the existing free key — no new cost, no new vendor.
- Storage: pgvector on the existing Postgres — no new service.
- Retrieval: hybrid SQL + vector search already deployed — no vector DB to pay for.

## What to build next (smallest useful steps, in order)

1. Seed script: reads an approved YAML/JSON list, posts memory items, prints candidate IDs for approval (runs anywhere with API access; no new infra).
2. One approval pass by the owner over the seed list (his gate).
3. Worker teach-loop: detect "remember this" intent in a conversation message, create candidate, surface for approval.
4. Memory Center UI wiring so the owner can inspect/edit/delete (endpoints already exist).

## Review notes (2026-12-05)

Clarity pass against the live code and the current Memory screen wording, base main @ 68c3855. Docs only; no body text was rewritten — findings are listed here for the lead to apply. `apps/web/src/i18n/arCopy.test.ts` was read first; no Arabic wording was changed in this review (tanwin-then-alef ًا, never اً; `sfStep2` has no "(manifest)").

### Wording mismatches (Memory screen)

- "Memory Center" (used twice: "so the Memory Center can show where each fact came from"; "Memory Center UI wiring") does not match any live screen wording. Checked source: `apps/web/src/i18n/translations.ts` @ 68c3855 — no "Memory Center" string exists. The live names are `navMemory` "Long-term memory" / "الذاكرة طويلة الأمد" and `subMemoryTitle` "My memory" / "ذاكرتي". Suggested replacement, not applied here: "My memory screen".
- The "My memory" browser (`apps/web/src/subscriber/SubscriberMemoryBrowser.tsx` @ 68c3855) shows columns Subject / Type / Content / Status / Confidence and no source/provenance column, so "the Memory Center can show where each fact came from" is a goal, not current screen behaviour. Provenance exists server-side (`source` field on memory items, `apps/api/app/services/memory_provenance.py`).
- "teach A30" entries have no matching UI wording: no "teach" string exists in `translations.ts` @ 68c3855. The doc itself names the UI approve affordance as "the missing piece", so "teach A30" reads as a proposed label only.
- Status wording otherwise matches: the doc's `candidate` / `active` are the API statuses; the screen shows them as "Pending your approval" (`memoryPendingApproval`) / "Active" (`memoryActiveLabel`), with counts "pending review" (`memoryCandidatesCount`) / "active" (`memoryActiveCount`). Categories on screen are fact / preference / project_context / instruction / reference (`memoryCat*`), matching the doc's `category` field. No change needed.

### Claims checked against code (kept as written unless noted)

- Memory endpoints exist, but the doc's line citation is stale: `apps/api/app/main.py:1605-1741` at 68c3855 is admin invite endpoints, not memory. The memory endpoints are at `main.py:3823` (`GET /api/v1/memory/search`), `:3870` (`POST /api/v1/memory/items`), `:3989` (`POST /api/v1/memory/items/{id}/approve`). Source: `main.py` @ 68c3855.
- Approval gate confirmed: create inserts status `candidate` (`main.py:3912`); approve promotes to `active` / `rejected` (`:3989-4040`); `contains_secret` blocks at create (`:3876`); same-subject+category lookup against active items sets `conflict_with_id` (`:3895-3912`).
- "Worker calls `knowledge_search` on every task" holds for planned tasks: `build_execution_plan` (`apps/api/app/services/planner.py`) puts `knowledge_search` as step 1 (context check) and step 3 (verify) of every plan; the worker registers the tool per tenant (`apps/worker/worker/main.py:173-190`) and falls back to a `knowledge_search` step when a plan has no steps (`:349`).
- Hybrid retrieval confirmed: `hybrid_knowledge_search` in `apps/api/app/services/knowledge.py` ("Hybrid semantic (vector) + keyword search across documents and active memories"); `GET /api/v1/knowledge/search` at `main.py:4877`.
- Documents confirmed: `POST /api/v1/documents` at `main.py:4307`; the upload path calls `process_document_bytes` (`main.py:4825`); `apps/worker/worker/documents.py` chunks (800 chars / 150 overlap) and embeds.
- "His seven rules" confirmed: `AI_PERSONA.md` ("His rules", 7 numbered rules, including free-tier-only and "important things need his approval"). Decisions U-009 (automatic user-controlled memory), U-012 (continuous monitoring, no unnecessary notification noise) and U-026 (Persistent Knowledge Core, source-backed knowledge) confirmed in `AI_DECISIONS.md`.
- Seed batch confirmed: `scripts/seed_persona_memories.py` exists, posts with `source: "seed-persona-v1"`, items enter as candidates; `seeds/persona_seed.example.json` exists.
- Embedding model NOT confirmed as written: the doc says `text-embedding-004` via the Gemini key. Checked source `packages/providers/providers/embeddings.py` @ 68c3855: the Gemini provider default is `gemini-embedding-001` (OpenAI default `text-embedding-3-small`); `text-embedding-004` appears nowhere in that file or in `main.py`, and `render.yaml` sets `GEMINI_API_KEY` but no `EMBEDDING_MODEL` override. Left as written — confirm against the live Render env (`EMBEDDING_MODEL` may override the default) before changing.
- "Tenant isolation is enforced by RLS (`ai_app_user` role)" NOT confirmed as written: no `ai_app_user` / RLS reference was found in `main.py`, `knowledge.py`, or `migrations/versions/0004_p3_memory_and_knowledge.py`. Tenant isolation is enforced in code by `tenant_id` filters on the memory/knowledge queries. Left as written — confirm the RLS mechanism or reword to tenant-id scoping.
- "It returned 0 matches in production only because the DB is empty" is a production observation and is not verifiable from code; kept as written.

### Base-commit note

Live main has since advanced past 68c3855 (parent) to 7adcab44, but this file is identical at both commits, and `translations.ts` differs between them only in three unrelated English strings (`offlineRetry`, `socIncidentCorrelated`, `forecastAdvisory`) — no memory-related wording changed — so the findings above hold on live main too.
