# مرجع عقود API الموحد (A30 AI Executive v1)

- **الملف المولد:** `openapi.yaml` (OpenAPI 3.1.0)
- **المسار الأساسي:** `/api/v1`
- **إعادة توليد قائمة المسارات الكاملة:** `python scripts/gen_api_reference.py` يعيد كتابة `docs/API_ENDPOINTS.generated.md` من تطبيق FastAPI الحي (لا يُعدَّل يدويًا). شغّله بعد إضافة أو تغيير أي مسار.
- **اتفاقية حداثة التاريخ:** عند إعادة التوليد حدّث تاريخ «على» في سطر قائمة المسارات أدناه (مثال: 176 paths, 209 operations, on 2026-12-05)، وهو تاريخ آخر تحقق من الأعداد مقابل openapi.yaml.

## الغلاف الموحد (Unified Envelope)
- **الاستجابة الناجحة:**
  `{ "data": <object>, "meta": { "request_id": "<uuid>", "schema_version": "1.0" } }`
- **استجابة الخطأ:**
  `{ "error": { "code": "<ERROR_CODE>", "message": "<safe message>", "details": {} }, "meta": { "request_id": "<uuid>", "schema_version": "1.0" } }`

## أكواد الأخطاء القياسية
- `UNAUTHENTICATED` (401): رمز مصادقة مفقود أو منتهي أو معاد استخدامه.
- `CSRF_FAILED` (403): غياب أو عدم تطابق `X-CSRF-Token` مع `ai_csrf_token`.
- `POLICY_DENIED` (403): نقص صلاحيات الدور أو عضوية المستأجر.
- `NOT_FOUND` (404): المورد غير موجود ضمن المستأجر النشط.
- `CONFLICT` (409): تعارض إصدار أو `Idempotency-Key` أو موافقة منتهية الصلاحية.
- `VALIDATION_ERROR` (422 / 400): مدخلات غير صالحة أو احتواء الذاكرة على أسرار.
- `INTERNAL_ERROR` (500): خطأ داخلي آمن دون كشف Stack Trace.

## مجموعات المسارات الموثقة (25 مسارًا)
- **Health:** `GET /api/v1/livez`, `GET /api/v1/readyz` (and `/api/v1/health/live`). The full route list is `openapi.yaml` (176 paths, 209 operations, on 2026-12-05); this file only describes the envelope and error codes. `python scripts/check_api_reference.py` verifies every path mentioned here exists in the spec.
- **Auth:** `POST /auth/register`, `POST /auth/session`, `POST /auth/refresh`, `POST /auth/logout`, `GET /me`
- **Projects:** `GET/POST /projects`, `GET/PATCH/DELETE /projects/{project_id}`
- **Agents:** `GET/POST /agents/definitions`, `POST /agents/definitions/{id}/approve`, `GET/POST /agents/instances`, `POST /agents/instances/{id}/stop`
- **Tasks:** `GET/POST /tasks`, `GET /tasks/{id}`, `POST /tasks/{id}/cancel`
- **Conversations:** `GET/POST /conversations`, `GET/POST /conversations/{id}/messages`
- **Memory:** `GET /memory/search`, `POST /memory/items`, `POST /memory/items/{id}/approve`, `DELETE /memory/items/{id}`
- **Approvals:** `GET /approvals`, `POST /approvals/{id}/decision`
- **Devices / Documents / Skills / Integrations / Usage / Notifications / Audit:** مسارات كاملة تحت `/api/v1/` موثقة في `openapi.yaml`.

## خريطة الشاشات إلى النقاط (Web screens → endpoints)

شاشات تطبيق الويب (`ScreenId` في `apps/web/src/components/chrome.tsx`) والنقاط التي يستدعيها كل منها. كل استدعاءات العميل تمر عبر `apiFetch` في `apps/web/src/api/client.ts` الذي يضيف بادئة `/api/v1`، والتحميل الكسول لكل شاشة معرَّف في `SCREEN_NEEDS` في `apps/web/src/App.tsx`.

