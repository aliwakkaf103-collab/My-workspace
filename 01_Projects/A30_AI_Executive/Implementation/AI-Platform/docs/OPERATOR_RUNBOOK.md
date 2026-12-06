# دليل المشغّل (Operator Runbook) - A30 AI Executive

> **ملاحظة 2026-12-03:** فحص الجاهزية اليومي في GitHub Actions هو الموجود فقط، لكن Actions تفشل على مستوى الحساب منذ 2026-11-30، فلا مراقبة خارجية تعمل فعليًا حتى يُختار مسار CI. البوابة المحلية `scripts/pre_push_gate.sh` هي الفحص المعتمد. الحالة الفعلية في `../../AI_STATE.md`.


آخر مراجعة: 2026-12-02. هذا الدليل يغطي التشغيل اليومي فقط. النسخ الاحتياطي والاستعادة في `DISASTER_RECOVERY.md`، والنشر في `PRODUCTION_DEPLOYMENT_GUIDE.md`.
كل أمر وكل متغير بيئة هنا موجود في الكود الحالي (يتحقق منه اختبار `tests/unit/test_operator_runbook_j04.py`).

> **تحديث 2026-12-05 (مساءً):** خدمات Render معلّقة (الفوترة)، فالعناوين أدناه لا تعمل حاليًا. نسخة Railway المرآة تشغّل بناءً من `main` عند `2efebbd0` (أُعيد نشرها 16:43 +03، الـ API فقط بلا worker). عنوانها في لوحة Railway وليس في المستودع. المصدر: `PROJECT_STATUS.md`. أما `main` اللاحق فلا يعمل على أي منصة. تفاصيل الإقلاع في قسم «المرآة وإقلاع Neon» أدناه.

## العناوين

- الواجهة: https://a30-ai-executive.pages.dev (Cloudflare Pages، وتمرّر `/api` إلى الخادم)
- الـ API: مرآة Railway ما دام Render موقوفًا للفوترة (عنوانه في لوحة Railway عند المالك؛ التفاصيل في `MIRROR_HOSTING_RUNBOOK.md`). عنوانا Render القديمان موقوفان.
- الاستضافة مجانية. إن تأخر أول تحميل فانتظر ثواني وحدّث الصفحة مرة واحدة.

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
| `A30_WORKER_DISABLED` | `true` يشغّل الـ API وحده بلا worker وبلا رد 503 للصيانة (للمضيفات الصغيرة والمرآة). `A30_MAINTENANCE_MODE` يوقف الـ worker أيضًا لكن الـ API يردّ بـ `MAINTENANCE_MODE`. المصدر: `apps/api/render_entrypoint.py` |
| `A30_NEON_MIGRATION_URL` | رابط Neon. إن وُجد، تقلع الخدمة منه (انظر القسم أدناه) |
| `A30_REQUIRE_REGISTRATION_CODE` | اشتراط رمز دعوة عند التسجيل |
| `A30_MEMORY_AUTOCURATE` | التصفية التلقائية للذاكرة |
| `MODEL_PROVIDER` | مزود النموذج (`gemini` على الإنتاج) |
| `CORS_ALLOWED_ORIGINS` | الأصول المسموحة للمتصفح |

تغيير أي متغير على المنصة يعيد تشغيل الخدمة. لا تضع مفاتيح سرية في المستودع ولا في المحادثات؛ ضعها في لوحة Render فقط.

## المرآة وإقلاع Neon

مصدر هذا القسم: `apps/api/render_entrypoint.py` (نقطة دخول الحاوية) و`infra/backup/migrate_render_to_neon.py`.

