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