| الشاشة | النقاط (كلها تحت `/api/v1`) |
| --- | --- |
| إقلاع التطبيق (كل جلسة) | `GET /me`, `GET /projects`, `GET /conversations`, `GET /notifications`, `GET /auth/session-state` |
| المصادقة (AuthScreen) | `POST /auth/register`, `POST /auth/session`, `POST /auth/register/code`, `GET /auth/google/start`, `POST /auth/google/exchange`, `POST /auth/password-reset/request`, `POST /auth/password-reset/confirm` |
| المحادثات (conversations) | `GET/POST /conversations`, `GET/POST /conversations/{id}/messages`, `POST /conversations/{id}/read`, `POST /conversations/{id}/pin`, `GET /conversations/search`, `POST /skills/from-conversation` |
| لوحة التحكم (dashboard) | `GET /tasks`, `GET /agents/instances`, `GET /approvals`, `GET /budgets`, `GET /audit/events` |
| المشاريع (projects) | `GET/POST /projects`, `GET/PATCH/DELETE /projects/{id}` |
| المهام (tasks) | `GET/POST /tasks`, `POST /tasks/plan`, `POST /tasks/{id}/cancel`, `POST /tasks/{id}/retry`, `GET /tasks/{id}/tree`, `POST /tasks/{id}/review`, `GET/POST /task-templates` |
| الوكلاء (agents) | `GET /agents/catalog`, `GET/POST /agents/instances` |
| الذاكرة (memory) | `GET /memory/search`, `GET/POST /memory/items`, `PATCH/DELETE /memory/items/{id}`, `POST /memory/items/{id}/approve`, `POST /memory/items/{id}/revise` |
| المعرفة (knowledge) | `GET /knowledge/search`, `GET/POST /documents`, `GET/DELETE /documents/{id}` |
| الأدوات والموافقات (toolsApprovals) | `GET /tools`, `GET /approvals`, `POST /approvals/{id}/decision` |
| الميزانيات والاستخدام (budgets) | `GET /budgets`, `GET /usage`, `GET /usage/series`, `GET /usage/forecast`, `GET /usage/outlook` |
| الأمن (soc) | `GET /soc/assets`, `GET /soc/events`, `GET /soc/rules`, `GET /soc/incidents`, `POST /soc/incidents/{id}/propose-response`, `PATCH /soc/incidents/{id}/status`, `POST /soc/responses/{id}/execute` |
| الحساب والإشعارات والإدارة والتدقيق والتفضيلات | `GET /audit/events`, `GET /devices`, `GET /integrations`, `GET /skills`, `POST /notifications/{id}/read`, `GET/POST /admin/invites`, `POST /admin/invites/{id}/revoke`, `POST /devices/enroll`, `POST /skills/{id}/activate` |
| لوحتا الأجهزة (الإقران والأوامر) | `GET /devices/pairing-status`, `POST /devices/{id}/pairing-code`, `POST /devices/{id}/revoke`, `GET/POST /devices/{id}/commands`, `GET /device-commands/allowlist`, `POST /device-commands/{id}/decision` |
| لوحة التكاملات | `GET /integrations`, `DELETE /integrations/{id}`, `POST /integrations/{id}/revoke` |
| الدليل والدعم (guide, support) | `GET /support-contact` |

## Review notes (2026-12-05)

مقارنة هذا الملف مع `docs/API_ENDPOINTS.generated.md` (الملف المولَّد من تطبيق FastAPI، للقراءة فقط) بتاريخ 2026-12-05. لم يُغيَّر أي محتوى أعلاه؛ هذه الملاحظات إضافة فقط.

- الملف المولَّد يحوي 132 صف عملية في 106 مسارات، مع أن ترويسته تقول 130 عملية؛ الترويسة قديمة بمقدار عمليتين، ولم تُصحَّح هنا لأن الملف المولَّد للقراءة فقط ويُعاد توليده من المصدر.
- هذا الملف يذكر 25 مسارًا و32 عملية. مسار `/api/v1/health/live` مذكور دون تحديد الطريقة، لذلك صف `GET` الخاص به يظهر في القائمة أدناه.
- عمليات في الملف المولَّد وليست في هذا الملف: 100 عملية في 83 مسارًا، مدرجة أدناه بنفس صياغة الملف المولَّد.
- عمليات في هذا الملف وليست في الملف المولَّد: لا شيء؛ كل مسار مذكور هنا موجود في الملف المولَّد.
- عنوان الملف يقول «36 مسارًا» بينما القائمة فيه تذكر 25 مسارًا؛ الرقم بقي كما هو ولم يُغيَّر، ويحتاج تأكيدًا من القائد عن المقصود به.
- ملاحظة الملف عن `openapi.yaml` تقول 175 مسارًا بتاريخ 2026-12-05، بينما الفحص المباشر لـ `openapi.yaml` في اليوم نفسه يجد 176 مسارًا؛ الرقم بقي كما هو لأنه مؤرَّخ، والفرق مسار واحد قد يكون أُضيف بعد ذلك التاريخ أو ناتجًا عن طريقة عد مختلفة.
- الملف المولَّد نفسه متأخر عن `openapi.yaml`: 70 مسارًا في المواصفة ليست في الملف المولَّد. هذا خارج نطاق هذه المهمة (الملف المولَّد للقراءة فقط، وإعادة توليده من اختصاص القائد)، ويُذكر هنا فقط حتى لا يُفهم أن القائمة أدناه كاملة عن المواصفة.

