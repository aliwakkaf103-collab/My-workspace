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

## بناء APK التجريبي ونسخة Release
```bash
cd apps/android
# 1. اختبارات الوحدة وبناء APK تجريبي
./gradlew testDebugUnitTest assembleDebug

# 2. تثبيت نسخة الاختبار على Samsung Galaxy A30 عبر ADB
adb install -r app/build/outputs/apk/debug/app-debug.apk

# 3. بناء Release للتحقق البنيوي (غير موقّع ما لم تُمرر مفاتيح التوقيع)
./gradlew assembleRelease
```

**حالة التوقيع:** إعداد CI الحالي يبني Release غير موقّع للاختبار فقط. لا توزّع هذا الملف باعتباره إصداراً نهائياً. لا يصبح Release موقّعاً إلا عند توفير Keystore يملكه صاحب المشروع.

### إعداد توقيع Release بأمان
1. أنشئ مفتاحاً خاصاً طويل الصلاحية على جهاز موثوق، وليس داخل Git أو المحادثة:
   ```bash
   keytool -genkeypair -v -keystore a30-release.jks -keyalg RSA -keysize 2048 -validity 10000 -alias a30-release
   ```
2. احتفظ بنسختين مشفرتين وآمنتين من ملف `a30-release.jks` وكلمات مروره. فقدان المفتاح قد يمنع تحديث التطبيق المثبّت بالمفتاح نفسه لاحقاً.
3. مرّر القيم إلى بيئة البناء الآمنة فقط:
   - `ANDROID_KEYSTORE_PATH`
   - `ANDROID_KEYSTORE_PASSWORD`
   - `ANDROID_KEY_ALIAS`
   - `ANDROID_KEY_PASSWORD`
   - `A30_REQUIRE_RELEASE_SIGNING=true`
   
   في GitHub Actions، خزّن القيم في أسرار المستودع بالأسماء `ANDROID_KEYSTORE_BASE64` و`ANDROID_KEYSTORE_PASSWORD` و`ANDROID_KEY_ALIAS` و`ANDROID_KEY_PASSWORD`، واضبط متغير المستودع `A30_REQUIRE_RELEASE_SIGNING=true` بعد التأكد من وجود نسخة احتياطية آمنة للمفتاح. يقوم Workflow بفك ترميز Keystore إلى مجلد مؤقت محمي، ولا يطبع محتواه أو يحفظه في المستودع. إذا لم تُضبط الأسرار، يبقى Release غير موقّع لأغراض التحقق فقط.
4. ابنِ الحزمة الموقّعة:
   ```bash
   ./gradlew bundleRelease
   ```
5. تحقّق من توقيع APK باستخدام `apksigner verify --verbose app-release.apk` قبل التوزيع.

لا تضع ملف Keystore أو كلمات المرور في المستودع أو سجل البناء أو المحادثة. استخدم أسرار GitHub Actions فقط إذا تم إعدادها وحمايتها، واحتفظ بنسخة استعادة مستقلة للمفتاح.

## إعداد Firebase Cloud Messaging (اختياري للإشعارات السحابية)
1. أنشئ مشروع Firebase وأضف تطبيق Android بالمعرّف `com.a30.executive`.
2. ضع ملف `google-services.json` داخل `apps/android/app/`.
3. فعّل ملحق `com.google.gms.google-services` في `app/build.gradle.kts` عند النشر.
