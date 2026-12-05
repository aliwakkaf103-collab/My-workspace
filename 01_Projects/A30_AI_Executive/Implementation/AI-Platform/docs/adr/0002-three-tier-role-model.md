# ADR-0002: نموذج الأدوار ثلاثي المستويات (Three-tier access model)

- **التاريخ:** 2026-12-02
- **الحالة:** مقبول ومنفّذ (Accepted and implemented). المنفّذ في `packages/domain/domain/__init__.py` (`AccessTier`)، و`migrations/versions/0022_access_tier.py` (A01)، و`migrations/versions/0032_invite_tier.py` (A07)، و`apps/api/app/tiers.py` (S16)، و`apps/api/app/deps.py` (`require_tier`، S13)، و`apps/api/app/member_roles_api.py` (بوابات المدير الأعلى).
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
- Task 343 (2026-12-05): status line changed to «مقبول ومنفّذ (Accepted and implemented)» per the batch-10 assignment. Implementing files verified live at base 39aaf91, all HTTP 200 via raw.githubusercontent.com: `packages/domain/domain/__init__.py:16` (`AccessTier`: `chat_user` / `subscriber` / `super_admin`, default lowest), `migrations/versions/0022_access_tier.py` (A01: `users.access_tier`, default `chat_user`, owner allowlist → `super_admin` — this also resolves the `0022_access_tier` path question in the `docs/BOARD.md` review notes), `migrations/versions/0032_invite_tier.py` (A07/S17: `invite_codes.access_tier`), `apps/api/app/tiers.py` (S16: `set_access_tier`, audits `tier.granted` / `tier.revoked`), `apps/api/app/deps.py:75,99,140-160` (tier loaded into the session context; `require_tier`, S13), `apps/api/app/member_roles_api.py:58` (admin routes gated on `require_tier("super_admin")`); `apps/api/app/roles.py` is the S08 technical-role change module, not a tier module. `apps/api/app/security.py` was fetched (200) but contains no «tier» mention, so it is not cited as a tier implementation. Precision: `docs/MATRIX_wave34.md` (2026-12-03) records S12/S13 live PASS, S14/S15 not wired, S16/S17 unit-only — the decision is built, not every path live-probed. Open: `tests/unit/test_adr_tier_model_j08.py:19` (`test_status_is_proposed_not_approved`) asserts the file still carries the Proposed status wording, so it will fail after this change until the lead updates the test (out of scope for this docs-only patch); the 2026-12-03 note's «لم يُعتمد رسميًا بعد» is now superseded by the new status line, while its migration and test facts still stand.
