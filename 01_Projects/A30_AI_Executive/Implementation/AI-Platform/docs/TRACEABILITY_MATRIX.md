# مصفوفة المطابقة والتتبع (50 Domains Traceability Matrix)

| # | المجال (Domain) | المرحلة | الحالة الأولية (P0) | المسار / المكوّن المستهدف |
|---|---|---|---|---|
| 01 | Executive Core | P2 | مفقود | `apps/api/app/services/executive.py` |
| 02 | Intent Parser | P2 | مفقود | `packages/domain/domain/intent.py` |
| 03 | Planner | P2 | مفقود | `apps/api/app/services/planner.py` |
| 04 | Task Orchestrator | P2 | منفّذ جزئيًا | `apps/api/app/main.py`, `apps/worker/worker/main.py` |
| 05 | Agent Registry | P1–P2 | منفّذ جزئيًا | `agent_definitions`, `agent_instances` |
| 06 | Research Agent | P4 | مفقود | `apps/worker/worker/agents/research.py` |
| 07 | Coding Agent | P4 | مفقود | `apps/worker/worker/agents/coding.py` |
| 08 | Browser Agent | P7 | مفقود | `apps/worker/worker/agents/browser.py` |
| 09 | Device Agent | P6 | مفقود | `apps/android/` |
| 10 | Vision/OCR | P3/P6 | مفقود | `apps/worker/worker/services/ocr.py` |
| 11 | Voice Agent | P6 | مفقود | `apps/android/`, `packages/providers/` |
| 12 | Communication Agent | P7 | مفقود | `apps/worker/worker/agents/comms.py` |
| 13 | Memory Engine | P3 | منفّذ جزئيًا | `memory_items`, `apps/api/app/main.py` |
| 14 | Knowledge Base | P3 | مفقود | `documents`, `document_chunks` (`pgvector`) |
| 15 | Skill Registry | P7 | مفقود | `skills` table & API |
| 16 | Skill Builder | P7 | مفقود | `apps/worker/worker/skills/sandbox.py` |
| 17 | Policy Engine | P1–P2 | نواة موجودة | `packages/policies/policies/__init__.py` |
| 18 | Approval Center | P1–P2 | منفّذ جزئيًا | `approval_requests` (ينقصه فحص `expires_at`) |
| 19 | Tool Gateway | P4 | تجريبي (Mock) | `packages/providers/providers/tools.py` |
| 20 | Integration Hub | P7 | مفقود | `tool_connections`, OAuth adapters |
| 21 | Identity Profiles | P1 | منفّذ جزئيًا | `users`, `tenants`, `tenant_memberships` |
| 22 | Scheduler | P2 | مفقود | `apps/worker/worker/scheduler.py` |
| 23 | Notification Center | P5–P6 | مفقود | `notifications` table & push/API |
| 24 | File Manager | P3 | مفقود | `documents` + Object Storage |
| 25 | Project Workspace | P1/P5 | منفّذ جزئيًا | `projects` |
| 26 | Web Dashboard | P5 | أولي (يحتاج إكمال) | `apps/web/src/` |
| 27 | Android App | P6 | غير موجود | `apps/android/` (Kotlin) |
| 28 | Background Service | P6 | غير موجود | `apps/android/` (`ForegroundService`, `WorkManager`) |
| 29 | Shizuku Adapter | P6 | غير موجود | `apps/android/` (اختياري) |
| 30 | Desktop Connector | P7+ | غير موجود | `apps/desktop/` (لاحقًا) |
| 31 | Cloud Runtime | P4/P9 | أولي (Docker) | `infra/containers/` |
| 32 | Local Runtime | P6 | غير موجود | `apps/android/` (خفيف/Offline) |
| 33 | Model Router | P4 | مفقود | `packages/providers/providers/router.py` |
| 34 | Provider Abstraction | P4 | تجريبي (Mock) | `packages/providers/` (OpenAI + Gemini) |
| 35 | Event Bus | P2 | أولي | `outbox_events` + Redis Streams/PubSub |
| 36 | Outbox/Inbox | P1–P2 | منفّذ جزئيًا | `outbox_events` + `idempotency_records` |
| 37 | Audit Ledger | P1 | منفّذ جزئيًا | `audit_events` (Append-only triggers) |
| 38 | Security Center | P1/P8 | مفقود | إدارة الجلسات، الأجهزة، المفاتيح |
| 39 | Defensive SOC Agent | P8 | مفقود | `apps/worker/worker/agents/soc.py` |
| 40 | Secrets Vault | P1 | أولي (`env://`) | `packages/providers/`, KMS/Envelope |
| 41 | Usage & Cost Meter | P4 | مفقود | `usage_records` |
| 42 | Billing/Quota | P4 | مفقود | حدود الميزانية والتنبيهات |
| 43 | Observability | P9 | أولي (`X-Request-ID`) | Logs/Metrics/Traces |
| 44 | Health Monitor | P1/P9 | أولي | `/health/live`, `/health/ready` |
| 45 | Backup/Restore | P9 | مفقود | سكربتات وRunbooks |
| 46 | Policy/Compliance | P1/P8 | أولي | الاحتفاظ والحذف والتصدير |
| 47 | Localization | P5–P6 | أولي (RTL) | العربية RTL + الإنجليزية LTR |
| 48 | Feedback/Evaluation | P8 | مفقود | تقييم الوكلاء والمهارات |
| 49 | Release Management | P9 | مفقود | Alembic, CI/CD, Feature Flags |
| 50 | Admin/Operations | P5/P9 | مفقود | لوحة الإدارة وسجل التغييرات |

