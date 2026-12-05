# مرجع عقود API الموحد (A30 AI Executive v1)

- **الملف المولد:** `openapi.yaml` (OpenAPI 3.1.0)
- **المسار الأساسي:** `/api/v1`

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

## مجموعات المسارات الموثقة (36 مساراً)
- **Health:** `GET /api/v1/livez`, `GET /api/v1/readyz` (and `/api/v1/health/live`). The full route list is `openapi.yaml` (175 paths on 2026-12-05); this file only describes the envelope and error codes. `python scripts/check_api_reference.py` verifies every path mentioned here exists in the spec.
- **Auth:** `POST /auth/register`, `POST /auth/session`, `POST /auth/refresh`, `POST /auth/logout`, `GET /me`
- **Projects:** `GET/POST /projects`, `GET/PATCH/DELETE /projects/{project_id}`
- **Agents:** `GET/POST /agents/definitions`, `POST /agents/definitions/{id}/approve`, `GET/POST /agents/instances`, `POST /agents/instances/{id}/stop`
- **Tasks:** `GET/POST /tasks`, `GET /tasks/{id}`, `POST /tasks/{id}/cancel`
- **Conversations:** `GET/POST /conversations`, `GET/POST /conversations/{id}/messages`
- **Memory:** `GET /memory/search`, `POST /memory/items`, `POST /memory/items/{id}/approve`, `DELETE /memory/items/{id}`
- **Approvals:** `GET /approvals`, `POST /approvals/{id}/decision`
- **Devices / Documents / Skills / Integrations / Usage / Notifications / Audit:** مسارات كاملة تحت `/api/v1/` موثقة في `openapi.yaml`.
