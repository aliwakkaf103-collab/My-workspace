# A30 Board — 100 tracks

> **STALE tracker (2026-12-03).** Do not plan from this file. Status lives in `MATRIX_wave34.md` (live results) and `ops_plan.md` (the 100-op plan); open work lives in `OPEN_ITEMS.md`. Example of the drift: Lane A (tier chain A01 to A07) shows "queued" but the tier chain shipped (migrations `0022_access_tier`, `0032_invite_tier`; S12/S13 live PASS; S14/S15 not wired; S16/S17 unit-tested only). Kept for history until the owner decides whether to archive it.


Rules: free tier only, durable only, no two active tracks touch the same files (lane owns its paths), verify on PG16 before merge, never claim untested success, no secrets in repo.

Status key: queued / building / verify / live / blocked. Counts are only changed after a real merge + deploy probe.

Honesty note: tracks are executed one at a time by a single worker; `building` is capped at 1-3 at once. The board is the queue, not parallel throughput.

## Lane A: Auth & access tiers  (owns: `apps/api/app/security.py, lockdown.py`)

- [ ] A01 Three-tier role model (super admin / subscriber / chat user) in domain — queued
- [ ] A02 Role claim in session + /me — queued
- [ ] A03 Super-admin guard dependency — queued
- [ ] A04 Subscriber own-scope guard — queued
- [ ] A05 Chat-user minimal-scope guard — queued
- [ ] A06 Role admin API (grant/revoke, audited) — queued
- [ ] A07 Invite flow tied to tiers — queued
- [ ] A08 Session list + revoke-all UI — queued
- [ ] A09 Login anomaly flag (new IP/device) — queued
- [ ] A10 Lockdown status banner for admin — queued

## Lane B: Super-admin security dashboards  (owns: `apps/web/src/admin/security/*`)

- [ ] B01 SOC incidents board polish — verify (merged+deployed 47f121c, B3)
- [ ] B02 Audit-event explorer with filters — verify (merged+deployed 47f121c, B3)
- [ ] B03 Login-attempt heatmap — verify (merged+deployed 47f121c, B3)
- [ ] B04 Rate-limit hit panel — verify (merged+deployed 47f121c, B3)
- [ ] B05 Email-delivery log panel (mail_deliveries) — verify (merged+deployed 47f121c, B3)
- [ ] B06 Integration health panel (Gmail token expiry) — verify (merged+deployed 47f121c, B3)
- [ ] B07 Budget/usage overview per tenant — verify (merged+deployed 47f121c, B3)
- [ ] B08 Emergency-stop switch UI — verify (merged+deployed 924ff86, B3)
- [ ] B09 Rules editor (soc/rules) — verify (merged+deployed 47f121c, B3)
- [ ] B10 Weekly security digest generator — verify (merged+deployed 47f121c, B3)

## Lane C: Subscriber dashboards  (owns: `apps/web/src/subscriber/*`)

- [x] C01 Own tasks overview — live (merged+deployed 924ff86, B3; probed 2026-12-03: مساحتي accordion collapsed-by-default, expand works, real counts, 390px)
- [x] C02 Own budget card — live (merged+deployed 924ff86, B3; probed 2026-12-03: مساحتي accordion collapsed-by-default, expand works, real counts, 390px)
- [x] C03 Own memory browser — live (merged+deployed 924ff86, B3; probed 2026-12-03: مساحتي accordion collapsed-by-default, expand works, real counts, 390px)
- [x] C04 Own documents list — live (merged+deployed 924ff86, B3; probed 2026-12-03: مساحتي accordion collapsed-by-default, expand works, real counts, 390px)
- [x] C05 Own integrations page — live (merged+deployed 924ff86, B3; probed 2026-12-03: مساحتي accordion collapsed-by-default, expand works, real counts, 390px)
- [x] C06 Own notifications center — live (merged+deployed 924ff86, B3; probed 2026-12-03: مساحتي accordion collapsed-by-default, expand works, real counts, 390px)
- [x] C07 Own usage chart — live (merged+deployed 924ff86, B3; probed 2026-12-03: مساحتي accordion collapsed-by-default, expand works, real counts, 390px)
- [x] C08 Own agents list — live (merged+deployed 924ff86, B3; probed 2026-12-03: مساحتي accordion collapsed-by-default, expand works, real counts, 390px)
- [x] C09 Profile + language settings — live (merged+deployed 924ff86, B3; probed 2026-12-03: مساحتي accordion collapsed-by-default, expand works, real counts, 390px)
- [x] C10 Data export request — live (merged+deployed 924ff86, B3; probed 2026-12-03: مساحتي accordion collapsed-by-default, expand works, real counts, 390px)

