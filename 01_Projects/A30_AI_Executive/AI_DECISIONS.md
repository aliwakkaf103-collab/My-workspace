# A30 decision log — decision, why, what was rejected, dated

Running log. Newest at the bottom. One entry per decision: what, why, what was rejected and why. Never edit history; reverse a decision by adding a new entry. For the 27 user-confirmed product decisions (U-001..U-027) see `DECISIONS.md` — caution: those were recovered from a ChatGPT export and several were ChatGPT proposals Ali answered "yes" to; his chat messages remain the final authority where they differ.

## 2026-11-29 — Project recovery baseline
- **What:** Rebuilt the project in `My-workspace` from the migrated AI-Platform source; old repo deleted.
- **Why:** Single canonical workspace.
- **Rejected:** Rebuilding from the V5 ZIP or from scratch (docs: `IMPLEMENTATION_MIGRATION.md`).

## 2026-12-02 — Fix worker DB context loss after commit (PR #50, merged)
- **What:** `DBConnection` stores user/tenant context and re-applies it after `commit()`/`rollback()`.
- **Why:** `SET LOCAL ROLE` and `set_config(..., true)` are transaction-local; after the worker's first commit the task row became invisible and the outbox insert violated RLS. This made every live task hang `pending` forever (verified in production 02:28 and 07:11).
- **Rejected:** Reconnecting per operation (slow, complexity); session-level `SET` without `LOCAL` (leaks identity across pooled connections — a security regression).

## 2026-12-02 — Audit log stores non-UUID ids in metadata (PR #50, merged)
- **What:** `record_audit_event` moves non-UUID `resource_id` (e.g. tool names) to `metadata.resource_ref`, leaving the UUID column NULL.
- **Why:** Inserting `knowledge_search` into a UUID column aborted the PostgreSQL transaction mid-task.
- **Rejected:** Widening the column to TEXT (loses type safety for the 99% case); silently dropping the value (loses audit trail).

## 2026-12-02 — Gemini model catalog: 3.5-flash-lite + flash-lite-latest (PR #50, merged)
- **What:** Replaced `gemini-2.5-flash` (tier 2) and `gemini-2.5-pro` (tier 3) with `gemini-3.5-flash-lite` (tier 2) and `gemini-flash-lite-latest` (tier 1). OpenAI entries unchanged.
- **Why:** Google returns 404 for gemini-2.5-* on new API keys (verified live). Only lite models have free quota.
- **Rejected:** `gemini-pro-latest` (429, no free quota); `gemini-flash-latest` (429 after quota exhaustion); paid OpenAI (Ali cannot pay).
- **Open consequence:** no high-quality model tier on the free plan. Ali to decide if/when that matters.

## 2026-12-02 — Merge and change policy (standing)
- **What:** Every merge to `main` needs Ali's explicit OK. His existing material (env vars, old files, PR #8) is never modified or deleted. New work goes on branches.
- **Why:** His standing instruction, 2026-12-02 ~02:12.
- **Rejected:** Autonomous merges (his trust model: important things need his approval).

## 2026-12-02 — Three-file AI-first foundation (this file set)
- **What:** `AI_READ_FIRST.md` + `AI_STATE.md` + `AI_DECISIONS.md` + `AI_PERSONA.md` at the project root, written for AI before humans.
- **Why:** Ali's framing (2026-12-02): the brain needs a current-state file, a decisions log, and a persona file that any AI reads first. The existing doc set is human-oriented and partly describes aspiration as fact.
- **Rejected:** Rewriting the existing docs in place (violates "don't touch his existing things"); a single combined file (harder to keep current; state ages faster than persona).

## 2026-12-02 — BACKLOG: own WhatsApp number for the AI copy
- **What:** Ali wants the AI copy to have its own phone number to activate WhatsApp (fits the "own social accounts" north star).
- **Why:** His voice message 46932178, 2026-12-02.
- **Rejected for now:** free/virtual numbers (WhatsApp blocks them).
- **Open:** paid number (~few $/month, conflicts with cannot-pay) vs cheap Syrian SIM. Present options and costs at the social-accounts phase.
