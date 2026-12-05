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
