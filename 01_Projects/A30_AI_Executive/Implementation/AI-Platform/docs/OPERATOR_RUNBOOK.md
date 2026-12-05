# دليل المشغّل (Operator Runbook) - A30 AI Executive

> **ملاحظة 2026-12-03:** فحص الجاهزية اليومي في GitHub Actions هو الموجود فقط، لكن Actions تفشل على مستوى الحساب منذ 2026-11-30، فلا مراقبة خارجية تعمل فعليًا حتى يُختار مسار CI. البوابة المحلية `scripts/pre_push_gate.sh` هي الفحص المعتمد. الحالة الفعلية في `../../AI_STATE.md`.


آخر مراجعة: 2026-12-02. هذا الدليل يغطي التشغيل اليومي فقط. النسخ الاحتياطي والاستعادة في `DISASTER_RECOVERY.md`، والنشر في `PRODUCTION_DEPLOYMENT_GUIDE.md`.
كل أمر وكل متغير بيئة هنا موجود في الكود الحالي (يتحقق منه اختبار `tests/unit/test_operator_runbook_j04.py`).

> **تحديث 2026-12-05 (مساءً):** خدمات Render معلّقة (الفوترة)، فالعناوين أدناه لا تعمل حاليًا. نسخة Railway المرآة تشغّل بناءً من `main` عند `2efebbd0` (أُعيد نشرها 16:43 +03، الـ API فقط بلا worker). عنوانها في لوحة Railway وليس في المستودع. المصدر: `PROJECT_STATUS.md`. أما `main` اللاحق فلا يعمل على أي منصة. تفاصيل الإقلاع في قسم «المرآة وإقلاع Neon» أدناه.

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

## Review notes (2026-12-05)

مراجعة وضوح وروابط مكسورة للملف فقط؛ لم يُعَد كتابة المحتوى. الأساس: `main` عند `68c3855` (2026-12-05). كل الروابط والسكربتات أدناه فُحصت حيًا على ذلك الأساس ما لم يُذكر خلاف ذلك.

### روابط مكسورة

- `AI_STATE.md` (المذكور في ملاحظة 2026-12-03): مكسور كما هو مكتوب من مجلد `AI-Platform` — غير موجود في جذر `AI-Platform` ولا في `docs/` (HTTP 404 في الموقعين). الملف موجود حيًا في `01_Projects/A30_AI_Executive/AI_STATE.md` (HTTP 200)، أي مستويان فوق `AI-Platform`. المسار الصحيح من هذا الملف هو `../../AI_STATE.md`.
- كل المراجع الأخرى سليمة حيًا (HTTP 200): `DISASTER_RECOVERY.md`، و`PRODUCTION_DEPLOYMENT_GUIDE.md`، و`scripts/pre_push_gate.sh`، و`scripts/postdeploy_smoke.py`، و`scripts/smoke_with_auth.py`، و`scripts/coldstart_probe.py`، و`scripts/render_deploy.py`، و`scripts/backup_export.py`، و`scripts/migration_dryrun_check.py`، و`scripts/run_tests_isolated.sh`، و`scripts/run_tests_isolated.py`، و`scripts/run_unit_sharded.sh`، و`scripts/secret_scan.py`، و`tests/unit/test_operator_runbook_j04.py`، و`.github/workflows/a30-uptime-monitor.yml`.
- النقاط الحية فُحصت 2026-12-05: `livez` 200، و`readyz` 200 (الحالة `ready`، وقاعدة البيانات `ok`)، و`public/status` 200، والواجهة `https://ai-platform-0f4e.onrender.com` 200.

### تحقق من الادعاءات

