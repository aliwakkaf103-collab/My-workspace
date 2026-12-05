# ADR-0002: نموذج الأدوار ثلاثي المستويات (Three-tier access model)

- **التاريخ:** 2026-12-02
- **الحالة:** مقترح (Proposed). لا شيء منه منفّذ بعد؛ المسارات A01 إلى A07 في `docs/BOARD.md` ما زالت قيد الانتظار أو البناء.
- **ملاحظة تنفيذ (2026-12-03):** القرار لم يُعتمد رسميًا بعد، لكن جزءًا كبيرًا منه منفّذ فعلًا: `0022_access_tier` و`0032_invite_tier`، واختبار S12/S13 الحي نجح، وS16/S17 اختبارات وحدة فقط. الحالة الفعلية في `docs/MATRIX_wave34.md`. (يفرض اختبار j08 بقاء كلمة «مقترح» حتى يعتمده المالك.)
- **المرحلة:** تحسين الوصول بعد الإطلاق التجريبي

## السياق

المنصة اليوم تعرف ستة أدوار تقنية في `packages/domain` (`owner`, `admin`, `operator`, `developer`, `reviewer`, `member`) وتطبّق الصلاحيات عبر `ROLE_PERMISSIONS`. المطلوب من مالك المنصة ثلاث فئات واضحة للمستخدمين: **مدير أعلى (Super admin)**، **مشترك (Subscriber)**، **مستخدم محادثة (Chat user)** (مسارات A01 إلى A05 في اللوحة).

## القرار المقترح

1. ثلاث فئات وصول (access tier) تُخزَّن كحقل مستقل عن الدور التقني، وتُحسب منه عند الدخول، وتدخل في الجلسة وفي `/me` (A02).
2. **Super admin:** مالك واحد أو أكثر؛ يصل إلى كل لوحات الأمان والإدارة وإدارة الأدوار (A03, A06).
3. **Subscriber:** يصل إلى بياناته فقط (مهام، ذاكرة، مستندات، تكاملات، ميزانية) عبر حارس "نطاق المستخدم" (A04).
4. **Chat user:** نطاق أدنى: المحادثة وذاكرته الخاصة فقط، بلا لوحات ولا تكاملات (A05).
5. كل منح أو سحب للفئة يُسجَّل في `audit_events` (A06).
6. الدعوات تحمل الفئة المقصودة (A07). الافتراضي لأي حساب جديد بلا دعوة تُحدِّد الفئة هو الأدنى (Chat user)، لا الأعلى.

## البدائل

- **إبقاء الأدوار الستة فقط:** أبسط، لكن لا يعبّر عن حدود المنتج للمستخدم النهائي ويصعّب شرح الصلاحيات.
- **استبدال الأدوار بالفئات الثلاث:** يكسر العقود والاختبارات الحالية؛ مرفوض كخطوة أولى.

## العواقب

- تغيير في `security.py` والجلسة و`/me`: ملفات مشتركة تحتاج دمجًا حذرًا.
- نحتاج ترحيلًا للبيانات الحالية: المالك الحالي يصبح Super admin، والباقي يحتاج قرارًا صريحًا من المالك (غير محسوم هنا).
- اختبارات عزل المستأجرين (RLS) تبقى كما هي؛ الفئات طبقة صلاحيات فوقها لا بديلًا عنها.

## أسئلة مفتوحة للمالك

1. هل المشترك والمالك ضمن مستأجر واحد أم لكل مشترك مستأجر خاص؟ (تؤثر على RLS وعلى كلفة التشغيل).
2. هل يستطيع مستخدم المحادثة أن يترقى إلى مشترك ذاتيًا أم بقرار المالك فقط؟

## Review notes (2026-12-05)

- Orthography and grammar: no change made by this patch — all 11 tanwin forms in this file are already tanwin-then-alef (ًا): رسميًا، جزءًا، كبيرًا، فعلًا، دمجًا، حذرًا، ترحيلًا، قرارًا، صريحًا، بديلًا، ذاتيًا; both «يصل إلى» forms and «بلا دعوة تُحدِّد الفئة» are already in place. These are the batch-4 fixes, already applied on main by the lead's tanwin sweep (the batch-4 patch conflicted with it). Source: `apps/web/src/i18n/arCopy.test.ts` (tanwin-then-alef rule, forbids «اً»).
- Verified live at base 3211453d: the six technical roles (`owner`, `admin`, `operator`, `developer`, `reviewer`, `member`) are the `Role` enum in `packages/domain/domain/__init__.py`; `ROLE_PERMISSIONS` lives in `packages/policies/policies/__init__.py:8`, not in `packages/domain` — the decision text only places the roles in `packages/domain`, so no change was made. Test `tests/unit/test_adr_tier_model_j08.py:19` pins the word «مقترح» — kept. A01–A07 exist in `docs/BOARD.md`; `docs/MATRIX_wave34.md` records S12/S13 live PASS and S16/S17 unit-only.
- Open item (not changed, needs the lead/owner): the status line «المسارات A01 إلى A07 في `docs/BOARD.md` ما زالت قيد الانتظار أو البناء» is stale — `docs/BOARD.md` itself carries a STALE notice (2026-12-03) saying the tier chain shipped, and the 2026-12-03 implementation note in this file already says a large part is implemented. Whether to update the status line is the owner's decision (the j08 test pins «مقترح» until adoption).