### عمليات في الملف المولَّد وليست في هذا الملف

#### Admin

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/admin/accounts` | List registered accounts (lockdown allowlist only) |
| DELETE | `/api/v1/admin/accounts/{user_id}` | Delete an account and its memberships (lockdown allowlist only) |
| GET | `/api/v1/admin/email-log` | Recent transactional email deliveries (lockdown allowlist only) |
| POST | `/api/v1/admin/gmail/send` | Send an email via the owner's Gmail connection (lockdown allowlist only) |
| GET | `/api/v1/admin/health` | Platform health snapshot (lockdown allowlist only) |
| GET | `/api/v1/admin/invites` | List invite codes (owner only) |
| POST | `/api/v1/admin/invites` | Create an invite code (owner only) |
| POST | `/api/v1/admin/invites/{invite_id}/revoke` | Revoke an invite code (owner only) |

#### Agents

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/agents/catalog` | List specialized agents catalog |
| GET | `/api/v1/agents/presets` | List agent role presets |
| POST | `/api/v1/agents/presets/{role}/clone` | Clone a role preset into a draft agent definition |

#### Analytics

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/analytics/config` | Public browser analytics configuration |

#### Audit

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/audit/events` | List audit events |

#### Auth

| Method | Path | Summary |
|---|---|---|
| POST | `/api/v1/auth/email-code/request` | Request a one-time email sign-in code |
| POST | `/api/v1/auth/email-code/verify` | Sign in with a one-time email code |
| GET | `/api/v1/auth/google/callback` | Google redirect target: sign in or sign up, then hand off to the web app |
| POST | `/api/v1/auth/google/callback` | Finish Sign in with Google |
| POST | `/api/v1/auth/google/exchange` | Trade the one-time Google hand-off ticket for a session |
| GET | `/api/v1/auth/google/start` | Start Sign in with Google |
| POST | `/api/v1/auth/password-reset/confirm` | Set a new password using a reset token |
| POST | `/api/v1/auth/password-reset/request` | Request a password reset link |
| POST | `/api/v1/auth/register/code` | Email a verification code for invite registration |

#### Contacts

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/contacts` | List the caller's contacts |
| POST | `/api/v1/contacts` | Add a contact |
| PATCH | `/api/v1/contacts/{contact_id}` | Update a contact |
| DELETE | `/api/v1/contacts/{contact_id}` | Delete a contact |

#### Conversations

| Method | Path | Summary |
|---|---|---|
| POST | `/api/v1/chat/attachments` | Upload an image for a chat message |
| GET | `/api/v1/chat/attachments/{attachment_id}` | Download a chat image |
| POST | `/api/v1/chat/transcribe` | Transcribe a voice note to text |
| POST | `/api/v1/chat/tts` | Speak text aloud (WAV audio) |
| GET | `/api/v1/conversations/search` | Search conversations by title and content |
| PATCH | `/api/v1/conversations/{conversation_id}` | Rename conversation |
| DELETE | `/api/v1/conversations/{conversation_id}` | Delete conversation and its messages |
| POST | `/api/v1/conversations/{conversation_id}/read` | Mark a conversation read for the current user |

#### Device

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/device/commands` | Device polls its queued commands (device token only) |
| POST | `/api/v1/device/commands/{command_id}/result` | Device reports a command result (device token only) |

#### Devices

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/device-commands/allowlist` | List allowlisted device command kinds |
| POST | `/api/v1/device-commands/{command_id}/decision` | Approve or reject an approval-gated command |
| GET | `/api/v1/devices` | List enrolled devices |
| POST | `/api/v1/devices/enroll` | Enroll device |
| POST | `/api/v1/devices/pair` | Exchange a pairing code for a commands-only device token |
| GET | `/api/v1/devices/pairing-status` | Pairing state per device |
| GET | `/api/v1/devices/{device_id}/commands` | List commands for a device |
| POST | `/api/v1/devices/{device_id}/commands` | Queue a command for a paired device |
| POST | `/api/v1/devices/{device_id}/pairing-code` | Create one-time device pairing code |
| POST | `/api/v1/devices/{device_id}/revoke` | Revoke a device and its token |

#### Documents

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/documents` | List documents |
| POST | `/api/v1/documents` | Register document |
| POST | `/api/v1/documents/upload` | Upload, validate, and index document |
| GET | `/api/v1/documents/{document_id}` | Get document status |
| DELETE | `/api/v1/documents/{document_id}` | Delete document and all derived chunks/embeddings |