## Lane D: Chat experience  (owns: `apps/web/src/chat/*, apps/api/app/services/chat*`)

- [ ] D01 Results-in-chat cards — queued
- [ ] D02 Streaming replies — queued
- [ ] D03 Arabic RTL composer polish — queued
- [ ] D04 Voice-note input (browser MediaRecorder) — building (lead: transcribe + TTS backend, multimodal A)
- [x] D05 Message search — live (merged 7a6316e, deployed 924ff86; probed 2026-12-03: Arabic content search, text+ai)
- [ ] D06 Conversation rename/archive — queued
- [ ] D07 Persona tone tuning (Syrian dialect, short/warm) — queued
- [ ] D08 Attachment upload in chat — queued
- [ ] D09 Reply feedback (like/dislike) — queued
- [ ] D10 Offline-safe draft saving — queued

## Lane E: Memory & knowledge  (owns: `apps/api/app/services/memory*, packages/domain/memory*`)

- [ ] E01 Memory auto-curation tuning — verify (merged+deployed 924ff86, B2)
- [ ] E02 Memory correction API — verify (merged+deployed 924ff86, B2)
- [ ] E03 Memory export — verify (merged+deployed 08dc7ae, B2)
- [ ] E04 Memory retention policy job — verify (merged+deployed 08dc7ae, B2)
- [ ] E05 Embedding backfill job (gemini-embedding-001) — verify (merged+deployed 08dc7ae, B2)
- [ ] E06 Retrieval classification filter — verify (merged+deployed 08dc7ae, B2)
- [ ] E07 Source provenance display — verify (merged+deployed 08dc7ae, B2)
- [ ] E08 Duplicate-memory merge — verify (merged+deployed 08dc7ae, B2)
- [ ] E09 Document chunking quality check — verify (merged+deployed 08dc7ae, B2)
- [ ] E10 Knowledge freshness flags — verify (merged+deployed 08dc7ae, B2)

## Lane F: Agents & skills  (owns: `apps/worker/*, apps/skill_runner/*`)

- [ ] F01 Agent catalog manifests validation — verify (merged+deployed 08dc7ae, B2)
- [ ] F02 Skill sandbox limits audit — verify (merged+deployed 924ff86, B2)
- [ ] F03 Worker heartbeat dashboard feed — verify (merged+deployed 08dc7ae, B2)
- [ ] F04 Stale-agent recovery test — verify (merged+deployed 08dc7ae, B2)
- [ ] F05 Tool gateway allowlist review — verify (merged+deployed 08dc7ae, B2)
- [ ] F06 Skill foundry draft flow — verify (merged+deployed 08dc7ae, B2)
- [ ] F07 Approval timeout handling — verify (merged+deployed 08dc7ae, B2)
- [ ] F08 Retry/idempotency test pack — verify (merged+deployed 08dc7ae, B2)
- [ ] F09 Agent cost attribution — verify (merged+deployed 08dc7ae, B2)
- [ ] F10 Agent run timeline view — verify (merged+deployed 08dc7ae, B2)

## Lane G: Email & integrations  (owns: `apps/api/app/services/transactional_mail.py, integrations*`)

