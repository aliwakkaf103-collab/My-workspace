# Wave 9 candidates: wave 6-8 ops as one-line tickets

Split of the 35 remaining ops from `ops_plan.md` (W6 13 + W7 12 + W8 10). One line per ticket: id, op, name, size, prerequisite, file set. No dates. Build order is top to bottom; api+tests-only tickets come first so backend builders can start while web lanes free up.

Size convention: S = one module plus tests, fits the ~150-line op rule. M = a few files or one migration. L = cross-stack, new table plus UI, or heavy UI.

Wave-1-5 prerequisites already on main (checked 2026-12-05 @ 64bee449): S29 readyz heartbeat fields (main.py:479), tenant budget endpoints (main.py:4905), task_templates module (P05), share-summary endpoint (P02 backend), conv_search backend (W25 backend), /public/status route (P32 backend).

| # | Ticket | Size | Prereq | File set | Verified on PG (2026-12-05) | Live probe (PROBE_wave5_8 pass) |
| --- | --- | --- | --- | --- | --- | --- |
| T01 | S24 Verify document delete cascades chunks/embeddings, no orphans | S | none | apps/api, tests | PG-verified (test_document_delete_cascade_s24, 3) | PASS live |
| T02 | S27 Secrets-redaction test sweeping every logger call | S | none | apps/api, tests | PG-verified (test_logger_secrets_scan_s27, 2; no DB) | unit-only by design (no endpoint) |
| T03 | S33 Dead-letter read-only endpoint for failed tasks | S | none | apps/api, tests, openapi.yaml | PG-verified (test_wave7_dead_letter, 3) | PASS live (empty DLQ; populated row unproven) |
| T04 | S34 Graceful LLM-quota exhaustion: 503 + Retry-After + user-safe message | S | none | apps/api, tests | PG-verified (test_wave7_llm_quota, 4) | unit-only by design (quota exhaustion) |
| T05 | S30 Worker-heartbeat staleness alarm in admin/health | S | S29 (landed) | apps/api, tests | SQLite-only pass (test_stale_heartbeat_conditional: PRAGMA + FK-off fixture) | pending owner session |
| T06 | S26 Audit export endpoint (owner, CSV, capped) | M | none | apps/api, tests, openapi.yaml | PG-verified (test_audit_export_s26, 6) | PARTIAL (member 403 proven; owner CSV not run) |
| T07 | S25 Soft-delete retention sweep for conversations, 30-day purge with dry-run flag | M | T01 | apps/api, apps/worker, tests | PG-verified (test_conv_pin_retention_s25_w24, 6) | PARTIAL (member 403 proven; owner dry-run not run) |
| T08 | S31 Idempotency-Key support on task create | M | none | apps/api, tests | PG-verified (test_wave7_task_create_idempotency, 3) | unit-only by design |
| T09 | S32 Task retry with capped exponential backoff + max attempts | M | none | apps/api, apps/worker, tests | PG-verified (test_wave7_task_retry_backoff, 4) | unit-only by design |
| T10 | P19 Budget soft-warning notification at 80 percent | S | P18 counters (landed) | apps/api, tests | PG-verified (test_budget_warning_p19, 8) | unit-only for now (qa28 spend is 0; B14 probe needs an actual-cost record) |
| T11 | W23 Chat timestamps with Western digits, RTL-safe | S | none | apps/web | n/a (apps/web only) | PASS partial (EN only) |
| T12 | W26 Tasks screen: filter by status persisted in URL | S | none | apps/web | n/a (apps/web only) | PASS partial (URL set; reload restore unobserved) |
| T13 | P02 Conversation share-to-self email summary (wire UI to existing endpoint) | S | share-summary (landed) | apps/web | PG-verified (test_share_summary_p02, 6) | PASS live |
| T14 | W32 404 and error-boundary screens, localised | S | none | apps/web | n/a (apps/web only) | PASS live (EN only) |
| T15 | W33 Print/export stylesheet for audit log and memory export | S | none | apps/web | n/a (apps/web only) | PASS partial (print called; layout not judged) |
| T16 | P29 Quick-capture: one-field "remember this" from any screen | S | none | apps/web | n/a (apps/web only) | PASS live |
| T17 | P32 Public status page styled and localised | S | /public/status (landed) | apps/web | n/a (apps/web only) | PASS partial (styled EN; AR unchecked) |
| T18 | P16 Skill gallery: built-in read-only skills list (AR/EN) | M | none | apps/api, apps/web | not run in this sweep | PASS live |
| T19 | W24 Conversation rename + pin | M | none | apps/api (migration), apps/web | PG-verified (test_conv_pin_retention_s25_w24, 6) | PASS live |
| T20 | W25 Search UI over conversations with highlight | M | conv_search (landed) | apps/web | not run (backend conv_search; UI web-only) | PASS live |
| T21 | P17 Skill run history per skill | M | none | apps/api, apps/web | not run in this sweep | PASS live |
| T22 | P11 Memory import from Markdown (bounded, noise-filtered) | M | none | apps/api, apps/web | PG-verified (test_memory_import_p11, 7) | PASS live |
| T23 | P28 Onboarding checklist for a new account (4 steps, dismissible) | M | none | apps/web | not run in this sweep | PASS live (API; UI dismissal not run) |
| T24 | W27 Memory screen: bulk approve/reject | M | none | apps/api, apps/web | PG-verified (test_wave7_memory_bulk, 3; needs dev-embedding 1536 fix in this branch) | PASS live (API; bulk-bar UI steps in PROBE doc) |
| T25 | W28 Documents screen: upload progress + cancel | M | none | apps/web | n/a (apps/web only) | PASS live |
| T26 | W30 Table-to-card layout at 390px for admin tables | S | none | apps/web | n/a (apps/web only) | pending (needs admin QA account) |
| T27 | W29 Settings: language and theme persisted server-side | M | none | apps/api (prefs storage), apps/web | PG-verified (test_wave7_user_prefs, 5) | PASS live |
| T28 | P03 Daily digest (tasks done, approvals pending), in-app notification only | M | none | apps/api, apps/worker, apps/web | PG-verified (test_wave7_daily_digest + i18n + isolation, 6) | PASS live |
| T29 | P07 Task cancel with reason shown in timeline | M | none | apps/api, apps/web | PG-verified (test_task_collab_p06_p07, 8) | PASS live (timeline) |
| T30 | P21 Contacts: import CSV (bounded) | M | none | apps/api, apps/web | PG-verified (test_contacts_import_p21, 9) | PARTIAL (dry_run only) |
| T31 | P23 Documents: re-index button with status | M | none | apps/api, apps/web | not run in this sweep | PASS live |
| T32 | P14 Persona settings: tone slider stored per user (Levantine/MSA copy untouched) | M | none | apps/api, apps/web | PG-verified (test_wave7_user_prefs, 5) | PASS live |
| T33 | P06 Task comments (own tenant) | L | none | apps/api (new table), apps/web | PG-verified (test_wave7_task_comments 3 + test_task_collab_p06_p07 8) | PASS live |
| T34 | P24 Document Q&A citations shown with source chunk | L | none | apps/api, apps/web | not run in this sweep | PASS live |
| T35 | P30 Command palette (Ctrl/Cmd-K) for navigation | L | none | apps/web | n/a (apps/web only) | PASS live |