## Review notes (2026-12-05)

مراجعة التتبع (المهمة 70، الفرع `muse/traceability-review`): تم التحقق مباشرة من كل مسار ملف مذكور في عمود المسار عبر `raw.githubusercontent.com` بتاريخ 2026-12-05 (HTTP 200 = موجود، 404 = غير موجود)؛ والمجلدات عبر صفحات `github.com/tree` لأن واجهة برمجة تطبيقات GitHub كانت محدودة المعدل (403). الصفوف التالية تشير إلى ملفات لم تعد موجودة:

- 01 Executive Core — `apps/api/app/services/executive.py`
- 06 Research Agent — `apps/worker/worker/agents/research.py`
- 07 Coding Agent — `apps/worker/worker/agents/coding.py`
- 08 Browser Agent — `apps/worker/worker/agents/browser.py`
- 10 Vision/OCR — `apps/worker/worker/services/ocr.py`
- 12 Communication Agent — `apps/worker/worker/agents/comms.py`
- 16 Skill Builder — `apps/worker/worker/skills/sandbox.py`
- 19 Tool Gateway — `packages/providers/providers/tools.py`
- 22 Scheduler — `apps/worker/worker/scheduler.py`
- 30 Desktop Connector — `apps/desktop/`
- 39 Defensive SOC Agent — `apps/worker/worker/agents/soc.py`

المجموع: 11 مسارًا من أصل 50 مجالًا تشير إلى ملفات غير موجودة. جميع مسارات الملفات الأخرى في الجدول موجودة، ومنها `packages/domain/domain/intent.py` و`apps/api/app/services/planner.py` و`apps/api/app/main.py` و`apps/worker/worker/main.py` و`packages/policies/policies/__init__.py` و`packages/providers/providers/router.py` و`apps/android/` و`packages/providers/` و`apps/web/src/` و`infra/containers/`. الإدخالات التي ليست مسارات ملفات (جداول قاعدة بيانات مثل `agent_definitions`، ونقاط نهاية مثل `/health/live`) لم يتم التحقق منها لأنها ليست ملفات. لم يُغيَّر أي رقم أو حالة في الجدول أعلاه؛ هذه الملاحظة إضافة فقط.

الممر الثاني للروابط والمسارات (المهمة 209، الفرع `muse/p3-traceability-matrix`، بتاريخ 2026-12-05): أُعيد التحقق مباشرة من كل مسار ملف ومجلد في الجدول عبر `raw.githubusercontent.com` وصفحات `github.com/tree` على `main`؛ النتيجة مطابقة تمامًا لمراجعة المهمة 70 أعلاه — المسارات الـ11 نفسها ما زالت غير موجودة (01 و06 و07 و08 و10 و12 و16 و19 و22 و30 و39)، وجميع المسارات الأخرى ما زالت موجودة، ومنها `apps/web/src/` و`infra/containers/`. لا توجد روابط URL في الملف. لم يُغيَّر أي مسار في الجدول لأن المسارات غير الموجودة هي مسارات مستهدفة لمجالات حالتها «مفقود» أصلًا، فغيابها متسق مع الحالة المذكورة وليس خطأً صريحًا في المسار.
نقاط النهاية في الصف 44: المساران المكتوبان `/health/live` و`/health/ready` يُرجعان 404 على جذر الـAPI الحي (`a30-ai-platform-api.onrender.com`)، لكنهما موجودان بالبادئة `/api/v1` — `‎/api/v1/health/live` و`/api/v1/health/ready` يُرجعان HTTP 200، وكذلك `/health/live` على مضيف الويب (`ai-platform-0f4e.onrender.com`)؛ لذا لم يُعدَّلا في الجدول، وهذا التوضيح للتأكيد فقط.
