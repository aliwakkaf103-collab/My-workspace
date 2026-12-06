# الأسئلة الشائعة: تثبيت التطبيق على أندرويد

كيف تثبّت تطبيق A30 على تلفون أندرويد. ما في متجر ولا دفع.

## من وين بتنزّل التطبيق

- التطبيق مو موجود على Google Play. بتنزّلو من تبويب Actions على GitHub، سير العمل "A30 Android build"، الملف A30-debug-apk. (المصدر: `docs/ANDROID_INSTALL.md`)
- الملف هو ملف مضغوط (zip) فيه `app-debug.apk`. نزّلو وفك الضغط عنو. (المصدر: `docs/ANDROID_INSTALL.md`)
- الملف بينحفظ 14 يوم بس. إذا انتهت مدتو، أعد تشغيل سير العمل لينشئ واحد جديد. (المصدر: `docs/ANDROID_INSTALL.md`)
- نزّل دايمًا من آخر تشغيل أخضر (ناجح) على `main`. (المصدر: `docs/ANDROID_INSTALL.md`)

## خطوات التثبيت

1. افتح GitHub، تبويب Actions، سير العمل "A30 Android build"، آخر تشغيل ناجح. نزّل A30-debug-apk وفك الضغط. (المصدر: `docs/ANDROID_INSTALL.md`)
2. وصّل ملف `app-debug.apk` على التلفون (تنزيل من متصفح التلفون، أو كبل USB). (المصدر: `docs/ANDROID_INSTALL.md`)
3. حدّث "Android System WebView" من Play Store (أو من مصدر APK بتثق فيه أصلًا). (المصدر: `docs/ANDROID_INSTALL.md`)
4. افتح ملف APK. لما أندرويد يسألك، اسمح بالتثبيت **بس للتطبيق يلي فتحت منو الملف**، مو لكل التطبيقات. (المصدر: `docs/ANDROID_INSTALL.md`)
5. ثبّت وافتح التطبيق. بعدها ارجع سكّر إذن التثبيت من مصادر غير معروفة. (المصدر: `docs/ANDROID_INSTALL.md`)
6. ما تثبّت أبدًا ملف APK وصلك عبر محادثة أو بريد — بس الملف يلي بناه سير العمل تبع المستودع. (المصدر: `docs/ANDROID_INSTALL.md`)

## شو لازم يكون عندك

- التطبيق حزمة `com.a30.executive`، إصدار 2.1.0 (3)، وبدّو أندرويد 8.0 أو أحدث. (المصدر: `docs/ANDROID_INSTALL.md`)
- هاد APK للتجربة (debug) عن قصد: أندرويد بيوقّعو تلقائيًا بمفتاح تجريبي، فبيتثبّت بلا مشاكل. (المصدر: `docs/ANDROID_INSTALL.md`)
- ما تستخدم ملف `app-release-unsigned.apk`: أندرويد بيرفض يثبّتو لأنو مو موقّع، والإصدار الموقّع بدّو مخزن مفاتيح ما عندو الإصدار الحالي. (المصدر: `docs/ANDROID_INSTALL.md`)

## تسجيل الدخول من التطبيق

- التطبيق بيعرض الموقع الحي (`https://ai-platform-0f4e.onrender.com/`) وبيحكي مع الواجهة الحية (`https://a30-ai-platform-api.onrender.com/api/v1/`). (المصدر: `docs/ANDROID_INSTALL.md`)
- الدخول عبر Google مخفي داخل التطبيق بالإصدار الحالي لأنو ما بيشتغل داخل WebView، فاستخدم الدخول بالبريد وكلمة المرور. (المصدر: `docs/ANDROID_INSTALL.md`)
- إذا نسيت كلمة المرور، شوف صفحة [استعادة الحساب](FAQ_ACCOUNT_RECOVERY_AR.md).

## ملاحظات عن سوريا

- GitHub صار متاح للمطوّرين بسوريا من أيلول 2025. تنزيل ملف من مستودع عام بدّو حساب GitHub مسجّل دخول. (المصدر: `docs/ANDROID_INSTALL.md` — "Syria notes")
- ما في حاجة لـ Google Play للتثبيت. (المصدر: `docs/ANDROID_INSTALL.md` — "Syria notes")
- أول تحميل أو أول رد ممكن ياخد حتى دقيقة، لأنو الخادم المجاني بينام لما يكون فاضي. التفاصيل بصفحة [بطء أول تحميل](FAQ_SLOW_START_AR.md). (المصدر: `docs/ANDROID_INSTALL.md` — "Syria notes")
