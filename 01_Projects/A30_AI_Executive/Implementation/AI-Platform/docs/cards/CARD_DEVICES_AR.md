# بطاقة: شاشة الأجهزة

## تسجيل جهاز

- من شاشة "الأجهزة والتكاملات": اكتب اسم الجهاز والطراز واضغط "إنشاء" (المصدر: `apps/web/src/screens/KnowledgeAndGovernanceScreens.tsx`).
- التسجيل بيبعت `platform: "android"` و`os_version: "11"` (المصدر: نفس الملف).

## الاقتران

- زر "رمز اقتران" بيولّد رمز لمرة واحدة بيظهر مرة واحدة وبس، وصالح 10 دقائق (المصدر: `apps/web/src/devices/DevicePairing.tsx`؛ `apps/api/app/device_pairing.py` — `CODE_TTL_SECONDS = 600`؛ `apps/web/src/i18n/translations.ts` — `devicePairCodeShownOnce`).
- مع الرمز بيظهر اسم مساحة العمل وتاريخ انتهاء الرمز (المصدر: `apps/web/src/devices/DevicePairing.tsx`).
- رمز جديد بيلغي أي رمز قديم ما انستعمل لسا (المصدر: `apps/api/app/device_pairing.py`).
- الهاتف بيستبدل الرمز برمز جهاز خاص بالأوامر بس (`POST /devices/pair`) (المصدر: نفس الملف).

## إلغاء جهاز

- زر "إلغاء الجهاز" بيطلب تأكيد قبل الإلغاء (المصدر: `apps/web/src/devices/DevicePairing.tsx`؛ `apps/web/src/i18n/translations.ts` — `confirmRevokeDeviceMsg`).
- الجهاز الملغى بيبين "الجهاز ملغى" وما عاد بيقبل أوامر (المصدر: `apps/web/src/i18n/translations.ts` — `deviceRevoked`؛ `apps/api/app/device_pairing.py`).

## الأوامر المسموحة: 17 نوع

(المصدر: `apps/api/app/device_command_policy.py` — `COMMAND_ALLOWLIST`)

- منخفضة الخطورة: ping، وsync، وlocate، وopen_app، وnotify، وtorch، وvibrate، وclipboard_set، وopen_url، وring.
- متوسطة: notifications.read — قراءة الإشعارات الظاهرة على الهاتف.
- حساسة، وبتحتاج موافقة صريحة من الواجهة قبل ما توصل للهاتف: messages.read، وmessages.send، وcalls.place، وcalls.end، وpayments.initiate، وpayments.status.
- أي شي بيمس الرسائل أو المكالمات أو المدفوعات بيحتاج موافقة دايمًا (المصدر: نفس الملف — `command_requires_approval`).

## حدود الأوامر

- الاهتزاز لحد 2000 ميلي ثانية؛ الحافظة لحد 300 حرف؛ الرابط لازم https ولحد 2000 حرف؛ الرنين لحد 20 ثانية والافتراضي 20 ثانية (المصدر: `apps/api/app/device_command_policy.py`).
- المهلة الافتراضية لاستلام الأمر 120 ثانية، والأقصى 3600 ثانية؛ الأوامر يلي ما استلمها الجهاز بتصير "منتهية" (المصدر: نفس الملف — `DEFAULT_TIMEOUT_SECONDS`، `MAX_TIMEOUT_SECONDS`، `expire_due_commands`).

## تنبيه مهم

- لوحة أوامر الهاتف معطّلة حاليًا ومكتوب عليها "قريبًا": جهة الخادم مختبرة، بس جهة الهاتف ما بتستلم الأوامر يلي بالقائمة بعد (المصدر: `apps/web/src/featureAvailability.ts` — `deviceCommands: true`).

## Review notes (2026-12-05)

- حالات الأمر يلي شفتها بالكود: pending_approval، وqueued، وdelivered، وexpired، وrejected (المصدر: `apps/api/app/device_command_policy.py`؛ `apps/web/src/screens/DeviceCommandsPanel.tsx`)؛ ما تأكدت إذا في حالة "مكتمل" منفصلة، لأن الهاتف ما بيستلم الأوامر بعد.
- أمر locate بيطلب من الهاتف يبعت موقعه الحالي؛ ما راجعت كيف بينعرض الموقع بالواجهة.
