# دليل المشغّل (Operator Runbook) - A30 AI Executive

> **ملاحظة 2026-12-03:** فحص الجاهزية اليومي في GitHub Actions هو الموجود فقط، لكن Actions تفشل على مستوى الحساب منذ 2026-11-30، فلا مراقبة خارجية تعمل فعليًا حتى يُختار مسار CI. البوابة المحلية `scripts/pre_push_gate.sh` هي الفحص المعتمد. الحالة الفعلية في `AI_STATE.md`.


آخر مراجعة: 2026-12-02. هذا الدليل يغطي التشغيل اليومي فقط. النسخ الاحتياطي والاستعادة في `DISASTER_RECOVERY.md`، والنشر في `PRODUCTION_DEPLOYMENT_GUIDE.md`.
كل أمر وكل متغير بيئة هنا موجود في الكود الحالي (يتحقق منه اختبار `tests/unit/test_operator_runbook_j04.py`).

## العناوين

- الواجهة: https://ai-platform-0f4e.onrender.com
- الـ API: https://a30-ai-platform-api.onrender.com
- الخطة مجانية على Render: الخدمة تنام بعد فترة خمول، وأول طلب بعدها قد يستغرق عشرات الثواني. هذا طبيعي وليس عطلًا.

## فحص الصحة

| الفحص | المسار | المعنى |
|---|---|---|
| حياة | `GET /api/v1/livez` | العملية تعمل |
| جاهزية | `GET /api/v1/readyz` | قاعدة البيانات وبقية التبعيات جاهزة (يستعمله Render) |
| حالة عامة | `GET /api/v1/public/status` | يعكس وضع التجميد للواجهة |
| لقطة إدارية | `GET /api/v1/admin/health` | تحتاج جلسة مالك |

سكربتات جاهزة (من مجلد `AI-Platform`):

```
python scripts/postdeploy_smoke.py                 # فحوص بعد النشر بدون تسجيل دخول
A30_SMOKE_EMAIL=... A30_SMOKE_PASSWORD=... python scripts/smoke_with_auth.py   # مع تسجيل دخول
python scripts/coldstart_probe.py                  # قياس زمن الاستيقاظ
```

(`smoke_with_auth.py` و`coldstart_probe.py` يصلان مع المسارات H01 وH03؛ إن لم يكونا في نسختك بعد فاستعمل الأول فقط.)

## مفاتيح التشغيل (متغيرات البيئة على Render)

| المتغير | الأثر |
|---|---|
| `A30_LOCKDOWN` | `true` يغلق التسجيل لغير القائمة المسموحة (رد 403 `REGISTRATION_CLOSED`) ويفعّل شريط التجميد في الواجهة |
| `A30_LOCKDOWN_ALLOWED_EMAILS` | البريد المسموح له أثناء التجميد |
| `A30_MAINTENANCE_MODE` | `true` يجعل الـ API يردّ بخطأ `MAINTENANCE_MODE` |
| `A30_REQUIRE_REGISTRATION_CODE` | اشتراط رمز دعوة عند التسجيل |
| `A30_MEMORY_AUTOCURATE` | التصفية التلقائية للذاكرة |
| `MODEL_PROVIDER` | مزود النموذج (`gemini` على الإنتاج) |
| `CORS_ALLOWED_ORIGINS` | الأصول المسموحة للمتصفح |

تغيير أي متغير على Render يعيد تشغيل الخدمة. لا تضع مفاتيح سرية في المستودع ولا في المحادثات؛ ضعها في لوحة Render فقط.

## مهام شائعة

1. **تفعيل/إلغاء التجميد:** غيّر `A30_LOCKDOWN` ثم انتظر إعادة التشغيل، وتحقق: `GET /api/v1/public/status`.
2. **نشر يدوي:** من لوحة Render، أو `RENDER_API_KEY=... python scripts/render_deploy.py --service srv-XXXX` (يطبع الطلب فقط؛ أضف `--go` للتنفيذ). مسار H02.
3. **نسخة احتياطية يدوية للبيانات (JSON):** `python scripts/backup_export.py backup.json` (مسار H07). لا تُصدّر كلمات المرور ولا الرموز. للنسخ الكامل لقاعدة البيانات راجع `DISASTER_RECOVERY.md`.
4. **فحص الهجرات قبل النشر:** `python scripts/migration_dryrun_check.py` (مسار H06).
5. **تشغيل الاختبارات كلها (كل ملف بعملية مستقلة):** `bash scripts/run_tests_isolated.sh` مع ضبط `PYTHONPATH` ليشمل `apps/api` و`apps/worker` و`packages/*`، أو `python scripts/run_tests_isolated.py` (H09).
   - بديل مقسّم لبيئة بحد زمني قصير للأمر: `bash scripts/run_unit_sharded.sh 4 0` ثم `1` و`2` و`3` (كل أمر يشغّل ربع الملفات بعملية مستقلة لكل ملف، ويطبع سطر SUMMARY ويرجع رمز خروج غير صفري عند أي فشل). المتغير `JOBS` يحدد عدد الملفات المتوازية.

## عند حدوث مشكلة

- الموقع لا يفتح أو بطيء جدًا: انتظر دقيقة (استيقاظ الخطة المجانية) ثم جرّب `livez`.
- `readyz` يفشل: افتح سجلات الخدمة على Render وابحث عن خطأ قاعدة البيانات. قاعدة Render المجانية لها تاريخ انتهاء (انظر `DISASTER_RECOVERY.md`).
- مستخدم لا يستطيع التسجيل: تأكد أن التجميد مغلق، وأن رمز الدعوة والرمز المرسل بالبريد صحيحان.
- بريد التحقق لا يصل: راجع سجل الإرسال (لوحة الأمان إن كانت متاحة) وإعدادات `SMTP_*` على Render.
- اشتباه بتسريب مفتاح: دوّره فورًا في مزوّده ثم حدّث المتغير على Render. فحص الدفع `scripts/secret_scan.py` (مسار I03) يساعد على منع إدخال الأسرار في المستودع.

## ما لا يغطيه هذا الدليل

لا توجد مراقبة مستمرة أو إنذارات فورية؛ فحص GitHub Actions اليومي (`a30-uptime-monitor.yml`) هو الموجود. لا تعتبر الأرقام المستهدفة في `DISASTER_RECOVERY.md` محققة.