- [x] G01 Gmail token refresh job + expiry alert (Testing mode 7 days) — live (worker loop, 24219e0, probed: scanned 1)
- [ ] G02 Welcome email template (Arabic) — verify (merged+deployed 09d952c, B3)
- [ ] G03 Password-reset mail via gmail channel — verify (merged+deployed 09d952c, B3)
- [ ] G04 Mail send rate guard — verify (merged+deployed 09d952c, B3)
- [ ] G05 Mail templates registry — verify (merged+deployed 09d952c, B3)
- [ ] G06 Google OAuth publish checklist doc — verify (merged+deployed 24219e0, B3)
- [ ] G07 Calendar read-only integration spike — verify (merged+deployed 24219e0, B3)
- [ ] G08 Integration disconnect/revoke UI — verify (merged+deployed 24219e0, B3)
- [ ] G09 Delivery retry with backoff — verify (merged+deployed 09d952c, B3)
- [ ] G10 Inbound-safe mail summary (read-only) — verify (merged+deployed 24219e0, B3)

## Lane H: Platform, deploy & reliability  (owns: `render.yaml, scripts/*, .github/*`)

- [ ] H01 Post-deploy smoke with auth token — verify (merged+deployed 924ff86, B2)
- [ ] H02 Auto-deploy trigger via Render API script — verify (merged+deployed 924ff86, B2)
- [ ] H03 Free-tier keepalive/cold-start mitigation — verify (merged+deployed 24219e0, B2)
- [ ] H04 Structured error budget report — verify (merged+deployed 24219e0, B2)
- [ ] H05 Log redaction test — verify (merged+deployed 08dc7ae, B2)
- [ ] H06 Migration dry-run check in CI — verify (merged+deployed 24219e0, B2)
- [ ] H07 Backup export script (free, manual) — verify (merged+deployed 24219e0, B2)
- [ ] H08 Env-var drift checker — verify (merged+deployed 08dc7ae, B2)
- [ ] H09 Per-file isolated test runner in CI — verify (merged+deployed 24219e0, B2)
- [ ] H10 Dependency audit report — verify (merged+deployed 24219e0, B2)

## Lane I: Security hardening  (owns: `packages/policies/*, apps/api/app/security.py`)

- [ ] I01 CSRF coverage test across mutating routes — verify (merged+deployed 24219e0, B2)
- [ ] I02 Security headers review — verify (merged+deployed 924ff86, B2)
- [ ] I03 Secret-scan pre-push hook — verify (merged+deployed 24219e0, B2)
- [ ] I04 RLS coverage test for new tables — verify (merged+deployed 24219e0, B2)
- [ ] I05 Rate limiter on email-code verify — queued
- [ ] I06 Password policy + breach-list check — verify (merged+deployed 24219e0, B2)
- [ ] I07 Token rotation audit — verify (merged+deployed 24219e0, B2)
- [ ] I08 CORS allowlist test — verify (merged+deployed 24219e0, B2)
- [ ] I09 Input-size limits — queued
- [ ] I10 Dependency pinning review — verify (merged+deployed 24219e0, B2)

## Lane J: Android & delivery polish  (owns: `apps/android/*, docs/*`)

- [ ] J01 Android endpoint config for release — queued
- [ ] J02 Android login-code flow — queued
- [ ] J03 Docs: API reference refresh — verify (merged+deployed 24219e0, B2)
- [ ] J04 Docs: operator runbook — verify (merged+deployed 24219e0, B2)
- [ ] J05 Docs: user guide (Arabic) — verify (merged+deployed 24219e0, B2)
- [ ] J06 OpenAPI contract completeness check — verify (merged+deployed 24219e0, B2)
- [ ] J07 Traceability matrix update — verify (merged+deployed 24219e0, B2)
- [ ] J08 ADR for tier model — verify (merged+deployed 24219e0, B2)
- [ ] J09 Changelog automation — verify (merged+deployed 24219e0, B2)
- [ ] J10 Onboarding checklist in app — queued

Total tracks: 100

## Review notes (2026-12-05)

Task 67 (batch 4), branch `muse/board-doc-review`. Docs-only clarity pass and status check against `docs/BACKLOG.md` and `docs/BACKLOG_PROCESS.md` (read only). No existing line was changed — every finding is listed here instead of rewriting content. Facts, numbers and dates stay as written unless a checked source says otherwise; each checked claim names its source below.