- ادعاء "كل أمر وكل متغير بيئة هنا موجود في الكود الحالي (يتحقق منه اختبار `tests/unit/test_operator_runbook_j04.py`)": صحيح جزئيًا. الاختبار يستخرج متغيرات البيئة من نص الدليل ويتحقق من وجود كل منها في `apps/**/*.py` أو `render.yaml`، ويتحقق من نقاط `GET /api/v1/*` مقابل مسارات التطبيق؛ لكنه يتحقق من وجود سكربتين فقط (`postdeploy_smoke.py` و`run_tests_isolated.sh`)، أما سكربتات مسارات H/I فتعليق الاختبار نفسه يقول إنها "تصل مع فروعها". تحققتُ منها حيًا بشكل مستقل: كلها موجودة على الأساس `68c3855`، ومنها `smoke_with_auth.py` و`coldstart_probe.py` — فجملة "إن لم يكونا في نسختك بعد فاستعمل الأول فقط" أصبحت قديمة، لكنها تُركت كما هي في النص.
- "فحص الجاهزية اليومي في GitHub Actions": صحيح — جدول سير العمل `a30-uptime-monitor.yml` هو `23 5 * * *` (مرة يوميًا). ملاحظة عرضية: `DISASTER_RECOVERY.md` (سطر 26) ما زال يصفه بأنه فحص "كل ست ساعات"؛ هذا خطأ في ذلك الملف لا في هذا الدليل، ولم يُغيَّر هنا.
- "آخر مراجعة: 2026-12-02": أقدم من ملاحظة 2026-12-03 في أعلى الملف؛ تاريخ المراجعة قديم.
- "Actions تفشل على مستوى الحساب منذ 2026-11-30": لم يُتحقق منه بشكل مستقل في هذه المراجعة (لا فحص لواجهة Actions)؛ تُرك كما هو مكتوب.
- إحالتا `DISASTER_RECOVERY.md` صحيحتان: قاعدة Render المجانية لها تاريخ انتهاء (`2026-12-24T14:15:50Z` في ذلك الملف)، وأرقام RPO/RTO المستهدفة (15 دقيقة / 30 دقيقة) أهداف تصميم لم تُقَس بعد وليست مستويات محققة.
- التنوين: أربع كلمات في النص تستخدم ترتيب ألف-ثم-تنوين (اً) بدل المعيار تنوين-ثم-ألف (ًا) حسب `apps/web/src/i18n/arCopy.test.ts`: `فعلياً` (سطر 3)، و`عطلاً` (سطر 13)، و`جداً` (سطر 59)، و`فوراً` (سطر 63). ذُكرت هنا فقط ولم تُصحَّح في النص، حسب قواعد هذه المهمة (قوائم في ملاحظات المراجعة بدل إعادة الكتابة).
- لا ذكر لكلمة `(manifest)` في هذا الملف؛ ملاحظة `sfStep2` لا تنطبق عليه.

### خطوات مكررة مع `docs/OPERATIONS_RUNBOOK.md`

القائمة الكاملة للتداخل؛ النسخة الكاملة والأحدث تفصيلًا هي في `OPERATIONS_RUNBOOK.md` حيث يُذكر:

- فحص الصحة (`livez` / `readyz` / `public/status` / `admin/health` مع `postdeploy_smoke.py`): قسم "فحص الصحة" هنا مقابل القسم 1 (خطوات 1–3) هناك.
- نوم الخطة المجانية وبطء أول طلب: "العناوين" وقسم "عند حدوث مشكلة" هنا مقابل القسم 1 خطوة 1 هناك.
- النشر اليدوي عبر `render_deploy.py`: "مهام شائعة" مهمة 2 هنا مقابل القسم 2.1 هناك (هناك أكمل: `--clear-cache`، ومكان معرّف الخدمة، وملاحظة التشغيل الجاف).
- ذكر سير عمل مراقبة الجاهزية: الملاحظة العلوية وقسم "ما لا يغطيه هذا الدليل" هنا مقابل القسم 1 خطوة 4 هناك.
- اشتباه تسريب مفتاح والتدوير: "عند حدوث مشكلة" هنا مقابل القسم 4 هناك (جدول التدوير الكامل).
- فشل `readyz` ومراجعة سجلات Render: "عند حدوث مشكلة" هنا مقابل القسم 2 هناك (قراءة السجلات).
- تغيير متغير بيئة يعيد تشغيل الخدمة: جدول "مفاتيح التشغيل" هنا مقابل مقدمة القسم 4 هناك.
- الإحالة إلى `DISASTER_RECOVERY.md` للنسخ والاستعادة: "مهام شائعة" مهمة 3 وقسم "عند حدوث مشكلة" هنا مقابل القسم 5 هناك.
- تداخل جزئي: النسخة اليدوية JSON عبر `backup_export.py` (مهمة 3) مقابل ملخص الاستعادة من نسخة مشفرة (القسم 5) — الموضوع واحد والاتجاه مختلف (تصدير مقابل استعادة).

