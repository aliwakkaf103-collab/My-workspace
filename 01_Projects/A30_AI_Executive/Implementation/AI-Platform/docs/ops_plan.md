# A30: 100 operations, 3 areas, 8 waves (all free-tier, no new paid service)

Rule for every op: one small change (max ~150 lines + test), one owner, touches a named file set. Done = (G) gated: tsc + vitest + pytest green at the merge commit, (L) live-probed on the deployed build with a disposable account, (M) one row in MATRIX.md with probe evidence. Only G+L+M counts. If an op has no live-reachable surface, the builder says so before starting and I decide; it is reported in a separate "local-only" count, never in the verified count.

## AREA 1: Security / backend (S01-S34)
Auth and sessions
S01 Login throttle per email (not just per IP), 429 + Retry-After
S02 Email-code request cooldown per address
S03 Password policy: reject top-common and email-containing passwords
S04 Password change endpoint revokes all other refresh families
S05 Session list endpoint (device, created, last used) for the current user
S06 Revoke one session by id (own sessions only)
S07 Logout-all endpoint
S08 Access-token ver bump on role change (instant revocation)
S09 CSRF check on every cookie-authenticated mutating route (inventory + test)
S10 Security headers audit on API (nosniff, frame, referrer, HSTS) with a probe test
Tiers (ADR-0002, safe parts only)
S11 A01 access_tier column + migration (default chat_user, existing owner = super_admin)
S12 A02 tier in session claims and /me
S13 A03 tier guard dependency for super-admin routes
S14 A04 subscriber-scope guard (own data only)
S15 A05 chat-user scope guard (chat + own memory only)
S16 A06 audit event on every tier grant/revoke
S17 A07 invite carries intended tier; default lowest tier
Data and tenancy
S18 RLS probe suite: every tenant table, cross-tenant read/write denied
S19 UUID-format validation sweep on remaining path/query ids (PG 500 guard)
S20 Request body size cap middleware (413)
S21 Per-route rate limit table with tests (auth, upload, voice, chat)
S22 Upload content sniffing (magic bytes vs declared mime)
S23 Upload filename sanitisation + length cap
S24 Document delete cascades chunks/embeddings (verify no orphans)
S25 Soft-delete retention sweep for conversations (30-day purge job, dry-run flag)
S26 Audit export endpoint (owner, CSV, capped)
S27 Secrets redaction test over all logger calls
S28 Error envelope: no stack/SQL text in any 4xx/5xx body (sweep)
Reliability
S29 /readyz reports DB + worker heartbeat + LLM key presence (no secrets)
S30 Worker heartbeat staleness alarm in admin/health
S31 Idempotency-Key support on task create
S32 Task retry with capped exponential backoff + max attempts
S33 Dead-letter view for failed tasks (read-only endpoint)
S34 Graceful LLM-quota exhaustion: 503 with Retry-After and user-safe message

## AREA 2: Web / UX / i18n / a11y (W01-W33)
W01 Skip-to-content link on every screen
W02 Focus-visible ring audit (all interactive elements)
W03 Drawer: role=dialog, aria-modal, focus trap, Escape
W04 Modal/confirm dialogs: focus trap + return focus
W05 aria-live region for toasts and chat replies
W06 Form fields: label/for + aria-describedby on every error
W07 Colour-contrast pass (AA) light and dark, measured with a script
W08 Reduced-motion media query respected
W09 Touch targets >= 44px at 390px (sweep + fix)
W10 Keyboard navigation test for sidebar and tables
W11 RTL logical-properties sweep (margin/padding/inset)
W12 Mixed-direction text (emails, URLs, code) wrapped in bdi/dir=auto
W13 Remaining hard-coded English strings (grep-driven, AR + EN)
W14 Error messages from API mapped to localised text (code to key)
W15 Empty states for every list (AR + EN, with next action)
W16 Skeleton loaders for chat, tasks, memory, documents
W17 Offline banner + queue indicator (PWA)
W18 Service-worker update prompt (no stale bundle)
W19 Chat: retry button on failed send
W20 Chat: scroll-to-bottom pill + preserve scroll on load-more
W21 Chat: copy message button
W22 Chat: draft persistence per conversation (exists in drafts.ts; extend to reload)
W23 Chat: message timestamps with Western digits, RTL-safe
W24 Conversation rename + pin
W25 Search UI over conversations with highlight
W26 Tasks screen: filter by status, persisted in URL
W27 Memory screen: bulk approve/reject
W28 Documents screen: upload progress + cancel
W29 Settings: language and theme persisted server-side
W30 Table to card layout at 390px for admin tables
W31 Page titles per route (document.title, localised)
W32 404 and error boundary screens (localised)
W33 Print/export stylesheet for audit log and memory export