- **بدون worker:** على Railway ضع `A30_WORKER_DISABLED=true`. تعمل الـ API فقط، فلا تُعالَج المهام الخلفية في الطابور حتى يُشغَّل worker. بقية النقاط (`livez`، `readyz`) تعمل كالمعتاد.
- **الإقلاع من Neon:** إن ضُبط `A30_NEON_MIGRATION_URL` تفحص نقطة الدخول جدول `a30_migration_control.migration_state` في Neon. إن كان آخر سجل `completed` ومصدره `a30_ai_platform_db`، تقلع الخدمة من Neon مباشرة وتتجاوز قاعدة Render (قد تكون منتهية أو غائبة)، ولا يلزم `MIGRATION_DATABASE_URL`.
- **أول مرة (لا علامة اكتمال):** يجب أن يكون `MIGRATION_DATABASE_URL` رابط PostgreSQL صحيحًا لقاعدة Render، وتُنقل البيانات إلى Neon ثم تقلع الخدمة منه. إن كانت قاعدة Render غير متاحة والعلامة غائبة، يتوقف الإقلاع برسالة خطأ.
- **بعد اختيار القاعدة:** يشغّل `alembic upgrade head` بحساب المالك، ثم تعمل الخدمة بحساب `ai_app_user` وكلمة المرور من `POSTGRES_APP_PASSWORD` (24 حرفًا على الأقل). بدون `A30_NEON_MIGRATION_URL` يلزم أيضًا `DB_HOST` و`DB_NAME`.
- **ما لم يُتحقق منه هنا:** إعدادات لوحة Railway نفسها، واسم الخدمة، ومتغيراتها الفعلية. لم تُقرأ من المستودع. لا تُسجَّل أسرار في أي ملف.

## مهام شائعة

1. **تفعيل/إلغاء التجميد:** غيّر `A30_LOCKDOWN` ثم انتظر إعادة التشغيل، وتحقق: `GET /api/v1/public/status`.
2. **نشر يدوي:** من لوحة Render، أو `RENDER_API_KEY=... python scripts/render_deploy.py --service srv-XXXX` (يطبع الطلب فقط؛ أضف `--go` للتنفيذ). مسار H02.
3. **نسخة احتياطية يدوية للبيانات (JSON):** `python scripts/backup_export.py backup.json` (مسار H07). لا تُصدّر كلمات المرور ولا الرموز. للنسخ الكامل لقاعدة البيانات راجع `DISASTER_RECOVERY.md`.
4. **فحص الهجرات قبل النشر:** `python scripts/migration_dryrun_check.py` (مسار H06).
5. **تشغيل الاختبارات كلها (كل ملف بعملية مستقلة):** `bash scripts/run_tests_isolated.sh` مع ضبط `PYTHONPATH` ليشمل `apps/api` و`apps/worker` و`packages/*`، أو `python scripts/run_tests_isolated.py` (H09).
   - بديل مقسّم لبيئة بحد زمني قصير للأمر: `bash scripts/run_unit_sharded.sh 4 0` ثم `1` و`2` و`3` (كل أمر يشغّل ربع الملفات بعملية مستقلة لكل ملف، ويطبع سطر SUMMARY ويرجع رمز خروج غير صفري عند أي فشل). المتغير `JOBS` يحدد عدد الملفات المتوازية.

## عند حدوث مشكلة

- الموقع لا يفتح أو بطيء جدًا: انتظر دقيقة (استيقاظ الخطة المجانية) ثم جرّب `livez`.
- `readyz` يفشل: افتح سجلات الخدمة على المنصة الحالية (Railway للمرآة) وابحث عن خطأ قاعدة البيانات. قاعدة Render المجانية لها تاريخ انتهاء (انظر `DISASTER_RECOVERY.md`).
- مستخدم لا يستطيع التسجيل: تأكد أن التجميد مغلق، وأن رمز الدعوة والرمز المرسل بالبريد صحيحان.
- بريد التحقق لا يصل: راجع سجل الإرسال (لوحة الأمان إن كانت متاحة) وإعدادات `SMTP_*` على Render.
- اشتباه بتسريب مفتاح: دوّره فورًا في مزوّده ثم حدّث المتغير على Render. فحص الدفع `scripts/secret_scan.py` (مسار I03) يساعد على منع إدخال الأسرار في المستودع.

## ما لا يغطيه هذا الدليل

لا توجد مراقبة مستمرة أو إنذارات فورية؛ فحص GitHub Actions اليومي (`a30-uptime-monitor.yml`) هو الموجود. لا تعتبر الأرقام المستهدفة في `DISASTER_RECOVERY.md` محققة.