Base: task brief says main @ 68c3855 (2026-12-05). Note: the files below were fetched live from `main` on 2026-12-05, and the standing record now lists main as 7adcab44 with 68c3855 as its parent — so the live content may already include the 7adcab44 merge. All fetches returned HTTP 200 unless stated.

Checked live (raw.githubusercontent.com, 2026-12-05): `docs/BOARD.md`, `docs/BACKLOG.md`, `docs/BACKLOG_PROCESS.md`, `apps/web/src/i18n/arCopy.test.ts`, `docs/MATRIX_wave34.md`, `docs/ops_plan.md`, `docs/OPEN_ITEMS.md`, `docs/COVERAGE_CI.md`, `tests/unit/test_docs_b7.py`.

1. Counts check out: 100 tracks (10 lanes x 10). Statuses on track lines: 12 live (`[x]`: C01–C10, D05, G01), 64 verify, 23 queued, 1 building (D04 only — inside the 1–3 cap in the honesty note). 88 unchecked boxes, 12 checked.
2. The header's drift example is accurate against live sources: `docs/MATRIX_wave34.md` lists S12, S13 (non-owner) among live results, S14, S15 as "not wired", and S16, S17 as "built, unit-only"; `docs/OPEN_ITEMS.md` row 4 lists the same set (S14, S15 not wired; S16, S17 unit-only). The header's example stands as written.
3. Migration filenames in the header example (`0022_access_tier`, `0032_invite_tier`) are NOT verified: raw fetch returned 404 at five candidate paths (`apps/api/app/migrations/versions/`, `apps/api/migrations/versions/`, `apps/api/alembic/versions/`, `apps/api/app/alembic/versions/`, `migrations/`), and the GitHub API was rate-limited, so this is unverified — not disproven. Open item for the lead: confirm the real migration paths or correct the names. The claim was left untouched (batch-3 lesson: do not edit on an unchecked claim).
4. Cross-reference gap: neither `docs/BACKLOG.md` (B111–B140 proposed batch, 2026-12-05) nor `docs/BACKLOG_PROCESS.md` (B001–B110) mentions this board, and the board never mentions the B-series backlog. They are separate systems — board = A01–J10 implementation tracks; backlog = B-series findings/tasks. The standing "100 or more open items" rule in `BACKLOG.md` applies to the B-series backlog, not to this board (88 unchecked tracks here); the two 100s must not be conflated.
5. Two different planning authorities are named: the board header says do not plan from this file, status lives in `MATRIX_wave34.md` / `ops_plan.md`, open work in `OPEN_ITEMS.md`; `BACKLOG_PROCESS.md` says the list lives in `BACKLOG.md` (owned by the lead). A reader planning work has to reconcile which doc governs. Owner/lead decision needed; no wording changed.
6. "verify (merged+deployed …)" tracks (64 of them) are unchecked by design — verify means merged but not yet probe-confirmed, per the status key. The parenthetical "merged+deployed" can misread as done; the unchecked box is the signal. No wording changed; the lead may add one clarifying line to the status key.
7. Gate mismatch noted, not changed: the board's rules say "verify on PG16 before merge"; `BACKLOG_PROCESS.md` rule 2 says a task is done when the patch includes a test and the gate passes (tsc, vitest, pytest; for docs the test is `tests/unit/test_docs_b7.py`). Different gates for different work types. Also, `test_docs_b7.py` references `BACKLOG_PROCESS.md` but not `BOARD.md`, so this file has no automated docs-test coverage.
8. Arabic copy: no tanwin issue — zero occurrences of "اً" in the file; the only Arabic word is "مساحتي" (C01–C10 probe notes). `apps/web/src/i18n/arCopy.test.ts` was read before this check (tanwin-then-alef "ًا", never "اً"; sfStep2 has no "(manifest)" — no sfStep2 string exists in this file). No Arabic wording changed.

Open items: (a) migration filename verification (item 3); (b) planning-authority decision — board header vs `BACKLOG_PROCESS.md` (item 5); (c) optional one-line status-key clarification for "verify (merged+deployed …)" (item 6).

