# Personal knowledge flow — how the owner's knowledge fills the empty DB

Status: design, 2026-12-02. Grounded in code that already exists and is deployed; each mechanism below names its implementation. Goal: the AI copy stops answering generically and starts answering like someone who knows the owner.

## What already exists (verified in code)

- **Memory items with an approval gate.** `POST /api/v1/memory/items` creates a `candidate` item, embeds it (`gemini-embedding-001` via the Gemini key — free tier), blocks secrets (`contains_secret`), and flags conflicts (same subject + category, different content → `conflict_with_id`). `POST /api/v1/memory/items/{id}/approve` promotes to `active`. Search: `GET /api/v1/memory/search`. (apps/api/app/main.py:3823 search, :3870 create, :3989 approve)
- **Documents with chunk embeddings.** `POST /api/v1/documents` registers document metadata only (status `pending`); chunking and pgvector embeddings happen on upload — `POST /api/v1/documents/upload` calls `process_document_bytes` (`apps/worker/worker/documents.py`, run in the API process, not the worker).
- **Hybrid retrieval.** `GET /api/v1/knowledge/search` and the worker's `knowledge_search` tool combine semantic + keyword search across documents and memory (`apps/api/app/services/knowledge.py`). This is the tool the worker already calls on every task — it returned 0 matches in production only because the DB is empty.

So no new pipeline is needed. The flow is: put knowledge in through the two existing doors, approve it, and every future task retrieves it automatically.

## The flow

```
sources                    ingestion                      gate              retrieval
--------                   ----------                     ----              ---------
the owner chats with A30    ->   POST /memory/items        ->   candidate *    ->   knowledge_search
"teach A30" entries   ->   (subject, content,             (* clear facts may    in every task
His documents (PDF,        category, source)              auto-activate;
    notes, exports)   ->   POST /documents/upload      ->   see Rule 1)      + embeds
                           (API embeds + chunks)
```

Rules of the flow:
1. **Approval is the gate, per the owner's rule that important things need his OK — but the gate is now automatic, not manual.** Every creation path runs auto-curation (on by default): `POST /api/v1/memory/items`, chat extraction, and the `POST /api/v1/memory/auto-curate` batch endpoint. A clear, conflict-free, non-sensitive fact at or above the confidence floor is promoted to `active` immediately, without owner approval — per Ali's Dec 2, 2026 directive replacing the manual queue with automatic filtering. Only genuine conflicts, sensitive items, and low-confidence extractions stay in the owner's approval queue. The owner can still override any automatic decision through the approve/reject/delete endpoints.
2. **Provenance always.** Every item records `source` (e.g. `chat`, `seed-persona-v1`, `document:<id>`) so the My memory screen can show where each fact came from (decision U-009, U-026).
3. **Conflicts surface, never silently overwrite.** The existing conflict flag handles "the owner said X, later said Y".
4. **Secrets never enter memory.** `contains_secret` already blocks them at the API.
5. **Tenant isolation is enforced by `tenant_id` filters on every memory/knowledge query** — his knowledge never crosses accounts. (RLS also protects some tables, e.g. `refresh_tokens`; the `ai_app_user` role name itself was not found in code — see Review notes.)

## Stage 2a — seed batch (proposed first fill)

Seed the persona facts from `../../../../AI_PERSONA.md` as memory items: identity, language, communication style, his seven rules, constraints (free tier, Syria). Method: call `POST /api/v1/memory/items` per fact with `source: "seed-persona-v1"`, then approve each — the seed list is shown to him first (a candidate list he approves in one pass). Note: seed items post with confidence 0.8–1.0, so with auto-curation on (the default) clear facts may go `active` before his pass; keep his gate by disabling auto-curation for the seed run or by reviewing the list before running it. Result: the very next task can retrieve "who the owner is" and answer in his style.

## Stage 2b — the teach loop

The natural ongoing source is conversation: when the owner tells A30 something worth keeping, A30 creates a candidate memory item and asks for a one-tap approve. This maps to the existing conversations + memory endpoints; server-side extraction already exists (the chat reply path extracts durable facts into candidates, source `chat-extraction`). The missing piece is the UI approve affordance — the My memory screen lists candidates but has no approve control. Keep it conservative: few, high-value candidates, never a stream of approval noise (decision U-012).

## Free-tier fit

- Embeddings: Gemini `gemini-embedding-001` (the default; `EMBEDDING_MODEL` can override) on the existing free key — no new cost, no new vendor.
- Storage: pgvector on the existing Postgres — no new service.
- Retrieval: hybrid SQL + vector search already deployed — no vector DB to pay for.

## What to build next (smallest useful steps, in order)

1. Seed script: reads an approved YAML/JSON list, posts memory items, prints candidate IDs for approval (runs anywhere with API access; no new infra).
2. One approval pass by the owner over the seed list (his gate).
3. Worker teach-loop: detect "remember this" intent in a conversation message, create candidate, surface for approval.
4. My memory screen wiring so the owner can inspect/edit/delete (inspect/edit/delete endpoints already exist; the approve endpoint exists too but the screen has no approve control yet).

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