### غير مكرر مع `OPERATIONS_RUNBOOK.md`

- فحص الهجرات قبل النشر (`migration_dryrun_check.py`، مهمة 4).
- تشغيل الاختبارات كلها أو مجزأة (`run_tests_isolated.sh` / `run_unit_sharded.sh`، مهمة 5).
- جدول مفاتيح التشغيل (`A30_LOCKDOWN` وما شابه) — القسم 4 هناك يغطي الأسرار وتدويرها لا مفاتيح التشغيل هذه.

### ملاحظات وضوح صغيرة

- نائب الخدمة في أمر النشر `srv-XXXX` هنا مقابل `srv-xxxx` هناك؛ نفس المعنى، اختلاف حالة أحرف فقط.

### المراجعة الثانية: الروابط والمسارات فقط (2026-12-05)

- الأساس: `main` عند `3211453d` («MUSE_TASKS: batch 7 (179-228)»، 2026-12-05 11:16 +03). كل المسارات والروابط أدناه أُعيد فحصها حيًا على هذا الأساس.
- إصلاح في النص: الإحالة `AI_STATE.md` في ملاحظة 2026-12-03 صُححت إلى `../../AI_STATE.md` — المسار الوحيد الصحيح من موقع هذا الملف (`docs/`) إلى `01_Projects/A30_AI_Executive/AI_STATE.md` (HTTP 200 هناك، وHTTP 404 في جذر `AI-Platform` وفي `docs/`). هذا هو المسار الخاطئ الوحيد الذي وُجد في هذه المراجعة الثانية.
- أُعيد التحقق حيًا (HTTP 200) من كل المسارات الأخرى: `DISASTER_RECOVERY.md` و`PRODUCTION_DEPLOYMENT_GUIDE.md` و`OPERATIONS_RUNBOOK.md` في `docs/`؛ وكل السكربتات المذكورة في `scripts/` (`pre_push_gate.sh`، و`postdeploy_smoke.py`، و`smoke_with_auth.py`، و`coldstart_probe.py`، و`render_deploy.py`، و`backup_export.py`، و`migration_dryrun_check.py`، و`run_tests_isolated.sh`، و`run_tests_isolated.py`، و`run_unit_sharded.sh`، و`secret_scan.py`)؛ و`tests/unit/test_operator_runbook_j04.py`؛ و`render.yaml`؛ وسير العمل `.github/workflows/a30-uptime-monitor.yml`.
- المجلدات المذكورة في أمر `PYTHONPATH`: `apps/api` و`apps/worker` موجودان (صفحة شجرة GitHub؛ خدمة raw لا تعرض المجلدات فتعيد 404 للمجلدات نفسها)، وكذلك `packages/` وفيه `contracts` و`domain` و`policies` و`providers`.
- النقاط الحية أُعيد فحصها 2026-12-05: الواجهة `https://ai-platform-0f4e.onrender.com` 200، و`livez` 200، و`readyz` 200 (الحالة `ready`، وقاعدة البيانات `ok`)، و`public/status` 200.
- لا مسارات أو روابط لم يُحسم أمرها في هذه المراجعة؛ لا شيء معلّق.