## AREA 3: Product features (P01-P33)
Blueprint items decidable under the standing grant (free tier, no external cost)
P01 Conversation export (Markdown/JSON, own data)
P02 Conversation share-to-self email summary (uses existing Gmail path, owner only)
P03 Daily digest (tasks done, approvals pending), in-app notification only
P04 Notification preferences (per type on/off)
P05 Task templates (save/reuse a task input)
P06 Task comments (own tenant)
P07 Task cancel with reason shown in timeline
P08 Approvals inbox filters (pending/decided) and bulk decide with confirm
P09 Memory item edit with version history (supersede chain view)
P10 Memory pin (always include in context, capped at N)
P11 Memory import from Markdown (bounded, noise-filtered)
P12 Memory export UI button (backend exists, E03)
P13 Memory expiry date per item (retention E04 surface)
P14 Persona settings: tone slider (formal/Levantine-leaning) stored per user; Levantine/MSA copy untouched
P15 Agent definitions: clone + disable
P16 Skill gallery: built-in read-only skills list with descriptions (AR/EN)
P17 Skill run history per skill
P18 Budget screen: usage chart (daily/monthly) from existing counters
P19 Budget soft-warning notification at 80 percent
P20 Contacts: tags + search
P21 Contacts: import CSV (bounded)
P22 Documents: tag + filter
P23 Documents: re-index button with status
P24 Document Q&A citations shown with source chunk
P25 Admin: email-log filter and retry-failed (owner only)
P26 Admin: invite list with revoke UI (owner only)
P27 Admin: health page (reuse /admin/health), owner only
P28 Onboarding checklist for a new account (4 steps, dismissible)
P29 Quick-capture: one-field "remember this" from any screen
P30 Command palette (Ctrl/Cmd-K) for navigation
P31 Keyboard shortcut help overlay
P32 Public status page (/public/status exists) styled and localised
P33 In-app changelog ("what's new") static, per release

## Needs the owner (NOT in the 100, not started)
- ADR-0002: migration of existing non-owner accounts to a tier (data decision on real users)
- Hard-purge of real tenants, any paid worker/SMTP, branch protection, Android signing, off-site backup (all owner-deferred or paid)
- Any change to Levantine/MSA persona copy