#### Health

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/health/live` | Liveness check |
| GET | `/api/v1/health/ready` | Readiness check |
| GET | `/api/v1/public/status` | Public platform status (freeze notice) |

#### Integrations

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/integrations` | List integrations |
| POST | `/api/v1/integrations` | Connect integration |
| POST | `/api/v1/integrations/callback` | Complete OAuth 2.0 callback and store encrypted tokens |
| POST | `/api/v1/integrations/connect` | Start OAuth 2.0 + PKCE authorization flow |
| GET | `/api/v1/integrations/google/callback` | Browser landing endpoint for the Google OAuth consent redirect |
| GET | `/api/v1/integrations/providers` | List supported OAuth 2.0 providers and allowed scopes |
| DELETE | `/api/v1/integrations/{integration_id}` | Revoke integration |
| POST | `/api/v1/integrations/{integration_id}/revoke` | Revoke OAuth tokens and disconnect integration |

#### Knowledge

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/knowledge/search` | Hybrid semantic and keyword search across documents and memory |
| GET | `/api/v1/knowledge/citations` | Document passages for a question, with the full source chunk (query required; optional document_id and limit) |

#### Memory

| Method | Path | Summary |
|---|---|---|
| POST | `/api/v1/memory/auto-curate` | Auto-curate pending memory candidates |
| GET | `/api/v1/memory/export` | Export my memory as JSON |
| PATCH | `/api/v1/memory/items/{item_id}` | Update or merge memory item |

#### Notifications

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/notifications` | List notifications |
| POST | `/api/v1/notifications/read-all` | Mark all of the caller's notifications read |
| POST | `/api/v1/notifications/{notification_id}/read` | Mark notification read |

#### Observability

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/metrics` | Get runtime orchestration metrics |
| GET | `/api/v1/metrics/prometheus` | Prometheus text exposition metrics |

#### SOC

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/soc/assets` | List authorized security monitoring assets |
| POST | `/api/v1/soc/assets` | Register authorized asset with ownership/authorization proof |
| DELETE | `/api/v1/soc/assets/{asset_id}` | Revoke asset monitoring authorization |
| GET | `/api/v1/soc/events` | List normalized security events |
| POST | `/api/v1/soc/events` | Ingest and normalize security event for authorized asset |
| GET | `/api/v1/soc/incidents` | List correlated security incidents |
| POST | `/api/v1/soc/incidents` | Run SOC Agent correlation on verified asset events |
| POST | `/api/v1/soc/incidents/{incident_id}/propose-response` | Propose incident response action gated by human approval |
| PATCH | `/api/v1/soc/incidents/{incident_id}/status` | Update security incident lifecycle status |
| POST | `/api/v1/soc/responses/{response_id}/execute` | Execute human-approved incident response action |
| GET | `/api/v1/soc/rules` | List defensive detection rules |
| POST | `/api/v1/soc/rules` | Create versioned detection rule |

#### Skills

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/skills` | List skills |
| POST | `/api/v1/skills` | Propose skill |
| GET | `/api/v1/skills/{skill_id}` | Get skill details and manifest |
| PATCH | `/api/v1/skills/{skill_id}` | Update skill manifest or disable skill |
| DELETE | `/api/v1/skills/{skill_id}` | Disable/delete skill |
| POST | `/api/v1/skills/{skill_id}/activate` | Approve and activate skill |
| POST | `/api/v1/skills/{skill_id}/execute` | Execute published skill inside isolated sandbox |
| POST | `/api/v1/skills/{skill_id}/publish` | Publish tested/approved skill |
| GET | `/api/v1/skills/{skill_id}/runs` | List skill execution history |
| POST | `/api/v1/skills/{skill_id}/test` | Run static security check and sandbox test on skill |
| GET | `/api/v1/skills/{skill_id}/versions` | List versions for skill name |

#### Tasks

| Method | Path | Summary |
|---|---|---|
| POST | `/api/v1/tasks/plan` | Parse natural-language intent and generate execution plan |
| POST | `/api/v1/tasks/{task_id}/retry` | Retry a failed/expired/cancelled task |

#### Tools

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/tools` | List registered tools and JSON schemas |