### Second pass (2026-12-05, base main @ 3211453d)

Second pass against live main @ `3211453d` (HEAD from `git ls-remote`; file fetched from `raw.githubusercontent.com/.../main/...`). The first-pass findings above still hold at this HEAD; the body text was corrected where the code contradicts it (see "Fixed in the body"). No Arabic wording was changed (tanwin-then-alef ًا, never اً; `sfStep2` has no "(manifest)").

#### Fixed in the body (wrong statements corrected)

- **Approval gate — auto-curation, not manual approval, is the gate.** The doc said everything enters as `candidate` and nothing goes `active` without the owner's approval. Wrong on all three creation paths: `create_memory_item` calls `_apply_auto_curation` (`apps/api/app/main.py:3945`); chat extraction calls it too (`:3487`); and `POST /api/v1/memory/auto-curate` re-runs it over pending candidates (`:3980`). Auto-curation is on by default — `auto_curate_enabled()` defaults `A30_MEMORY_AUTOCURATE` to `"true"` (`apps/api/app/services/memory_curation.py:32-33`; `render.yaml` sets no override) — and `decide_candidate` (`:74`) promotes a clear, conflict-free, non-sensitive fact at or above the confidence floor (default 0.65, `:36-40`) to `active` immediately. This follows Ali's Dec 2, 2026 directive in the module docstring: "replace the manual approve/reject queue with automatic intelligent filtering". Rule 1, the flow diagram, and Stage 2a were reworded accordingly. Note: `_extract_memory_candidates`' own docstring (`main.py:3374-3383`, "nothing becomes active without his approval") is itself contradicted by the `_apply_auto_curation` call at `:3487` — the docstring is stale, the code governs.
- **Embedding model — `text-embedding-004` is wrong.** `packages/providers/providers/embeddings.py:93`: the Gemini provider default is `gemini-embedding-001` (OpenAI default `text-embedding-3-small`, `:67`); `text-embedding-004` appears nowhere in the repo. Resolves the first-pass open item in part: `render.yaml` sets `MODEL_PROVIDER=gemini` (`:58`) and `GEMINI_API_KEY` (`:60`) but no `EMBEDDING_PROVIDER`/`EMBEDDING_MODEL` — `get_embedding_provider()` (`embeddings.py:176-197`) falls back to `MODEL_PROVIDER`, so the effective model on Render is `gemini-embedding-001` unless `EMBEDDING_MODEL` is set in the Render dashboard (not visible in the repo). Body now says `gemini-embedding-001` (two occurrences).
- **Documents — register does not chunk.** `POST /api/v1/documents` (`main.py:4307`) only inserts metadata with status `pending` and returns; no chunking, no embedding, no queue event. Chunking + pgvector embeddings happen on upload: `POST /api/v1/documents/upload` (`:4764`) calls `process_document_bytes` (`:4825`), which chunks (800 chars / 150 overlap) and inserts into `document_chunks` (`apps/worker/worker/documents.py:238-281, :273-358`). The chunking code lives in the worker package but runs in the API process; no document-processing job was found in `apps/worker/worker/main.py`. Body reworded to the upload path.
- **Teach loop — extraction already exists server-side.** The doc called "the worker deciding 'this is worth remembering'" the missing piece. It exists: the chat reply path calls `_extract_memory_candidates` (`main.py:3806`; def `:3374`), which inserts candidates with source `chat-extraction` at fixed confidence 0.7 (`:3468-3470`). What is genuinely missing is the UI approve affordance: `SubscriberMemoryBrowser.tsx` @ 3211453d has no approve control (columns remain Subject / Type / Content / Status / Confidence, no source column). Body reworded; Stage 2b now names the UI affordance as the missing piece.
- **Stale line citation fixed.** `apps/api/app/main.py:1605-1741` is invite/admin code at 3211453d (invite-code listing), not memory. Body now cites `main.py:3823` (search), `:3870` (create), `:3989` (approve) — unchanged since the first pass.
- **"Memory Center" renamed to "My memory screen" (2 occurrences).** Re-checked `apps/web/src/i18n/translations.ts` @ 3211453d: still no "Memory Center" string and no "teach" string; live names remain `navMemory` "Long-term memory" / "الذاكرة طويلة الأمد" (`:399`) and `subMemoryTitle` "My memory" / "ذاكرتي" (`:247`).
- **RLS claim softened.** Still no `ai_app_user` role in `main.py`, `knowledge.py`, or `migrations/versions/0004_p3_memory_and_knowledge.py` @ 3211453d. Nuance added since the first pass: RLS does exist in the codebase — `refresh_tokens` is "protected by FORCE RLS" (`main.py:1195`) and tenant tables are described as "RLS-scoped" (`:1693`) — but the `ai_app_user` role name is still unverified, so the body now states the verified mechanism (`tenant_id` filters on every memory/knowledge query, e.g. `main.py:3897-3902`) and notes the RLS role as unverified.
- **Seed gate qualified.** Seed items post with confidence 0.8–1.0 (`scripts/seed_persona_memories.py:69`; `seeds/persona_seed.example.json` uses 1.0/0.9), i.e. above the 0.65 auto-curation floor, so with auto-curation on they may go `active` before the owner's one-pass approval; the script's `--approve` flag (`:38, :79-82`) is the explicit gate. Body notes this.
- **Corroboration:** the UI itself tells users the system auto-judges memories — `memorySaveRejected` (`translations.ts:52, :1036`): "Not saved: the system judged it too trivial to keep."

