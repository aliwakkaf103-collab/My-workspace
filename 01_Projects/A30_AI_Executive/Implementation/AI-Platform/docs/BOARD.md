# A30 Board — 100 tracks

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

- [ ] B01 SOC incidents board polish — queued
- [ ] B02 Audit-event explorer with filters — queued
- [ ] B03 Login-attempt heatmap — queued
- [ ] B04 Rate-limit hit panel — queued
- [ ] B05 Email-delivery log panel (mail_deliveries) — queued
- [ ] B06 Integration health panel (Gmail token expiry) — queued
- [ ] B07 Budget/usage overview per tenant — queued
- [ ] B08 Emergency-stop switch UI — queued
- [ ] B09 Rules editor (soc/rules) — queued
- [ ] B10 Weekly security digest generator — queued

## Lane C: Subscriber dashboards  (owns: `apps/web/src/subscriber/*`)

- [ ] C01 Own tasks overview — queued
- [ ] C02 Own budget card — queued
- [ ] C03 Own memory browser — queued
- [ ] C04 Own documents list — queued
- [ ] C05 Own integrations page — queued
- [ ] C06 Own notifications center — queued
- [ ] C07 Own usage chart — queued
- [ ] C08 Own agents list — queued
- [ ] C09 Profile + language settings — queued
- [ ] C10 Data export request — queued

## Lane D: Chat experience  (owns: `apps/web/src/chat/*, apps/api/app/services/chat*`)

- [ ] D01 Results-in-chat cards — queued
- [ ] D02 Streaming replies — queued
- [ ] D03 Arabic RTL composer polish — queued
- [ ] D04 Voice-note input (browser MediaRecorder) — queued
- [ ] D05 Message search — queued
- [ ] D06 Conversation rename/archive — queued
- [ ] D07 Persona tone tuning (Syrian dialect, short/warm) — queued
- [ ] D08 Attachment upload in chat — queued
- [ ] D09 Reply feedback (like/dislike) — queued
- [ ] D10 Offline-safe draft saving — queued

## Lane E: Memory & knowledge  (owns: `apps/api/app/services/memory*, packages/domain/memory*`)

- [ ] E01 Memory auto-curation tuning — queued
- [ ] E02 Memory correction API — queued
- [ ] E03 Memory export — queued
- [ ] E04 Memory retention policy job — queued
- [ ] E05 Embedding backfill job (gemini-embedding-001) — queued
- [ ] E06 Retrieval classification filter — queued
- [ ] E07 Source provenance display — queued
- [ ] E08 Duplicate-memory merge — queued
- [ ] E09 Document chunking quality check — queued
- [ ] E10 Knowledge freshness flags — queued

## Lane F: Agents & skills  (owns: `apps/worker/*, apps/skill_runner/*`)

- [ ] F01 Agent catalog manifests validation — queued
- [ ] F02 Skill sandbox limits audit — queued
- [ ] F03 Worker heartbeat dashboard feed — queued
- [ ] F04 Stale-agent recovery test — queued
- [ ] F05 Tool gateway allowlist review — queued
- [ ] F06 Skill foundry draft flow — queued
- [ ] F07 Approval timeout handling — queued
- [ ] F08 Retry/idempotency test pack — queued
- [ ] F09 Agent cost attribution — queued
- [ ] F10 Agent run timeline view — queued

## Lane G: Email & integrations  (owns: `apps/api/app/services/transactional_mail.py, integrations*`)

- [ ] G01 Gmail token refresh job + expiry alert (Testing mode 7 days) — queued
- [ ] G02 Welcome email template (Arabic) — queued
- [ ] G03 Password-reset mail via gmail channel — queued
- [ ] G04 Mail send rate guard — queued
- [ ] G05 Mail templates registry — queued
- [ ] G06 Google OAuth publish checklist doc — queued
- [ ] G07 Calendar read-only integration spike — queued
- [ ] G08 Integration disconnect/revoke UI — queued
- [ ] G09 Delivery retry with backoff — queued
- [ ] G10 Inbound-safe mail summary (read-only) — queued

## Lane H: Platform, deploy & reliability  (owns: `render.yaml, scripts/*, .github/*`)

- [ ] H01 Post-deploy smoke with auth token — queued
- [ ] H02 Auto-deploy trigger via Render API script — queued
- [ ] H03 Free-tier keepalive/cold-start mitigation — queued
- [ ] H04 Structured error budget report — queued
- [ ] H05 Log redaction test — queued
- [ ] H06 Migration dry-run check in CI — queued
- [ ] H07 Backup export script (free, manual) — queued
- [ ] H08 Env-var drift checker — queued
- [ ] H09 Per-file isolated test runner in CI — queued
- [ ] H10 Dependency audit report — queued

## Lane I: Security hardening  (owns: `packages/policies/*, apps/api/app/security.py`)

- [ ] I01 CSRF coverage test across mutating routes — queued
- [ ] I02 Security headers review — queued
- [ ] I03 Secret-scan pre-push hook — queued
- [ ] I04 RLS coverage test for new tables — queued
- [ ] I05 Rate limiter on email-code verify — queued
- [ ] I06 Password policy + breach-list check — queued
- [ ] I07 Token rotation audit — queued
- [ ] I08 CORS allowlist test — queued
- [ ] I09 Input-size limits — queued
- [ ] I10 Dependency pinning review — queued

## Lane J: Android & delivery polish  (owns: `apps/android/*, docs/*`)

- [ ] J01 Android endpoint config for release — queued
- [ ] J02 Android login-code flow — queued
- [ ] J03 Docs: API reference refresh — queued
- [ ] J04 Docs: operator runbook — queued
- [ ] J05 Docs: user guide (Arabic) — queued
- [ ] J06 OpenAPI contract completeness check — queued
- [ ] J07 Traceability matrix update — queued
- [ ] J08 ADR for tier model — queued
- [ ] J09 Changelog automation — queued
- [ ] J10 Onboarding checklist in app — queued

Total tracks: 100