35 tickets, one per source op (W6: S24 S25 S26 S27 S30 W23 W24 W25 W26 P02 P11 P17 P19; W7: S31 S32 S33 S34 W27 W28 W29 W30 P03 P06 P07 P14; W8: W32 W33 P16 P21 P23 P24 P28 P29 P30 P32). P22 (documents tag+filter) is a wave-2 op, not in scope here.

Watch items for the lead: P14 (T32) sits next to persona copy, which the standing rules say not to touch; the slider stores a preference only. P31 keyboard-shortcut overlay and W31 page titles are in waves 1 and 5, not here.

## Postgres 16 verification sweep (2026-12-05, branch b7/pg-verify)

Method: local Postgres 16 (pgserver), full migration chain 0001-0039 applied (55 tables), each landed ticket's unit tests run with `DATABASE_URL` pointed at PG and tables truncated between files. Numbers in brackets are tests passed per file. "PG-verified" means the ticket's tests pass on BOTH SQLite and Postgres 16. Two files stay SQLite-only: `test_wave8_api.py` (verifies rows through a raw `sqlite3` connection) and `test_stale_heartbeat_conditional.py` (`PRAGMA foreign_keys = OFF` fixture). Cross-cutting guards also PG-verified: `test_wave678_authz_gaps` (7) and `test_wave678_query_guards` (4).

The sweep found 11 test files with SQLite-only fixtures (non-UUID ids in uuid columns, RLS tenant context missing, `randomblob`/`datetime('now')`, int-for-boolean, `%` literal in LIKE, native PG types in assertions) and one real app bug: the dev embedding provider defaulted to 64 dims, which fails against `vector(1536)` on PG (500 on POST /memory/items without embedding keys). All fixed on branch b7/pg-verify (commits 2a22bc64 tests, 2a4a7f62 provider); SQLite and PG both green after the fixes.

Live-probe column source: `docs/PROBE_wave5_8_2026-12-04.md` Parts 1-3b (lead's live run, qa28 member, prod API). "unit-only by design" ops count as built only by the ops-counting rule the lead sets; per the landed+live-probed rule they are landed but NOT live-probed.