## Wave plan (12-15 builders at once, I merge in order)
Conflict hot files: main.py, security.py, contracts/__init__.py, App.tsx, i18n/*. Within a wave no two ops share a hot file region; ops that need one are serialised in later waves or batched under one builder.
W1 (14): S01 S02 S03 S09 S10 | W01 W02 W05 W08 W09 W31 | P12 P31 P33 (no schema, low conflict; sets baseline)
W2 (13): S11 S19 S20 S22 S23 | W03 W04 W06 W07 W10 | P04 P20 P22 (S11 is the only migration; alone in migrations)
W3 (13): S12 S13 S21 S28 S29 | W11 W12 W13 W14 | P01 P08 P18 P25
W4 (12): S14 S15 S16 S17 S18 | W15 W16 W19 W20 | P05 P09 P26 (tier chain, in order inside one lead)
W5 (13): S04 S05 S06 S07 S08 | W17 W18 W21 W22 | P10 P13 P15 P27
W6 (13): S24 S25 S26 S27 S30 | W23 W24 W25 W26 | P02 P11 P17 P19
W7 (12): S31 S32 S33 S34 | W27 W28 W29 W30 | P03 P06 P07 P14
W8 (10, plus fix-forward): W32 W33 | P16 P21 P23 P24 P28 P29 P30 P32
Each wave: builders push branches, I merge in dependency order, run the full gate once per merged batch, deploy API and static once, then live-probe every op in the wave (probers run in parallel on disposable accounts, same safe rules as before), fix failures, update MATRIX.md, report two counts (built+gated / live-probed). A wave is closed only when every op is in one of: verified, fixed-and-verified, or dropped with reason. About 6-8 deploys total, each pinned by commit.

## Budget note
8 waves x ~13 builders is ~100 builder runs plus ~8 prober runs plus me. At today's 18.5 percent used with ~10 agents, I'd propose running W1-W3 first (41 ops) and re-checking budget before W4. Count only reaches 100 if budget allows; the report will say so rather than claim it.

# SPECS for waves 3 and 4 (25 ops). These are one-line labels above; the text below is the interpretation to build.
Common rules: one commit per op, droppable. Free tier only. Postgres pitfalls: audit_events.actor_type only user/agent/system; UUID-safe ids; RLS plus GRANT on new tables; no CHECK that SQLite hides. New CSS goes BEFORE the W09 block in global.css. Strings AR+EN, Western digits, AR is a placeholder note in your report. Each op: add tests (pytest or vitest), update openapi.yaml for new routes (path strings must exist), and give a live probe plan with exact requests and expected status codes. Never touch A30_LOCKDOWN, Levantine/MSA persona copy, or conversation 6253c5d8-fd16-41c2-a94a-0917761d4fae.

## Tier chain (builder B1, in order, branch w4/tier-chain). Context: S11 already added users.access_tier (chat_user, subscriber, super_admin) and the owner is super_admin. ADR-0002 backfill of existing users is NOT decided, so never change existing users' tiers and never lock out an existing route that works today.
S12 Put access_tier in the session claims and in GET /me (field access_tier). Old tokens without the claim resolve the tier from the DB.
S13 Dependency require_tier("super_admin") in deps.py; apply it ONLY to routes that are already owner-only today (admin/*). Same 403 envelope as now.
S14 Dependency require_subscriber_scope: queries on subscriber-owned data are filtered by the caller's user_id (own data only). Add the guard and tests; wire it to contacts and notifications preference routes only if it does not change current behavior.
S15 Dependency require_chat_user_scope: a chat_user tier may use chat and own memory only. Add the guard and tests; do NOT wire it onto routes in a way that blocks current subscribers/owners (default tier for existing users stays as it is).
S16 Audit event tier.granted / tier.revoked written whenever access_tier changes (actor_type user, metadata old/new tier, target user id).
S17 Invites carry intended tier (migration 0032, nullable invites.access_tier, default lowest tier chat_user). Accepting an invite sets the tier. Existing invites without a value get chat_user.

## Reliability (B2, branch w3/reliability)
S21 A single table of per-route rate limits (auth login, email code, upload, voice, chat send) in one module with tests that every listed route is covered; 429 plus Retry-After; limits must not change current passing behavior for normal use.
S28 Sweep: no 4xx/5xx body contains a stack trace, SQL text, file path or exception class name. Add a test that triggers representative errors (bad uuid, bad json, DB error simulated, unknown route) and asserts the envelope has only code, message, details, request_id.
S29 GET /api/v1/readyz additionally reports db ok, worker heartbeat age in seconds (null if none), llm key present true/false (never the key). Overall status stays "ready" when DB is ok; worker or llm absent reports "degraded" fields without failing readiness.

## RLS probe suite (B3, branch w3/rls-suite)
S18 A pytest suite that enumerates every tenant table in the PG schema SQL and migrations, and for each asserts a cross-tenant read and write is denied, run against the SQLite test DB where RLS is emulated and, as a separate script scripts/rls_probe.py, against a live Postgres via the API with two disposable tenants (list of tables with expected 404/empty). Report every gap found. Do not weaken policies.

## Web i18n (B4, branch w3/web-i18n)
W11 RTL sweep: replace physical CSS (margin-left/right, padding-left/right, left/right, text-align left/right) with logical properties across styles (skip vendor and intentional LTR code blocks). Verify AR screens at 390px and 1280px have no layout regressions; add a vitest that greps for a baseline count so it cannot regress.
W12 Wrap emails, URLs, phone numbers, code and file names in bdi or dir="auto"/dir="ltr" wherever they appear inside AR text (chat bubbles, contacts, documents, admin tables).
W13 Grep-driven sweep of hard-coded English strings in tsx (JSX text and aria-label/title/placeholder attributes), moved to translations.ts with AR+EN keys; allow-list proper nouns.
W14 Map API error codes to localized messages (code to key table with AR+EN) in friendlyError; unknown code falls back to a generic localized message, never raw text.

## Web states (B5, branch w4/web-states)
W15 Every list screen has an empty state (AR+EN) with a next-action button where one exists (conversations, tasks, memory, documents, contacts, approvals, skills, notifications).
W16 Skeleton loaders (CSS only, respects prefers-reduced-motion) for chat list, tasks, memory, documents while loading.
W19 Chat: a failed send shows an inline Retry button on the failed message; retry resends once with the same text and clears the error; no duplicate on success.
W20 Chat: a scroll-to-bottom pill appears when scrolled up more than one screen and new messages arrive; loading older messages preserves the visible scroll position.

## Product (B6, branch w3/product)
P01 GET /conversations/{id}/export?format=md|json (own tenant, 404 otherwise, capped at 2000 messages) plus an Export button in the conversation menu that downloads the file.
P08 Approvals inbox: status filter (pending/decided/all) and a bulk decide action (select rows, confirm dialog, calls the existing decision endpoint per item, shows per-item results).
P18 Budget screen usage chart (daily last 30 days and monthly last 6) from existing counters, CSS/SVG only, AR+EN labels, table fallback for screen readers.
P25 Admin (owner only): email-log list filter (status, date) and a retry-failed action that re-queues failed rows (cap 20 per call), audit event emitted.

## Product 2 (B7, branch w4/product2)
P05 Task templates: save a task input as a named template (migration 0031 task_templates, RLS tenant, name unique per tenant, max 50 per tenant), list, delete, and "use template" prefills the task form.
P09 Memory item edit with version history: editing creates a superseding item and the UI shows the chain (older versions with timestamps, read-only); uses the existing supersede mechanism, no new table if possible.
P26 Admin invites: list with status and revoke button (owner only, existing invite endpoints; add a revoke endpoint if missing, audit event invite.revoked).

## Review notes (2026-12-05)

Typo pass (batch 4, task 82): no spelling or grammar changes were needed in the body; no Arabic strings appear in this file, so no tanwin wording decision arose (apps/web/src/i18n/arCopy.test.ts read first). Two whitespace fixes applied in the body (W1 line: collapsed triple space before "(no schema..."; S12 line: removed trailing space). Points left as written for the lead:

- Budget note says "running W1-W3 first (41 ops)", but the wave plan lists W1 (14) + W2 (13) + W3 (13) = 40 ops. Source: this file's own wave plan. Lead to confirm which number is right.
- SPECS common rules say "AR is a placeholder note in your report" — ambiguous phrasing, left as written; lead to clarify if it means AR strings are placeholder notes in builder reports.
- Spelling convention is mixed: British "Colour-contrast", "localised", "sanitisation", "serialised" vs American "localized" (W14 spec) and "behavior" (S21 spec). Left as written; lead to pick one convention if it matters.

Numbers-and-dates pass (batch 6, task 165): sums recomputed from this file; no body numbers changed, only notes added here.
- Title "100 operations" verified: S01-S34 = 34, W01-W33 = 33, P01-P33 = 33; 34 + 33 + 33 = 100.
- Wave headers verified against the ops listed in each wave line (unique ops): W1 14, W2 13, W3 13, W4 12, W5 13, W6 13, W7 12, W8 10; 14 + 13 + 13 + 12 + 13 + 13 + 12 + 10 = 100. W2 names S11 twice (once in the list, once in the parenthetical "(S11 is the only migration...)"), so a naive count reads 14; the unique count is 13.
- W1-W3 = 14 + 13 + 13 = 40, but the budget note still says 41 ops. Conflict stands from the batch-4 note above; lead to confirm which number is right.
- SPECS "25 ops" for waves 3 and 4 verified: W3 (13) + W4 (12) = 25, and the spec sections list 6 (tier chain) + 3 (reliability) + 1 (RLS) + 4 (web i18n) + 4 (web states) + 4 (product) + 3 (product 2) = 25.
- "About 6-8 deploys" is consistent with the wave plan (one deploy per wave = 8). "8 waves x ~13 builders is ~100 builder runs" is approximate (8 x 13 = 104); "~8 prober runs" matches one per wave.
- Cross-doc check against MATRIX_wave34.md (live, main): "Wave 5 (13 ops)" matches W5 (13). Conflict: MATRIX_wave34.md says W21 "existed before" (not live-tested, not counted), while this file lists W21 as an op to build. Lead to confirm whether W21 stays in the 100.
- No dates appear in the body other than this "Review notes (2026-12-05)" heading; nothing else to date-check.
- Unverified, left as written (no live source found, no as-of date in the file): budget note "18.5 percent used" (no source, no as-of date); "12-15 builders at once" and "~10 agents" (no live source). The remaining numbers are design decisions, not measured claims, so they need no source: 30-day purge (S25), 2000-message cap (P01), max 50 templates per tenant (P05), cap 20 per call (P25), 80 percent warning (P19), 44px touch targets (W09), 390px / 1280px viewports (W11), 4 steps (P28), ~150 lines per op, migrations 0031 / 0032.

## Waves 6-8 ticket split (batch 10, task 349)

All 35 ops below are taken from the wave plan lines in this file (W6 13 + W7 12 + W8 10 = 35); every id matches its one-line label in Areas 1-3 above. Status per MASTER_PLAN_FULL_VERSION.md section 9: waves 6-8 are "not yet split into tickets", so all 35 are **not built**. Sizes are rough guesses only (S = small, M = medium, L = large), not estimates. "Must exist first" is read from the op's own label and from wave order (waves run in dependency order, so a W7 op may build on W6 work and a W8 op on W7 work). No dates: the plan carries no calendar dates.

### Wave 6 (13 ops)
- S24 | Document delete cascades chunks/embeddings (verify no orphans) | M | Document delete endpoint; chunks and embeddings storage
- S25 | Soft-delete retention sweep for conversations (30-day purge job, dry-run flag) | M | Conversation soft-delete flag
- S26 | Audit export endpoint (owner, CSV, capped) | S | Audit events written (S16, W4)
- S27 | Secrets redaction test over all logger calls | S | Logger call inventory (the sweep itself; no prior op)
- S30 | Worker heartbeat staleness alarm in admin/health | S | Worker heartbeat reported (S29, W3)
- W23 | Chat: message timestamps with Western digits, RTL-safe | S | Chat message rendering with timestamps
- W24 | Conversation rename + pin | M | Conversation list; rename/pin fields on the conversation
- W25 | Search UI over conversations with highlight | M | Conversation list
- W26 | Tasks screen: filter by status, persisted in URL | S | Tasks screen with a status field
- P02 | Conversation share-to-self email summary (uses existing Gmail path, owner only) | M | Gmail send path; conversation export (P01, W3)
- P11 | Memory import from Markdown (bounded, noise-filtered) | M | Memory store
- P17 | Skill run history per skill | M | Skill runs recorded
- P19 | Budget soft-warning notification at 80 percent | S | Budget counters (P18, W3); notification preferences (P04, W2)

### Wave 7 (12 ops)
- S31 | Idempotency-Key support on task create | M | Task create endpoint
- S32 | Task retry with capped exponential backoff + max attempts | M | Task worker/queue
- S33 | Dead-letter view for failed tasks (read-only endpoint) | S | Task failure records (S32)
- S34 | Graceful LLM-quota exhaustion: 503 with Retry-After and user-safe message | S | LLM call path; error envelope (S28, W3)
- W27 | Memory screen: bulk approve/reject | S | Memory approval flow on the memory screen
- W28 | Documents screen: upload progress + cancel | M | Document upload endpoint (upload guards S22/S23, W2)
- W29 | Settings: language and theme persisted server-side | M | Settings storage; /me (S12, W3)
- W30 | Table to card layout at 390px for admin tables | S | Admin tables
- P03 | Daily digest (tasks done, approvals pending), in-app notification only | M | Task and approval data; notification preferences (P04, W2)
- P06 | Task comments (own tenant) | M | Task detail view; comments storage
- P07 | Task cancel with reason shown in timeline | S | Task cancel; timeline view
- P14 | Persona settings: tone slider (formal/Levantine-leaning) stored per user; Levantine/MSA copy untouched | M | Persona settings storage

### Wave 8 (10 ops)
- W32 | 404 and error boundary screens (localised) | S | Routing; error boundary
- W33 | Print/export stylesheet for audit log and memory export | S | Audit log view; memory export (P12, W2)
- P16 | Skill gallery: built-in read-only skills list with descriptions (AR/EN) | S | Built-in skills inventory
- P21 | Contacts: import CSV (bounded) | M | Contacts store (P20 tags + search, W2); CSV parsing
- P23 | Documents: re-index button with status | S | Document indexing (embeddings pipeline)
- P24 | Document Q&A citations shown with source chunk | M | Document Q&A; chunk retrieval
- P28 | Onboarding checklist for a new account (4 steps, dismissible) | M | Onboarding state per account
- P29 | Quick-capture: one-field "remember this" from any screen | M | Memory create
- P30 | Command palette (Ctrl/Cmd-K) for navigation | M | Navigation/routes; page titles (W31, W1)
- P32 | Public status page (/public/status exists) styled and localised | S | /public/status endpoint (exists per the label above)

Notes for the lead:
- P03 conflict: MASTER_PLAN_FULL_VERSION.md section 2 says "Staged monitors and daily digest: digest built; monitors off in prod", but this file still lists P03 (daily digest) as a W7 op to build. Lead to confirm whether P03 is done or still to build; the table above keeps it as listed here.
- No op is missing: the wave plan lines enumerate all 35 (13 + 12 + 10) and every id above matches its Area 1-3 label in this file.