#### Usage

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/budgets` | Get tenant budget limits and current actual spend |
| PUT | `/api/v1/budgets` | Update tenant daily and monthly budget limits |
| GET | `/api/v1/usage` | Get usage and cost records |

### المراجعة الثانية: المطابقة مع الكود (2026-12-05)

تحققٌ ثانٍ لكل سلوك يذكره هذا الملف، مقابل الكود الحي في `main` عند الأساس `3211453d` (2026-12-05). كل المسارات الـ25 المذكورة أعلاه (33 عملية) موجودة في `openapi.yaml` (176 مسارًا، 209 عمليات) وفي الكود.

- **الغلاف الموحد:** `apps/api/app/envelope.py` — `ok_response` و `error_response`؛ `SCHEMA_VERSION = "1.0"`. `request_id` مولَّد `uuid4` افتراضيًا، ويُعاد صدى `X-Request-ID` المقدَّم من العميل إن كان آمنًا (`get_request_id`، `sanitize_request_id`).
- **أكواد الأخطاء:**
  - `UNAUTHENTICATED` (401): `apps/api/app/main.py` — `ApiError(401, ...)` في مواضع عدة؛ إعادة استخدام رمز التحديث `main.py:1239`.
  - `CSRF_FAILED` (403): `apps/api/app/deps.py` — `verify_csrf_if_cookie_auth`، يقارن كعكة `ai_csrf_token` مع ترويسة `X-CSRF-Token` بـ `hmac.compare_digest`، ويُطبَّق على طلبات التعديل بمصادقة الكعكة فقط.
  - `POLICY_DENIED` (403): `apps/api/app/main.py:1110` و `main.py:1262`.
  - `NOT_FOUND` (404): `apps/api/app/agent_registry.py` و `apps/api/app/agent_definition_ops.py`، وخريطة الحالات في `main.py:332`.
  - `CONFLICT` (409): تعارض الإصدار `main.py:2335` و `memory_versions.py:78`؛ إعادة استخدام `Idempotency-Key` بحمولة مختلفة `main.py:2052`؛ موافقة منتهية الصلاحية `decide_approval` في `main.py`.
  - `VALIDATION_ERROR` (422 / 400): معالج `RequestValidationError` في `main.py:322` (422)؛ `ApiError(400, ...)` مثل منع الأسرار في الذاكرة `memory_versions.py:70`. ملاحظة: خطأ HTTP عام برمز 400 يُحوَّل إلى `BAD_REQUEST` في خريطة `main.py:332`؛ `VALIDATION_ERROR` برمز 400 يأتي من `ApiError` صريح فقط.
  - `INTERNAL_ERROR` (500): `main.py:379`؛ منع كشف التتبع في `envelope.py` (`_LEAK_PATTERNS`، `scrub_error_text`).
- **المسارات:** كل عملية من العمليات الـ33 موجودة في `openapi.yaml` وفي الكود، مثل `GET /api/v1/tasks/{task_id}` في `main.py:2667` و `decide_approval` في `main.py:4104` و `GET /api/v1/me` في `main.py:1528` و `GET /api/v1/health/live` في `main.py:441`. الصيغة `{id}` في هذا الملف اختصار متعمَّد؛ الأسماء الفعلية في الكود هي `{definition_id}` و `{instance_id}` و `{task_id}` و `{conversation_id}` و `{item_id}` و `{approval_id}`، و `scripts/check_api_reference.py` يوحّد العناصر النائبة عند التحقق.
- **سكربت التحقق:** `scripts/check_api_reference.py` يتحقق من وجود كل مسار مذكور هنا في المواصفة بعد توحيد العناصر النائبة وإضافة بادئة `/api/v1`؛ أُعيد تنفيذ منطقه يدويًا على الأساس نفسه فوجد كل المسارات الـ25 موجودة، ولا مسار مذكور هنا غائب عن المواصفة.
- **التصحيحات في هذه المراجعة:** عنوان المجموعات صُحِّح من 36 إلى 25 مسارًا (33 عملية) بعد العدّ من القائمة نفسها؛ وعدد مسارات `openapi.yaml` صُحِّح من 175 إلى 176 (209 عمليات) بعد العدّ المباشر لملف YAML. ملاحظة الدفعة 4 التي تركت الرقم 36 بانتظار تأكيد القائد ما زالت في الأعلى؛ إن قصد القائد بالـ36 عددًا آخر غير مسارات القائمة، فليُبيّن المقصود.
- **الملف المولَّد:** `docs/API_ENDPOINTS.generated.md` يحوي 132 عملية في 106 مسارات عند هذا الأساس، وترويسته ما زالت تقول 130 عملية؛ الملف للقراءة فقط ولم يُصحَّح هنا.
- **أصناف التحكم بالهاتف:** `apps/api/app/device_command_policy.py` — `COMMAND_ALLOWLIST` فيها 17 صنفًا (`device.ping` و `device.sync` و `device.locate` و `notifications.read` و `messages.read` و `messages.send` و `calls.place` و `calls.end` و `payments.initiate` و `payments.status` و `device.open_app` و `device.notify` و `device.torch` و `device.vibrate` و `device.clipboard_set` و `device.open_url` و `device.ring`)، والأصناف الحساسة (`messages.*` و `calls.*` و `payments.*`) تتطلب موافقة بشرية (`APPROVAL_PREFIXES`). هذا الملف لا يسرد الأصناف، فسطر الأجهزة العام و `openapi.yaml` يغطيانها، ولا تغيير مطلوبًا هنا. ترويسة CSP Report-Only في `render.yaml` خاصة باستضافة الويب وليست سلوكًا من API، فلا أثر لها على هذا الملف.

## Reconciliation (2026-12-05, tasks 329/330)

**Task 329 (add the 15 missing routes):** تحقّق العدّ المباشر من عدم وجود مسارات ناقصة تُضاف. كل مسار في `docs/API_ENDPOINTS.generated.md` موجود أصلًا في هذا الملف: 25 مسارًا في القائمة المنتقاة أعلاه، و81 مسارًا في قائمة الفجوة المؤرخة 2026-12-05 أدناه (106 من 106، بمطابقة بعد توحيد العناصر النائبة `{id}`/`{definition_id}`... وإضافة بادئة `/api/v1`). رقم «15» في نص المهمة لا يقابل أي فرق قابل للإعادة في الملفات الحالية؛ الفجوة الحقيقية كانت في تقادم الملف المولَّد نفسه (انظر أدناه). لم تُضف مسارات لأنه لا شيء يُضاف.

**Task 330 (reconcile 130 / 132 / 36 / 25):** الأرقام بعد الفحص المباشر:

- **130**: ترويسة الملف المولَّد القديمة؛ متقادمة مرتين (لا تطابق صفوف ملفها ولا التطبيق). **خاطئة.**
- **132**: صفوف الملف المولَّد القديم (106 مسارات)؛ كان صحيحًا لذلك الملف لكنه متأخر عن التطبيق بـ77 عملية. **متقادم.**
- **36**: عنوان قديم لقائمة المسارات المنتقاة؛ صُحِّح سابقًا إلى 25 (انظر ملاحظة المراجعة أعلاه). **خاطئ تاريخيًا، مُصحَّح.**
- **25**: مسارات القائمة المنتقاة في هذا الملف (32 عملية محددة الطريقة، و `/api/v1/health/live` مذكور دون طريقة). **صحيح لنطاق هذا الملف.**
- **الرقم الصحيح للتطبيق اليوم: 209 عمليات في 176 مسارًا** (عدّ مباشر من `openapi.yaml` ومن `app.openapi()`).

**الإجراء:** أُعيد توليد `docs/API_ENDPOINTS.generated.md` بـ `scripts/gen_api_reference.py` (التوليد من التطبيق الحي هو الطريقة الموثقة لتصحيحه؛ التحرير اليدوي ممنوع بترويسته). الملف الآن يقول 209 عمليات في 176 مسارًا ويطابق `openapi.yaml`. بهذا بطلت ملاحظات المراجعات السابقة المؤرخة عن ترويسة 130 وعن تأخر الملف المولَّد بـ70 مسارًا عن المواصفة، وتبقى مؤرشفة بتاريخها. قائمة الفجوة أدناه (عمليات في الملف المولَّد وليست في هذا الملف) أُعدت على أساس الملف المولَّد القديم؛ بعد إعادة التوليد يغطي الملف المولَّد كامل المواصفة، وسياسة هذا الملف تبقى: الغلاف والأكواد + 25 مسارًا منتقاة، والقائمة الكاملة في الملف المولَّد و `openapi.yaml`.

**تحقق:** `python scripts/check_api_reference.py` → OK (كل مسار مذكور هنا موجود في المواصفة).