#### Re-verified at 3211453d (kept as written)

- Memory endpoints: `GET /api/v1/memory/search` `:3823`, `POST /api/v1/memory/items` `:3870`, `POST /api/v1/memory/items/{id}/approve` `:3989`; `contains_secret` blocks at create (`:3876`); identical-content duplicate returns the active item, different content sets `conflict_with_id` (`:3904-3916`); insert status is `'candidate'` (`:3913`).
- `knowledge_search` on every plan: `build_execution_plan` (`apps/api/app/services/planner.py`) puts it as step 1 (context check, `:138`) and step 3 (verify, `:160`); the worker registers the handler per tenant (`apps/worker/worker/main.py:173-190`) and falls back to a `knowledge_search` step when a plan has no steps (`:349`).
- Hybrid retrieval: `hybrid_knowledge_search` (`apps/api/app/services/knowledge.py:75`, docstring "Hybrid semantic (vector) + keyword search across documents and active memories") queries both `document_chunks` and `memory_items`; `GET /api/v1/knowledge/search` at `main.py:4877`.
- Seed batch: `scripts/seed_persona_memories.py` posts with `source: "seed-persona-v1"`; `seeds/persona_seed.example.json` exists.
- "His seven rules" confirmed: `AI_PERSONA.md` ("His rules", 7 numbered rules; rule 3 is "important things need his approval"). Decisions U-009, U-012, U-026 confirmed in `AI_DECISIONS.md`.
- Provenance exists server-side (`source` field; `apps/api/app/services/memory_provenance.py`) but no caller of `describe_provenance` was found in `apps/api/app/main.py` or `apps/worker/worker/main.py` — the screen still cannot show it, as the first pass noted.

#### Still open / not verifiable from code

- "It returned 0 matches in production only because the DB is empty" — a production observation, not verifiable from code; kept as written.
- `EMBEDDING_MODEL` override in the Render dashboard (not in the repo) could still change the live embedding model from the `gemini-embedding-001` default.
- The `ai_app_user` RLS role name remains unverified (see above).

### Fourth pass (2026-12-05, base main @ 51f45025)

Structure and terms only. No body text changed; no facts or numbers changed. Checked against `GLOSSARY_AR_EN.md` and `apps/web/src/i18n/translations.ts` @ 51f45025, plus `apps/web/src/i18n/arCopy.test.ts` (tanwin-then-alef ًا, never اً; `sfStep2` has no "(manifest)").

#### Checked — no mechanical fix needed

- Headings: 15 headings, all unique; no duplicates, no contradictory headings.
- Tables: the file contains no markdown tables (no `|` lines), so no broken tables. The flow diagram is ASCII art in a code block, not a table.
- Terms vs glossary / live labels: body "My memory screen" matches `subMemoryTitle` "My memory" / "ذاكرتي" (`translations.ts:1235` en, `:247` ar); `candidate` matches glossary "Candidate (pending review)" بانتظار المراجعة and `memoryCandidatesCount` "بانتظار المراجعة" (`:109`); "approval gate" matches glossary "Gate" البوابة; "Memory Center" no longer appears in the body (only quoted in the first-pass notes as the old wording) and no "Memory Center" string exists in `translations.ts` @ 51f45025.
- Arabic orthography: the only اً in the file is inside the rule statement itself ("never اً", lines 55/83) — intentional, not a violation. No Arabic wording in the body.
- File and glossary verified identical to base HEAD 51f45025.

#### Judgement calls (lead to decide; not changed)

- "Stage 2a" / "Stage 2b" have no "Stage 1" heading — "The flow" is the implicit stage 1. Renaming "The flow" to "Stage 1 — the flow" would align the numbering but is a structural/wording decision; left as is.
- "teach A30" (flow diagram) and "the teach loop" (Stage 2b heading, "What to build next" step 3): still no "teach" string in `translations.ts` @ 51f45025 and no "teach" term in the glossary — the first-pass note stands (proposed label only). The glossary's nearest term is "Remember button" تذكّر; whether "teach" should become a glossary term or be replaced is a lead decision.
- Quote-casing drift in the first/second-pass notes: they quote the nav label as "Long-term memory", but the live English string is "Long-Term Memory" (`translations.ts:1387` @ 51f45025; Arabic "الذاكرة طويلة الأمد" `:399` is as quoted). Historical notes only; body unaffected.
- Do-not-fix items (per lead 2026-12-05 11:38 note): none of P9 vs P9.1, the ten vs 50-domain matrix, the traceability path prefix, root README items 1-7, or endpoint-count drift appear in this file — nothing to leave untouched.
