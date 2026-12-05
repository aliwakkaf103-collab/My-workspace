# Wave 9 candidates: wave 6-8 ops as one-line tickets

Split of the 35 remaining ops from `ops_plan.md` (W6 13 + W7 12 + W8 10). One line per ticket: id, op, name, size, prerequisite, file set. No dates. Build order is top to bottom; api+tests-only tickets come first so backend builders can start while web lanes free up.

Size convention: S = one module plus tests, fits the ~150-line op rule. M = a few files or one migration. L = cross-stack, new table plus UI, or heavy UI.

Wave-1-5 prerequisites already on main (checked 2026-12-05 @ 64bee449): S29 readyz heartbeat fields (main.py:479), tenant budget endpoints (main.py:4905), task_templates module (P05), share-summary endpoint (P02 backend), conv_search backend (W25 backend), /public/status route (P32 backend).

| # | Ticket | Size | Prereq | File set |
| --- | --- | --- | --- | --- |
| T01 | S24 Verify document delete cascades chunks/embeddings, no orphans | S | none | apps/api, tests |
| T02 | S27 Secrets-redaction test sweeping every logger call | S | none | apps/api, tests |
| T03 | S33 Dead-letter read-only endpoint for failed tasks | S | none | apps/api, tests, openapi.yaml |
| T04 | S34 Graceful LLM-quota exhaustion: 503 + Retry-After + user-safe message | S | none | apps/api, tests |
| T05 | S30 Worker-heartbeat staleness alarm in admin/health | S | S29 (landed) | apps/api, tests |
| T06 | S26 Audit export endpoint (owner, CSV, capped) | M | none | apps/api, tests, openapi.yaml |
| T07 | S25 Soft-delete retention sweep for conversations, 30-day purge with dry-run flag | M | T01 | apps/api, apps/worker, tests |
| T08 | S31 Idempotency-Key support on task create | M | none | apps/api, tests |
| T09 | S32 Task retry with capped exponential backoff + max attempts | M | none | apps/api, apps/worker, tests |
| T10 | P19 Budget soft-warning notification at 80 percent | S | P18 counters (landed) | apps/api, tests |
| T11 | W23 Chat timestamps with Western digits, RTL-safe | S | none | apps/web |
| T12 | W26 Tasks screen: filter by status persisted in URL | S | none | apps/web |
| T13 | P02 Conversation share-to-self email summary (wire UI to existing endpoint) | S | share-summary (landed) | apps/web |
| T14 | W32 404 and error-boundary screens, localised | S | none | apps/web |
| T15 | W33 Print/export stylesheet for audit log and memory export | S | none | apps/web |
| T16 | P29 Quick-capture: one-field "remember this" from any screen | S | none | apps/web |
| T17 | P32 Public status page styled and localised | S | /public/status (landed) | apps/web |
| T18 | P16 Skill gallery: built-in read-only skills list (AR/EN) | M | none | apps/api, apps/web |
| T19 | W24 Conversation rename + pin | M | none | apps/api (migration), apps/web |
| T20 | W25 Search UI over conversations with highlight | M | conv_search (landed) | apps/web |
| T21 | P17 Skill run history per skill | M | none | apps/api, apps/web |
| T22 | P11 Memory import from Markdown (bounded, noise-filtered) | M | none | apps/api, apps/web |
| T23 | P28 Onboarding checklist for a new account (4 steps, dismissible) | M | none | apps/web |
| T24 | W27 Memory screen: bulk approve/reject | M | none | apps/api, apps/web |
| T25 | W28 Documents screen: upload progress + cancel | M | none | apps/web |
| T26 | W30 Table-to-card layout at 390px for admin tables | S | none | apps/web |
| T27 | W29 Settings: language and theme persisted server-side | M | none | apps/api (prefs storage), apps/web |
| T28 | P03 Daily digest (tasks done, approvals pending), in-app notification only | M | none | apps/api, apps/worker, apps/web |
| T29 | P07 Task cancel with reason shown in timeline | M | none | apps/api, apps/web |
| T30 | P21 Contacts: import CSV (bounded) | M | none | apps/api, apps/web |
| T31 | P23 Documents: re-index button with status | M | none | apps/api, apps/web |
| T32 | P14 Persona settings: tone slider stored per user (Levantine/MSA copy untouched) | M | none | apps/api, apps/web |
| T33 | P06 Task comments (own tenant) | L | none | apps/api (new table), apps/web |
| T34 | P24 Document Q&A citations shown with source chunk | L | none | apps/api, apps/web |
| T35 | P30 Command palette (Ctrl/Cmd-K) for navigation | L | none | apps/web |

35 tickets, one per source op (W6: S24 S25 S26 S27 S30 W23 W24 W25 W26 P02 P11 P17 P19; W7: S31 S32 S33 S34 W27 W28 W29 W30 P03 P06 P07 P14; W8: W32 W33 P16 P21 P23 P24 P28 P29 P30 P32). P22 (documents tag+filter) is a wave-2 op, not in scope here.

Watch items for the lead: P14 (T32) sits next to persona copy, which the standing rules say not to touch; the slider stores a preference only. P31 keyboard-shortcut overlay and W31 page titles are in waves 1 and 5, not here.
