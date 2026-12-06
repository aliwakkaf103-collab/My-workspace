# A30 Board — 100 tracks

> **STALE tracker (2026-12-03).** Do not plan from this file. Status lives in `MATRIX_wave34.md` (live results) and `../../../../../03_Archive/A30_AI_Executive/docs-history/ops_plan.md` (the 100-op plan); open work lives in `OPEN_ITEMS.md`. Example of the drift: Lane A (tier chain A01 to A07) shows "queued" but the tier chain shipped (migrations `0022_access_tier`, `0032_invite_tier`; S12/S13 live PASS; S14/S15 not wired; S16/S17 unit-tested only). Kept for history until the owner decides whether to archive it.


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
