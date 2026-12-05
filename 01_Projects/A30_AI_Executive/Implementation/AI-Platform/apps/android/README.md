# A30 AI Executive — تطبيق Android الأصلي (Kotlin)

تطبيق Android أصلي مبني بـ **Kotlin + Jetpack Compose + Hilt + Retrofit + Room + WorkManager**، متوافق مع **Samsung Galaxy A30 (Android 11, API 30)** والأحدث دون الحاجة إلى Root أو Termux.

## الصلاحيات والخدمات المستخدمة
| الصلاحية / الخدمة | الغرض |
|---|---|
| `INTERNET`, `ACCESS_NETWORK_STATE` | الاتصال الآمن بـ API المنصة (HTTPS في الإنتاج) |
| `POST_NOTIFICATIONS` | إشعارات المهام والموافقات وتنبيهات الميزانية (Android 13+) |
| `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_DATA_SYNC` | تنفيذ العمليات الظاهرة الطويلة مع إشعار دائم وزر إيقاف |
| `SyncWorker` (`WorkManager`) | مزامنة دورية وموثوقة وفق قيود الشبكة والبطارية |
| `Shizuku` (اختياري) | معطل افتراضياً؛ يُفعّل بطلب صريح من المستخدم لفحوصات قراءة آمنة فقط |

## بناء APK التجريبي والإنتاجي
```bash
cd apps/android
# 1. تشغيل اختبارات الوحدة وبناء APK التجريبي
./gradlew testDebugUnitTest assembleDebug
# المسار الناتج: app/build/outputs/apk/debug/app-debug.apk

# 2. تثبيت على Samsung Galaxy A30 عبر ADB
adb install -r app/build/outputs/apk/debug/app-debug.apk

# 3. بناء نسخة Release موقعة
./gradlew bundleRelease
```

## إعداد Firebase Cloud Messaging (اختياري للإشعارات السحابية)
1. أنشئ مشروع Firebase وأضف تطبيق Android بالمعرّف `com.a30.executive`.
2. ضع ملف `google-services.json` داخل `apps/android/app/`.
3. فعّل ملحق `com.google.gms.google-services` في `app/build.gradle.kts` عند النشر.

<!-- CI note: repo is public, Actions minutes are free; re-run the Android build. -->

## Review notes (2026-12-05)

مقارنة هذا الملف مع `docs/ANDROID_INSTALL.md` (فرع `main`، الأساس 68c3855)، مع التحقق من كل ادعاء مقابل المصدر الحي أو الكود. لم يُعَد كتابة أي محتوى؛ هذه الملاحظات فقط.

### ما تطابق وتم التحقق منه
- أمْرا البناء `./gradlew testDebugUnitTest assembleDebug` يطابقان سير العمل `.github/workflows/a30-android-apk.yml` (اسمه "A30 Android build")، ومسار APK الناتج `app/build/outputs/apk/debug/app-debug.apk` يطابق مسار الـ artifact.
- المكدس التقني (Kotlin + Compose + Hilt + Retrofit + Room + WorkManager) يطابق تبعيات `apps/android/app/build.gradle.kts`.
- معظم جدول الصلاحيات يطابق `apps/android/app/src/main/AndroidManifest.xml`: ‏`INTERNET`‏، ‏`ACCESS_NETWORK_STATE`‏، ‏`POST_NOTIFICATIONS`‏، ‏`FOREGROUND_SERVICE`‏، ‏`FOREGROUND_SERVICE_DATA_SYNC`‏؛ وخدمة `A30FirebaseMessagingService` موجودة فعلًا في المانيفست، و‏Shizuku‏ اختياري بتفعيل صريح (تعليق المانيفست: "only used when user explicitly opts in").
- ملاحظة CI عن كون المستودع عامًا ودقائق Actions مجانية تتفق مع INSTALL ("Everything used here is free: GitHub Actions on the public repo...").

### الفروقات
1. **التوافق أضيق مما هو فعلي.** README يذكر Galaxy A30 ‏(Android 11، API 30)‏ والأحدث فقط؛ بينما INSTALL و`build.gradle.kts` يقولان إن الحد الأدنى هو Android 8.0 ‏(minSdk 26)‏، والإصدار 2.1.0 ‏(versionCode 3)‏، والحزمة `com.a30.executive`. README لا يذكر الحد الأدنى ولا رقم الإصدار.
2. **جدول الصلاحيات ناقص.** المانيفست الحي يضم أيضًا `RECORD_AUDIO` و`MODIFY_AUDIO_SETTINGS` و`WRITE_EXTERNAL_STORAGE` ‏(maxSdkVersion 28، للتنزيلات في API 26–28)‏، وهي غير مذكورة في README.
3. **خطوة `./gradlew bundleRelease` مضللة.** INSTALL يقول إن بناء release بلا إعداد توقيع فينتج `app-release-unsigned.apk` ويرفضه Android، وأن التوقيع يحتاج keystore غير موجود في v1. ويؤكد ذلك `build.gradle.kts`: كتلة `release` فيها minify/shrink فقط ولا `signingConfig` فيها، كما أن بناء release يفشل بـ `GradleException` ما لم يُضبط `A30_API_BASE_URL` على رابط HTTPS للإنتاج.
4. **مسار التثبيت الفعلي لـ v1 غائب من README.** INSTALL يثبّت عبر artifact ‏A30-debug-apk‏ من تبويب Actions (يُحفظ 14 يومًا؛ تقارير الاختبارات 7 أيام)، مع تحديث Android System WebView، والسماح المؤقت بالتثبيت من مصادر غير معروفة للتطبيق الذي فُتح منه الملف فقط ثم إغلاق الإذن، وعدم تثبيت APK وصل عبر الدردشة أو البريد. README يذكر البناء المحلي وADB فقط.
5. **خطوة ملحق FCM لا تطابق الملف الحالي.** كود FCM موجود (الخدمة في المانيفست + ‏`firebase.messaging`‏ في `build.gradle.kts`)، لكن الملحق `com.google.gms.google-services` غير موجود في كتلة `plugins` في `apps/android/app/build.gradle.kts` الحية، فتعليمات "فعّله في `app/build.gradle.kts`" تفترض إضافة غير موثقة هنا.
6. **الروابط الحية غير مذكورة.** INSTALL و`build.gradle.kts` يؤكدان أن APK التجريبي يشير إلى API الحي `https://a30-ai-platform-api.onrender.com/api/v1/` ويعرض الموقع الحي `https://ai-platform-0f4e.onrender.com/` في WebView؛ README يذكر HTTPS عمومًا فقط.
7. **ملاحظات INSTALL غير المنقولة:** GitHub متاح للمطورين في سوريا منذ أيلول 2025 مع حاجة حساب مسجَّل لتنزيل الـ artifact؛ والمضيف المجاني ينام عند الخمول فقد يستغرق أول تحميل/رد حتى دقيقة؛ وتسجيل الدخول بـ Google مخفي في v1 (لا يعمل في WebView) فيُستخدم البريد وكلمة المرور.
8. **لم يُتحقق منه:** وجود صنف باسم `SyncWorker` تحديدًا (لم يُجلب ملفه؛ `build.gradle.kts` يضم `work.runtime` و`hilt.work` فقط). وقُرئ `apps/web/src/i18n/arCopy.test.ts` أولًا كما طُلب؛ وهو يحرس ترجمات `translations.ts` فقط ولا يحكم نثر هذا الملف، ولم تُقترح أي تغييرات على نصوص عربية في `translations.ts`.