Task 162 (batch 6), branch `muse/nums-board`. Second pass, numbers and dates only, against live sources fetched 2026-12-05 from `main`. No existing line was changed — every finding is listed here.

Base: main @ 3211453d ("MUSE_TASKS: batch 7 (179-228)", 2026-12-05T11:16:22+03:00; parent 2648f4ec), verified via the GitHub commits page. Task 67's base was 68c3855/7adcab44-era main; the track lines are unchanged since that check — all counts below were recomputed from the live file, not copied.

1. Counts recomputed and confirmed: 100 track lines (10 lanes x 10), 12 live (`[x]`: C01–C10, D05, G01), 64 verify, 23 queued, 1 building (D04 only — inside the 1–3 cap). 12 + 64 + 23 + 1 = 100; 88 unchecked + 12 checked = 100. Title "100 tracks" and "Total tracks: 100" both check out. Caution for future counters: a plain grep for "— verify" returns 65 because task 67's note 6 itself contains that phrase; track lines are 64.
2. Header drift example re-verified: `docs/MATRIX_wave34.md`, "Live PASS" section, lists "S12, S13 (non-owner)"; its "Built + gated" section lists S14, S15 "not wired" and S16, S17 "owner-only, unit-only"; `01_Projects/A30_AI_Executive/AI_STATE.md` line 52 says the same. Qualifier on record: S13 owner paths are unit-only (MATRIX line 12) — the header's "S12/S13 live PASS" holds for non-owner paths only. Left as written.
3. Migration names, partial resolution of task 67 item 3: `0032_invite_tier` is now VERIFIED — `AI_STATE.md` line 59: "Alembic head 0033_memory_pin on 0032_invite_tier". `0022_access_tier` remains UNVERIFIED: zero hits in `AI_STATE.md`, and 404 at four further candidate raw paths (`apps/api/alembic/versions/`, `apps/api/app/alembic/versions/`, `apps/api/migrations/versions/`, `apps/api/app/migrations/versions/` — file `0022_access_tier.py`), on top of task 67's five 404 directory probes. Not disproven; left untouched.
4. Probe dates 2026-12-03 (C01–C10, D05) are consistent with live sources: `MATRIX_wave34.md` is dated 2026-12-03, its item-4 probes ran 2026-12-03 22:02 +03, `AI_STATE.md` tallies waves 1–4 "as of 2026-12-03 22:03" and Wave 5 probes "2026-12-03 ~22:55". The "STALE tracker (2026-12-03)" marker still describes the tracker content; the 2026-12-05 review notes do not refresh it.
5. "390px" (C01–C10 probe notes) is consistent with `AI_STATE.md`: "390 px no horizontal scroll" in the live-proven list.
6. All six short SHAs on track lines resolve on GitHub (commit pages HTTP 200, checked 2026-12-05): 47f121c, 924ff86, 7a6316e, 08dc7ae, 09d952c, 24219e0. Existence only; merge/deploy content not re-verified.
7. Header cross-reference "ops_plan.md (the 100-op plan)" verified: `docs/ops_plan.md` line 1 reads "100 operations, 3 areas, 8 waves".
8. Task 67's note 4 spot-checked again: `BACKLOG.md` contains B111–B140 (B140 present); `BACKLOG_PROCESS.md` runs to B110. The single "board" hit in `BACKLOG.md` is the substring inside "dashboard" — neither backlog doc references `BOARD.md`. Stands.
9. Correction to task 67 note 8: its claim of "zero occurrences" of the incorrect alef-then-tanwin form is literally off by one — the incorrect form appears once in the file, inside note 8 itself, as the quoted example of the form to avoid. Board copy (track lines, header, rules) still has zero occurrences. No wording changed.
10. Unverified, left as written: G01 "(Testing mode 7 days)" — no repo source fetched states the 7-day token-expiry figure; "PG16" (rules line) — no fetched source states the Postgres version. Neither conflicts with any checked source.

Open items: (a) `0022_access_tier` migration filename/path still unverified (item 3); (b) G01 "7 days" and "PG16" figures have no repo source on record (item 10); (c) task 67's open items (a)–(c) still open.
