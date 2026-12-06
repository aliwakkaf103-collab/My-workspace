# Review notes moved out of AI-Platform docs (2026-12-06)

Verification logs and flags that helper reviews had appended to live docs. Moved unchanged; each block has its source file. History only.

## Source: AI-Platform/README.md

## Review notes (2026-12-05)

مراجعة README فقط: فُحص كل أمر ومسار في الملف مقابل main الحي (الأساس 68c3855). العناصر التالية هي ما لم يثبت وجوده أو اكتماله؛ ما عداها تم التحقق منه حيًا.

- مسار غير موجود: `A30_AI_Executive_Developer_Handoff_v5_AR.docx` المذكور في المقدمة يعيد 404 في جذر المنصة وفي ستة مواقع أخرى فُحصت (جذر المستودع، و`01_Projects/A30_AI_Executive/`، و`Implementation/`، و`docs/`، و`03_Archive/A30_AI_Executive/`)، ولا يظهر في قوائم مجلدي المشروع والأرشيف. وREADME المشروع الأب يصف V5 بأنها historical handoff artifact وأن الأساس الحالي هو لقطة P9.3 + PR #10. الإشارة بحاجة إلى تصحيح أو حذف بقرار من المالك.
- أمر ناقص: أمر بناء Android `gradle --no-daemon assembleRelease` لا يعمل من جذر المنصة؛ جذر مشروع Gradle هو `apps/android` (`settings.gradle.kts` موجود هناك فقط، ولا يوجد `settings.gradle` أو `settings.gradle.kts` في جذر المنصة). شغّله من `apps/android` أو ابدأه بـ `cd apps/android &&` (كما في أمر debug في `docs/RUNBOOK_QUICKSTART.md`).
- تسميتان لم تُثبَتا في الكود المفحوص (غير مؤكدتين، وليستا خطأ مؤكدًا): «بوابة السياسات L1–L5» — لا تظهر تسميات L1–L5 في `apps/worker/worker/main.py` ولا في `apps/api/app/main.py` ولا في `packages/policies/policies/` (فيها `__init__.py` و`password_policy.py` و`security_headers.py` فقط)؛ التسمية نفسها واردة في `docs/PROJECT_STATUS.md:12`. و«CloudEvents Outbox» — الـ outbox نفسه مؤكد (`outbox_events` والنشر في الـ worker) لكن صيغة CloudEvents لم تظهر في `app/main.py` ولا في الـ worker؛ التسمية واردة في `docs/PROJECT_STATUS.md:11`.
- تم التحقق منه ولم يتغير: روابط docs الثمانية (HTTP 200)، و`apps/api/app/main.py` (`/api/v1` و`Idempotency-Key`)، والـ worker (outbox + heartbeat)، و`migrations/versions/` (39 ملفًا، الأحدث `0039_perf_indexes.py`)، وملفا docker-compose وملفات Dockerfile الأربعة، و`scripts/pre_push_gate.sh` (tsc + vitest + pytest على نصفين)، و`tests/integration/test_postgres_rls.py`، و`apps/web/playwright.config.ts` (Vite + baseURL)، و`docs/playwright-mcp.json`، وفحوص preflight (24/32 محرفًا، ورفض القيم الافتراضية، و`fullchain.pem`/`privkey.pem` في `infra/nginx/nginx.prod.conf`)، وحدود Known limits (كل `vh` يساوي 0px في Chrome 83، وعدم النشر التلقائي في Render، وخطوة smoke 5c/6a2، وغياب lightbox عن smoke).

## Source: AI-Platform/apps/android/README.md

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

## Source: AI-Platform/docs/ANDROID_INSTALL.md

## Review notes (2026-12-05)

- Could not verify from here whether downloading a public repo's Actions artifact
  needs a signed-in GitHub account (needs a signed-out browser check); the claim
  in "Syria notes" is left as written.
- "The first load or reply can take up to a minute" and "mobile data to
  `onrender.com` is not tested from the phone yet" are untested-from-the-phone
  claims; they are left as written until the owner tests them on the Galaxy A30.

## Source: AI-Platform/docs/ANDROID_PHONE_TEST.md

## Review notes (2026-12-05)

Second pass (task 179, base `3211453d`): every behaviour stated above was checked against the code on `main` or a live source. Two statements were wrong and are fixed in this patch; the rest verified as written.

- Fixed check 10: the relevance empty line is "لا توجد إشعارات كافية للقياس بعد.", not "ما في إشعارات كافية للقياس لسا." — `apps/web/src/i18n/translations.ts:324` (`relevanceEmpty`), rendered by `NotificationRelevancePanel.tsx:32`.
- Fixed check 14: the expanded drawer shows only **+ محادثة جديدة**, **آخر محادثة مفتوحة** (only when a recent chat exists) and **عرض المزيد**; the full chat list appears only after tapping عرض المزيد — `apps/web/src/components/chrome.tsx:385-410` (`renderHistory`). It does not list recent chats as separate rows before that tap.
- Check 1 verified: loading screen is "A30 AI Executive" + `WebPolicy.versionLabel` → "v2.1.0 (3)" — `apps/android/app/src/main/java/com/a30/executive/MainActivity.kt:263-264`, `WebPolicy.kt:29`; `versionName = "2.1.0"`, `versionCode = 3` in `apps/android/app/build.gradle.kts:36-37`.
- Section 1 verified: workflow "A30 Android build" (`.github/workflows/a30-android-apk.yml`) runs on push under `apps/android/**` and on manual dispatch; artifact `A30-debug-apk` holds `app-debug.apk`, `retention-days: 14`.
- Check 2 verified: the Google button is rendered only when `!isAndroidAppWebView()` — `apps/web/src/screens/AuthScreen.tsx:347`; the wrapper appends `A30AndroidApp/<version>` to the WebView user agent (`AuthScreen.tsx:34-37`).
- Check 4 verified as a safe bound: the free API sleeps when idle; first request 10–45 s per `docs/FREE_TIER_LIMITS_AND_MONITORING.md:7`, so "up to a minute" holds.
- Check 5 verified: the banner renders `t("offlineBanner")` when offline — `apps/web/src/App.tsx:486`; the string is `translations.ts:16`.
- Check 6 verified: tokens are kept in `localStorage` — `apps/web/src/api/client.ts:31-33`.
- Checks 7–8 verified: five preference types (`task`, `gmail_token_maintenance`, `monitor_stuck_tasks`, `monitor_site_down`, `monitor_backup`) each render one checkbox — `apps/web/src/subscriber/SubscriberNotificationsCenter.tsx:13-17,68`.
- Check 9 verified: quiet-hours save shows `quietHoursSaved` ("انحفظت ساعات الهدوء.") — `apps/web/src/subscriber/QuietHoursPanel.tsx:69-70`, `translations.ts:311`; from/to fields are `quietHoursFrom`/`quietHoursTo` (`translations.ts:309-310`).
- Check 10 (rows) verified: one row per type with `read_rate` percentage and read/ignored counts; advice only, never mutes — `NotificationRelevancePanel.tsx:35-48`, `translations.ts:322-327`.
- Check 11 verified: `ForecastCard` renders projected amount vs monthly limit, a basis line and `forecastAdvisory` ("تقدير استرشادي ما بيغيّر أي حد.") — `apps/web/src/components/ForecastCard.tsx:73-89`, `translations.ts:970-980`; amounts use `<bdi dir="ltr">`; the card returns `null` (hides itself) when `/usage/forecast` fails — `ForecastCard.tsx:93-115`.
- Check 12 verified: monitors default off — `apps/worker/worker/main.py:949` (`A30_MONITORS_ENABLED` defaults to `"false"`).
- Check 13 verified: on a phone (≤480 px) the header keeps only title, back and ⋯ — `.conv-secondary` buttons are hidden by `apps/web/src/styles/global.css:2635-2639`; the ⋯ menu lists search (`searchInConv`), rename (`renameConv`) and a Share group (copy/download/export MD/export JSON, plus `makeSkill` when available) — `apps/web/src/screens/ConversationsScreen.tsx:1363-1391`.
- Check 15 verified: phones drop the (?) help and refresh buttons — `apps/web/src/styles/global.css:2727-2731` (`@media (max-width: 480px)`); language toggle and night mode live inside the user menu — `apps/web/src/components/chrome.tsx:160-186`.
- Intro verified: finish-line item 1 (Android v2.1.0 opens the site, login) and item 2 (Back button, upload, download to Downloads) match `docs/FINISH_LINE.md:9-10`.
- Section 2 verified: the app renders the site inside a WebView — `apps/android/app/src/main/java/com/a30/executive/MainActivity.kt:123` (`web = WebView(this)`).
- Open: the Google sign-in "post-v1 list" wording in check 2 was not traced to a named list; the in-app hiding itself is confirmed by code, so the wording stands as a phone-test note.

Fourth pass (task 229, base `51f45025`): structure and terms only — no mechanical fix. Headings 1–4 are unique; the table is 15 rows × 4 cells with no short or long rows; no `اً` in the file (tanwin-then-alef holds, e.g. "أخيرًا"). Every Arabic UI term matches the live label at this base: `navBudgets` "الميزانيات والاستخدام" (`translations.ts:402`), `forecastTitle` (`:970`), `relevanceTitle` (`:322`), `quietHoursTitle`/`quietHoursEnable` (`:306,308`), `themeToggleToNight` (`:713`), `navConversations` (`:396`), `showMore` (`:761`), `newChat`/`lastOpenChat` (`:723,191`), the five `notifPrefsType*` labels (`:300-304`), and the check-13 menu labels `searchInConv`/`renameConv`/`share`/`copyTranscript`/`downloadTranscript`/`exportConvMd`/`exportConvJson`/`makeSkill` (`:24,753-758,717-718`), confirmed against `ConversationsScreen.tsx:1363-1391` and `chrome.tsx:385-410` (`renderHistory`).
- Judgement calls, left as written: the Arabic summary groups checks 7–12 together ("... وبطاقة توقّع المصروف في صفحة الميزانيات (الفحوصات 7 إلى 12)") although check 12 (monitors off) is not on the Budgets page — "في صفحة الميزانيات" reads as attaching to the forecast card only, so the sentence is ambiguous, not wrong. The summary's "لوحة الفائدة" is a paraphrase, not the live title "كم الإشعارات مفيدة"; check 10 quotes the live title correctly. None of the lead's do-not-fix items (P9 vs P9.1, ten vs 50-domain matrix, traceability path prefix, root README items 1–7, endpoint-count drift) appear in this file.

## Source: AI-Platform/docs/API_REFERENCE.md

## Review notes (2026-12-05)

مقارنة هذا الملف مع `docs/API_ENDPOINTS.generated.md` (الملف المولَّد من تطبيق FastAPI، للقراءة فقط) بتاريخ 2026-12-05. لم يُغيَّر أي محتوى أعلاه؛ هذه الملاحظات إضافة فقط.

- الملف المولَّد يحوي 132 صف عملية في 106 مسارات، مع أن ترويسته تقول 130 عملية؛ الترويسة قديمة بمقدار عمليتين، ولم تُصحَّح هنا لأن الملف المولَّد للقراءة فقط ويُعاد توليده من المصدر.
- هذا الملف يذكر 25 مسارًا و32 عملية. مسار `/api/v1/health/live` مذكور دون تحديد الطريقة، لذلك صف `GET` الخاص به يظهر في القائمة أدناه.
- عمليات في الملف المولَّد وليست في هذا الملف: 100 عملية في 83 مسارًا، مدرجة أدناه بنفس صياغة الملف المولَّد.
- عمليات في هذا الملف وليست في الملف المولَّد: لا شيء؛ كل مسار مذكور هنا موجود في الملف المولَّد.
- عنوان الملف يقول «36 مسارًا» بينما القائمة فيه تذكر 25 مسارًا؛ الرقم بقي كما هو ولم يُغيَّر، ويحتاج تأكيدًا من القائد عن المقصود به.
- ملاحظة الملف عن `openapi.yaml` تقول 175 مسارًا بتاريخ 2026-12-05، بينما الفحص المباشر لـ `openapi.yaml` في اليوم نفسه يجد 176 مسارًا؛ الرقم بقي كما هو لأنه مؤرَّخ، والفرق مسار واحد قد يكون أُضيف بعد ذلك التاريخ أو ناتجًا عن طريقة عد مختلفة.
- الملف المولَّد نفسه متأخر عن `openapi.yaml`: 70 مسارًا في المواصفة ليست في الملف المولَّد. هذا خارج نطاق هذه المهمة (الملف المولَّد للقراءة فقط، وإعادة توليده من اختصاص القائد)، ويُذكر هنا فقط حتى لا يُفهم أن القائمة أدناه كاملة عن المواصفة.

### عمليات في الملف المولَّد وليست في هذا الملف

#### Admin

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/admin/accounts` | List registered accounts (lockdown allowlist only) |
| DELETE | `/api/v1/admin/accounts/{user_id}` | Delete an account and its memberships (lockdown allowlist only) |
| GET | `/api/v1/admin/email-log` | Recent transactional email deliveries (lockdown allowlist only) |
| POST | `/api/v1/admin/gmail/send` | Send an email via the owner's Gmail connection (lockdown allowlist only) |
| GET | `/api/v1/admin/health` | Platform health snapshot (lockdown allowlist only) |
| GET | `/api/v1/admin/invites` | List invite codes (owner only) |
| POST | `/api/v1/admin/invites` | Create an invite code (owner only) |
| POST | `/api/v1/admin/invites/{invite_id}/revoke` | Revoke an invite code (owner only) |

#### Agents

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/agents/catalog` | List specialized agents catalog |
| GET | `/api/v1/agents/presets` | List agent role presets |
| POST | `/api/v1/agents/presets/{role}/clone` | Clone a role preset into a draft agent definition |

#### Analytics

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/analytics/config` | Public browser analytics configuration |

#### Audit

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/audit/events` | List audit events |

#### Auth

| Method | Path | Summary |
|---|---|---|
| POST | `/api/v1/auth/email-code/request` | Request a one-time email sign-in code |
| POST | `/api/v1/auth/email-code/verify` | Sign in with a one-time email code |
| GET | `/api/v1/auth/google/callback` | Google redirect target: sign in or sign up, then hand off to the web app |
| POST | `/api/v1/auth/google/callback` | Finish Sign in with Google |
| POST | `/api/v1/auth/google/exchange` | Trade the one-time Google hand-off ticket for a session |
| GET | `/api/v1/auth/google/start` | Start Sign in with Google |
| POST | `/api/v1/auth/password-reset/confirm` | Set a new password using a reset token |
| POST | `/api/v1/auth/password-reset/request` | Request a password reset link |
| POST | `/api/v1/auth/register/code` | Email a verification code for invite registration |

#### Contacts

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/contacts` | List the caller's contacts |
| POST | `/api/v1/contacts` | Add a contact |
| PATCH | `/api/v1/contacts/{contact_id}` | Update a contact |
| DELETE | `/api/v1/contacts/{contact_id}` | Delete a contact |

#### Conversations

| Method | Path | Summary |
|---|---|---|
| POST | `/api/v1/chat/attachments` | Upload an image for a chat message |
| GET | `/api/v1/chat/attachments/{attachment_id}` | Download a chat image |
| POST | `/api/v1/chat/transcribe` | Transcribe a voice note to text |
| POST | `/api/v1/chat/tts` | Speak text aloud (WAV audio) |
| GET | `/api/v1/conversations/search` | Search conversations by title and content |
| PATCH | `/api/v1/conversations/{conversation_id}` | Rename conversation |
| DELETE | `/api/v1/conversations/{conversation_id}` | Delete conversation and its messages |
| POST | `/api/v1/conversations/{conversation_id}/read` | Mark a conversation read for the current user |

#### Device

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/device/commands` | Device polls its queued commands (device token only) |
| POST | `/api/v1/device/commands/{command_id}/result` | Device reports a command result (device token only) |

#### Devices

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/device-commands/allowlist` | List allowlisted device command kinds |
| POST | `/api/v1/device-commands/{command_id}/decision` | Approve or reject an approval-gated command |
| GET | `/api/v1/devices` | List enrolled devices |
| POST | `/api/v1/devices/enroll` | Enroll device |
| POST | `/api/v1/devices/pair` | Exchange a pairing code for a commands-only device token |
| GET | `/api/v1/devices/pairing-status` | Pairing state per device |
| GET | `/api/v1/devices/{device_id}/commands` | List commands for a device |
| POST | `/api/v1/devices/{device_id}/commands` | Queue a command for a paired device |
| POST | `/api/v1/devices/{device_id}/pairing-code` | Create one-time device pairing code |
| POST | `/api/v1/devices/{device_id}/revoke` | Revoke a device and its token |

#### Documents

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/documents` | List documents |
| POST | `/api/v1/documents` | Register document |
| POST | `/api/v1/documents/upload` | Upload, validate, and index document |
| GET | `/api/v1/documents/{document_id}` | Get document status |
| DELETE | `/api/v1/documents/{document_id}` | Delete document and all derived chunks/embeddings |

#### Health

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/health/live` | Liveness check |
| GET | `/api/v1/health/ready` | Readiness check |
| GET | `/api/v1/public/status` | Public platform status (freeze notice) |

#### Integrations

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/integrations` | List integrations |
| POST | `/api/v1/integrations` | Connect integration |
| POST | `/api/v1/integrations/callback` | Complete OAuth 2.0 callback and store encrypted tokens |
| POST | `/api/v1/integrations/connect` | Start OAuth 2.0 + PKCE authorization flow |
| GET | `/api/v1/integrations/google/callback` | Browser landing endpoint for the Google OAuth consent redirect |
| GET | `/api/v1/integrations/providers` | List supported OAuth 2.0 providers and allowed scopes |
| DELETE | `/api/v1/integrations/{integration_id}` | Revoke integration |
| POST | `/api/v1/integrations/{integration_id}/revoke` | Revoke OAuth tokens and disconnect integration |

#### Knowledge

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/knowledge/search` | Hybrid semantic and keyword search across documents and memory |
| GET | `/api/v1/knowledge/citations` | Document passages for a question, with the full source chunk (query required; optional document_id and limit) |

#### Memory

| Method | Path | Summary |
|---|---|---|
| POST | `/api/v1/memory/auto-curate` | Auto-curate pending memory candidates |
| GET | `/api/v1/memory/export` | Export my memory as JSON |
| PATCH | `/api/v1/memory/items/{item_id}` | Update or merge memory item |

#### Notifications

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/notifications` | List notifications |
| POST | `/api/v1/notifications/read-all` | Mark all of the caller's notifications read |
| POST | `/api/v1/notifications/{notification_id}/read` | Mark notification read |

#### Observability

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/metrics` | Get runtime orchestration metrics |
| GET | `/api/v1/metrics/prometheus` | Prometheus text exposition metrics |

#### SOC

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/soc/assets` | List authorized security monitoring assets |
| POST | `/api/v1/soc/assets` | Register authorized asset with ownership/authorization proof |
| DELETE | `/api/v1/soc/assets/{asset_id}` | Revoke asset monitoring authorization |
| GET | `/api/v1/soc/events` | List normalized security events |
| POST | `/api/v1/soc/events` | Ingest and normalize security event for authorized asset |
| GET | `/api/v1/soc/incidents` | List correlated security incidents |
| POST | `/api/v1/soc/incidents` | Run SOC Agent correlation on verified asset events |
| POST | `/api/v1/soc/incidents/{incident_id}/propose-response` | Propose incident response action gated by human approval |
| PATCH | `/api/v1/soc/incidents/{incident_id}/status` | Update security incident lifecycle status |
| POST | `/api/v1/soc/responses/{response_id}/execute` | Execute human-approved incident response action |
| GET | `/api/v1/soc/rules` | List defensive detection rules |
| POST | `/api/v1/soc/rules` | Create versioned detection rule |

#### Skills

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/skills` | List skills |
| POST | `/api/v1/skills` | Propose skill |
| GET | `/api/v1/skills/{skill_id}` | Get skill details and manifest |
| PATCH | `/api/v1/skills/{skill_id}` | Update skill manifest or disable skill |
| DELETE | `/api/v1/skills/{skill_id}` | Disable/delete skill |
| POST | `/api/v1/skills/{skill_id}/activate` | Approve and activate skill |
| POST | `/api/v1/skills/{skill_id}/execute` | Execute published skill inside isolated sandbox |
| POST | `/api/v1/skills/{skill_id}/publish` | Publish tested/approved skill |
| GET | `/api/v1/skills/{skill_id}/runs` | List skill execution history |
| POST | `/api/v1/skills/{skill_id}/test` | Run static security check and sandbox test on skill |
| GET | `/api/v1/skills/{skill_id}/versions` | List versions for skill name |

#### Tasks

| Method | Path | Summary |
|---|---|---|
| POST | `/api/v1/tasks/plan` | Parse natural-language intent and generate execution plan |
| POST | `/api/v1/tasks/{task_id}/retry` | Retry a failed/expired/cancelled task |

#### Tools

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/tools` | List registered tools and JSON schemas |

#### Usage

| Method | Path | Summary |
|---|---|---|
| GET | `/api/v1/budgets` | Get tenant budget limits and current actual spend |
| PUT | `/api/v1/budgets` | Update tenant daily and monthly budget limits |
| GET | `/api/v1/usage` | Get usage and cost records |

### المراجعة الثانية: المطابقة مع الكود (2026-12-05)

تحققٌ ثانٍ لكل سلوك يذكره هذا الملف، مقابل الكود الحي في `main` عند الأساس `3211453d` (2026-12-05). كل المسارات الـ25 المذكورة أعلاه (33 عملية) موجودة في `openapi.yaml` (176 مسارًا، 209 عمليات) وفي الكود.

- **الغلاف الموحد:** `apps/api/app/envelope.py` — `ok_response` و `error_response`؛ `SCHEMA_VERSION = "1.0"`. `request_id` مولَّد `uuid4` افتراضيًا، ويُعاد صدى `X-Request-ID` المقدَّم من العميل إن كان آمنًا (`get_request_id`، `sanitize_request_id`).
- **أكواد الأخطاء:**
  - `UNAUTHENTICATED` (401): `apps/api/app/main.py` — `ApiError(401, ...)` في مواضع عدة؛ إعادة استخدام رمز التحديث `main.py:1239`.
  - `CSRF_FAILED` (403): `apps/api/app/deps.py` — `verify_csrf_if_cookie_auth`، يقارن كعكة `ai_csrf_token` مع ترويسة `X-CSRF-Token` بـ `hmac.compare_digest`، ويُطبَّق على طلبات التعديل بمصادقة الكعكة فقط.
  - `POLICY_DENIED` (403): `apps/api/app/main.py:1110` و `main.py:1262`.
  - `NOT_FOUND` (404): `apps/api/app/agent_registry.py` و `apps/api/app/agent_definition_ops.py`، وخريطة الحالات في `main.py:332`.
  - `CONFLICT` (409): تعارض الإصدار `main.py:2335` و `memory_versions.py:78`؛ إعادة استخدام `Idempotency-Key` بحمولة مختلفة `main.py:2052`؛ موافقة منتهية الصلاحية `decide_approval` في `main.py`.
  - `VALIDATION_ERROR` (422 / 400): معالج `RequestValidationError` في `main.py:322` (422)؛ `ApiError(400, ...)` مثل منع الأسرار في الذاكرة `memory_versions.py:70`. ملاحظة: خطأ HTTP عام برمز 400 يُحوَّل إلى `BAD_REQUEST` في خريطة `main.py:332`؛ `VALIDATION_ERROR` برمز 400 يأتي من `ApiError` صريح فقط.
  - `INTERNAL_ERROR` (500): `main.py:379`؛ منع كشف التتبع في `envelope.py` (`_LEAK_PATTERNS`، `scrub_error_text`).
- **المسارات:** كل عملية من العمليات الـ33 موجودة في `openapi.yaml` وفي الكود، مثل `GET /api/v1/tasks/{task_id}` في `main.py:2667` و `decide_approval` في `main.py:4104` و `GET /api/v1/me` في `main.py:1528` و `GET /api/v1/health/live` في `main.py:441`. الصيغة `{id}` في هذا الملف اختصار متعمَّد؛ الأسماء الفعلية في الكود هي `{definition_id}` و `{instance_id}` و `{task_id}` و `{conversation_id}` و `{item_id}` و `{approval_id}`، و `scripts/check_api_reference.py` يوحّد العناصر النائبة عند التحقق.
- **سكربت التحقق:** `scripts/check_api_reference.py` يتحقق من وجود كل مسار مذكور هنا في المواصفة بعد توحيد العناصر النائبة وإضافة بادئة `/api/v1`؛ أُعيد تنفيذ منطقه يدويًا على الأساس نفسه فوجد كل المسارات الـ25 موجودة، ولا مسار مذكور هنا غائب عن المواصفة.
- **التصحيحات في هذه المراجعة:** عنوان المجموعات صُحِّح من 36 إلى 25 مسارًا (33 عملية) بعد العدّ من القائمة نفسها؛ وعدد مسارات `openapi.yaml` صُحِّح من 175 إلى 176 (209 عمليات) بعد العدّ المباشر لملف YAML. ملاحظة الدفعة 4 التي تركت الرقم 36 بانتظار تأكيد القائد ما زالت في الأعلى؛ إن قصد القائد بالـ36 عددًا آخر غير مسارات القائمة، فليُبيّن المقصود.
- **الملف المولَّد:** `docs/API_ENDPOINTS.generated.md` يحوي 132 عملية في 106 مسارات عند هذا الأساس، وترويسته ما زالت تقول 130 عملية؛ الملف للقراءة فقط ولم يُصحَّح هنا.
- **أصناف التحكم بالهاتف:** `apps/api/app/device_command_policy.py` — `COMMAND_ALLOWLIST` فيها 17 صنفًا (`device.ping` و `device.sync` و `device.locate` و `notifications.read` و `messages.read` و `messages.send` و `calls.place` و `calls.end` و `payments.initiate` و `payments.status` و `device.open_app` و `device.notify` و `device.torch` و `device.vibrate` و `device.clipboard_set` و `device.open_url` و `device.ring`)، والأصناف الحساسة (`messages.*` و `calls.*` و `payments.*`) تتطلب موافقة بشرية (`APPROVAL_PREFIXES`). هذا الملف لا يسرد الأصناف، فسطر الأجهزة العام و `openapi.yaml` يغطيانها، ولا تغيير مطلوبًا هنا. ترويسة CSP Report-Only في `render.yaml` خاصة باستضافة الويب وليست سلوكًا من API، فلا أثر لها على هذا الملف.

## Source: AI-Platform/docs/ARCHITECTURE_ONE_PAGER.md

## Review notes (2026-12-05)

Task 65 — Architecture one pager review (branch `muse/architecture-one-pager-review`,
base `68c3855`). Every component named in this file was checked live against the repo
at base commit `68c3855` (raw.githubusercontent.com file fetches plus the GitHub tree
API); this file is identical at `68c3855` and at main tip `7adcab44` (checked 2026-12-05).
No body text was changed by this review.

Components confirmed to exist at their named paths: `apps/web`, `apps/api`,
`apps/worker`, `apps/android`, `apps/skill_runner`, `packages/` (`contracts`, `domain`,
`policies`, `providers`), `infra/`, `apps/api/render_entrypoint.py`,
`apps/web/src/i18n/translations.ts`, `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`,
`docs/OPERATIONS_RUNBOOK.md`, `docs/SECURITY_SOC_ARCHITECTURE.md`,
`docs/DISASTER_RECOVERY.md`, `docs/FREE_TIER_LIMITS_AND_MONITORING.md`,
`scripts/render_deploy.py`, `render.yaml`.

Renamed:

- `infra/Dockerfile.api` no longer exists at that path. The Dockerfile now lives at
  `infra/containers/Dockerfile.api` (the tree at `68c3855` lists
  `infra/containers/Dockerfile.api`, `Dockerfile.skill_runner`, `Dockerfile.web` and
  `Dockerfile.worker`). The "infra/" line above still names the old path.

Spot-checks against code (every claim checked first, batch-3 lesson):

- `/api/v1/readyz` and `/api/v1/livez` exist in `apps/api/app/main.py`.
- `apps/api/render_entrypoint.py` runs Alembic (`upgrade head`), then starts
  `worker.main` and uvicorn as two processes in the same container.
- Retention sweep: `A30_RETENTION_SWEEP_INTERVAL_SECONDS` defaults to 21600
  (6 hours) in `apps/worker/worker/main.py`; `A30_CONVERSATION_RETENTION_DAYS`
  defaults to 30 in `apps/api/app/services/conversation_retention.py`.
- Monitors stay off unless set: `A30_MONITORS_ENABLED` defaults to `false` in
  `apps/worker/worker/main.py`.
- The skill runner fails closed in staging/production (`apps/skill_runner/main.py`).
- `render.yaml` still declares a Render Postgres (`a30-ai-platform-db`, free plan)
  and a free Redis keyvalue instance.
- `scripts/render_deploy.py` is a dry run unless `--go` is passed.
- `apps/web/package.json` has `build` (`tsc --noEmit && vite build ...`) and `test`
  (`vitest run`).
- Android is a Kotlin shell (`apps/android/app/src/main/java/com/a30/executive/`).

Wording observations (not changed — lead decides):

- The Android line says Google sign-in is "hidden inside it on purpose". The code
  routes Google sign-in out of the WebView instead: `WebPolicy.kt` opens
  `accounts.google.com` in the system browser ("Google blocks sign-in inside
  embedded WebViews"), and the in-app sign-in screen is email + password. Consider
  "Google sign-in opens in the system browser, not inside the WebView" if the
  wording should be tightened.
- The Deploys line says agents work on `b7/` branches. Current practice for Muse
  is `muse/<topic>` branches per the lead's protocol; the lead may want to update
  the branch prefix named here.

Task 180 — Architecture one pager, links second pass (branch `muse/p3-architecture-one-pager`,
base `3211453d`, "MUSE_TASKS: batch 7 (179-228)", committed 2026-12-05T11:16:22+03:00).
Every path, folder and URL named in this file was re-checked live against the repo at
base `3211453d` (raw.githubusercontent.com file fetches plus GitHub tree pages; the
GitHub REST API was rate-limited, so no API calls were used). Body lines 1-67 are
unchanged since `7adcab44` except for the one fix below; the only change between
`7adcab44` and `3211453d` in this file was the Task 65 review notes.

Fixed (plainly wrong path):

- `infra/Dockerfile.api` does not exist (HTTP 404 at base `3211453d`). The Dockerfile
  now lives at `infra/containers/Dockerfile.api` (HTTP 200), alongside
  `Dockerfile.web`, `Dockerfile.worker` and `Dockerfile.skill_runner`. The "infra/"
  line now names `containers/Dockerfile.api`. This is the same rename Task 65
  flagged; the body text had not been updated.

Confirmed to exist at base `3211453d` (all HTTP 200): `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`,
`docs/OPERATIONS_RUNBOOK.md`, `docs/SECURITY_SOC_ARCHITECTURE.md`,
`docs/DISASTER_RECOVERY.md`, `docs/FREE_TIER_LIMITS_AND_MONITORING.md`,
`apps/api/render_entrypoint.py`, `apps/web/src/i18n/translations.ts`,
`scripts/render_deploy.py`, `render.yaml`; folders `apps/web`, `apps/api`,
`apps/worker`, `apps/android`, `apps/skill_runner`, `packages/`, `infra/` (GitHub tree
pages, HTTP 200); `packages/contracts`, `packages/domain`, `packages/policies`,
`packages/providers`; `infra/backup/` (contains `migrate_render_to_neon.py`,
`backup_postgres.sh`, `restore_postgres.sh`, `restore_rehearsal.py`,
`regrant_app_role.sql`) and `infra/scripts/` (contains `verify_gvisor.sh`) — so the
"backup and Neon migration scripts" wording in the "infra/" line is supported.

No URLs are named in this file, so there were no links to check beyond the repo paths
above. No other path was changed; the Task 65 wording observations (Android Google
sign-in wording, `b7/` branch prefix) are out of scope for a links-only pass and
remain for the lead to decide.

## Source: AI-Platform/docs/AR_EN_PARITY.md

## Review notes (2026-12-05)

- Second pass (batch 7, task 181, branch `muse/p3-ar-en-parity`): Arabic
  read-through only, against the live file on main at `3211453d`, fetched
  2026-12-05 via raw.githubusercontent.com (HTTP 200, 160 lines).
- Scope: every Arabic sentence in the file — all 60 table values plus the
  Arabic glosses in "Fixed", "Notes — no change", "Observations outside
  the 60" and "Open / for the lead".
- Digits: zero Eastern Arabic digits anywhere in the file; the only digits
  inside Arabic strings are Western (6 in `authEmailCode`, 30 in
  `authResetSent`). Pass.
- Tanwin: zero `اً` violations in AR values. The single `اً` in the file
  (line 18) sits inside a code span naming the forbidden form in the
  sentence "zero `اً` violations" — a rule mention, not an AR value; left
  unchanged. Correct `ًا` confirmed in `رمزًا` (`authEmailCodeInvalid`),
  `مسجلًا` (`authResetSent`), `أمرًا` (`promptPlaceholder`). Pass.
- No rewrites made: the Arabic strings in this file are verbatim quotes of
  live UI strings in `apps/web/src/i18n/translations.ts` (main, verified
  live 2026-12-05), so changing the wording here would misquote the UI.
  Unsure sentences are listed below instead of rewritten, for the lead to
  decide in `translations.ts`.
- Unsure sentences (4), all verified verbatim against live
  `translations.ts` (ar block):
  1. `taskErrorGeneric` — "صار خطأ بالمهمة. جرّب تعيد المحاولة." — "جرّب
     تعيد المحاولة" doubles the retry idea (جرّب + إعادة المحاولة); a
     Syrian reader would more likely hear "جرّب مرة تانية". Levantine
     register is right; the phrasing is the question. (live line 638)
  2. `taskNoResult` — "لا توجد نتيجة مسجلة لهذه المهمة بعد." — pure MSA
     inside the Tasks section, whose neighbour `taskErrorGeneric` is
     Levantine; "لسا ما في نتيجة مسجلة لهالمهمة" would match the section's
     voice. Register consistency question, not a meaning error.
     (live line 637)
  3. `authInviteCodeHint` — "أدخل الرمز الذي وصلك" — MSA "الذي" in an auth
     flow that elsewhere uses Levantine ("هلّق" in `authRegisterDone`);
     "الرمز اللي وصلك" would match. Mild register mix. (live line 587)
  4. `authResetDone` — "تم تحديث كلمة المرور. سجّل الدخول باستخدام كلمة
     المرور الجديدة." — formal MSA next to Levantine "هلّق"
     (`authRegisterDone`); "سجّل دخولك بكلمة المرور الجديدة" would sit
     closer to the flow's voice. (live line 603)
- Everything else read naturally for a Syrian reader in its register:
  Levantine strings (`هلّق`, `ما في ... بتطابق`, `صار خطأ بالمهمة`) and
  MSA nav labels (`لوحة المعلومات`, `الذاكرة طويلة الأمد`,
  `شرح استخدام التطبيق`) alike; no other sentence flagged.
- Fourth pass (batch 8, task 231, branch `muse/p4-ar-en-parity`): structure
  and terms only, against the base file at `51f45025`.
- Structure: no duplicate headings; every table row matches its header cell
  count (Fixed table 5 columns, all 60-key tables 4 columns); section counts
  match their headings (24 + 14 + 8 + 7 + 7 = 60) and verdicts tally
  (55 ✓, 3 NOTE, 2 FIXED). Headline "58 pass" = 55 ✓ + 3 NOTE. Pass.
- Terms vs `GLOSSARY_AR_EN.md`: every glossary term used in this file
  matches — مساحة عمل (`authRegisterTitle`; glossary dictionary form
  مساحة العمل), المشاريع (`navProjects`), محادثة, تثبيت, المستندات,
  المعرفة (`navGroupKnowledge`), المهمة, الموافقات, الوكلاء, الأدوات,
  الميزانيات, سجل التدقيق, الأمن الدفاعي, رمز الدعوة. No term changed: all
  AR values here are verbatim quotes of live UI strings, so a wording
  change here would misquote the UI.
- Judgement calls (not fixed, for the lead):
  1. Heading tension: "Fixed (2) — patched in `translations.ts`" vs the
     lead note directly below it ("the two label changes below were NOT
     applied"). Live `translations.ts` at base `51f45025` still carries the
     old values (`navKnowledge`: "المستندات والمعرفة", line 400;
     `navBudgets`: "الميزانيات والتكلفة", line 402), so "patched" reads as
     applied. Left unchanged: whether the section records a proposed patch
     or an applied one is the lead's call, and the lead note already states
     the true status.
  2. `بحث` covers two EN concepts: "Search" (`search`, live line 188;
     `searchInConv`, live line 758) and "Research" (`taskTypeResearch`,
     live line 670). Same one-AR-term-two-concepts pattern the file itself
     flags for `navKnowledge`. Both are verbatim live quotes; aligning them
     would need a `translations.ts` change, for the lead to decide.

## Source: AI-Platform/docs/AR_ERROR_COPY.md

## Review notes (2026-12-05)

قراءة ثانية (المهمة 149 من الدفعة 6) — صياغة فقط، بلا تغيير في الحقائق
أو الأرقام أو الادعاءات، وبلا مساس بالسلاسل المقتبسة من `translations.ts`.

### جمل مقتبسة تختلف عن الترجمة الحيّة

قُورنت كل خلايا الجدول مع `apps/web/src/i18n/translations.ts` الحيّ من
`main` (القسم `ar`). ست خلايا ما زالت تعرض نص المهمة 25 المقترح، بينما
الترجمة الحيّة مختلفة — لم تُحدَّث الخلايا هنا لأن الجدول سجلٌّ لما اقترحته
المهمة 25، والمزامنة مع الحيّ قرار لليد:

- `ruleInvalidJson`، `errUNAUTHENTICATED`، `errNOT_FOUND`، `errCONFLICT`،
  `errINTERNAL_ERROR`: الجدول يقول "حاول مرة تانية" / "سجّل دخولك مرة
  تانية"، والحيّ يقول "حاول مجددًا" / "سجّل الدخول مجددًا". الصيغة الحيّة
  أنسب أصلًا لأن عائلة `err*` فصحى، و"مرة تانية" داخل جملة فصحى هي
  الخلط الذي حذّرت منه "ملاحظة النبرة" أعلاه.
- `sfEgressDenied`: الجدول يقول "أضف {host} للقائمة في ملف التعريف"،
  والحيّ يقول "أضف هذا النطاق للقائمة في ملف التعريف".
- صفوف `w8CiReasonBlankName` و`w8CiReasonInvalidEmail` و`w8CiReasonTooLong`:
  الجدول يضيف نقطة في آخر الشظية، والحيّ بلا نقطة — عرض فقط، لا فرق في
  النص نفسه.

### جمل غير مؤكدة (لم تُعَد كتابتها)

- "أو تلميح حقل يقول شو يصحّح" (في "النتيجة باختصار"): مقبولة بالشامي
  ("يقول" تُستعمل لغير العاقل)، لكن "يبيّن شو يصحّح" قد تكون أسلس.
  تُركت كما هي.
- `w8RiHelp` الحيّ نفسه ("استخدمه إذا البحث ما عاد يلاقي مستند"):
  "يلاقي مستند" بلا أداة تعريف تقرأ بثقل قليلًا؛ لكنها مقتبسة حرفيًّا من
  `translations.ts` فلم تُمسّ — أي إصلاح يكون في الترجمة نفسها، لا هنا.

### تحقّق حيّ إضافي

- الملف `apps/web/src/wave8/errorScreenCopy.ts` **موجود الآن حيًّا**
  (HTTP 200 من `main`)، خلافًا لما تقوله النقطة 6 في "أمور مفتوحة" عن
  404. لكنه يحوي فقط سلاسل شاشتي العطل و404، ويؤكد حرفيًّا اقتباسي
  `w8NotFoundBody` و`w8ErrorBody` في الجدول؛ وما زال لا يحوي
  `w8CaptureRejected` أو `w8CiReasonLimit`، فتوجيه النقطة 6 بالبحث في
  الريبو عن النصين القديمين قبل الدمج ما زال قائمًا.
- `sfStep2` الحيّ في القسم `ar` هو "2. راجع ملف التعريف" — بلا
  `(manifest)` كما هو مقرر.
- لا أرقام مشرقية في الملف، والتنوين بصيغة `ًا` (تنوين ثم ألف) في كل
  مواضعه؛ والظهور الوحيد للصيغة الممنوعة (ألف ثم تنوين) في النقطة 7
  هو ذكرٌ مقتبس للصيغة نفسها، لا استعمال.

## Source: AI-Platform/docs/AR_REVIEW.md

## Review notes (2026-12-05)

Checked 2026-12-05 by Muse (branch `muse/ar-review-status`, task 33, batch 4) against the
`ar` block of `apps/web/src/i18n/translations.ts` at base commit 68c3855. `arCopy.test.ts`
was read first. The docs are identical on current main, and the `ar` block is identical
on current main too (the only translations.ts differences on main are three English
strings). Every claim below was checked against that file — nothing was taken from memory.
Table rows above were left as written; live values that differ are listed here, not
rewritten into the table.

- Status marks: all 26 rows marked OK were verified against live `ar` and are correct —
  23 applied 2026-12-05 on branch muse/arabic-review (rows 41, 42, 103, 104, 112, 202,
  213, 247, 258, 384, 433, 443, 454, 470, 471, 503, 516, 545, 547, 549, 553, 555, 558)
  and 3 already live with no code change (rows 527, 528, 529: sfStep1, sfStep2, sfStep3).
  No stale status mark was found; none was changed.
- Open: the other 568 rows (594 − 26) have an empty owner column — owner decision still
  pending. They are open, not accepted.
- Counts in the header check out: 594 rows, 591 new + 3 changed (rows 592–594).
- Coverage: live `ar` holds 968 keys; this review covers 594 of them. 374 keys were added
  after 2026-12-03 and are not in this review.
- Tanwin: no live `ar` value contains the alef-then-tanwin form (اً); all use
  tanwin-then-alef (ًا), as guarded by arCopy.test.ts.

### Rows whose live wording no longer matches the table (37)

The table's "Arabic (current)" column is a 2026-12-04 snapshot. The live values below are
from translations.ts at 68c3855. Sources are named where checked; "no checked source"
means the change is recorded as-is and the owner decision is still open.

| Row | Key | Table (2026-12-04) | Live ar (68c3855) | Source / note |
|---|---|---|---|---|
| 12 | freezeNotice | المنصة مغلقة مؤقتاً لأعمال التطوير والتحسين، وستعود قريباً بإذن الله. شكراً لصبركم. | المنصة مغلقة مؤقتًا لأعمال التطوير والتحسين، وستعود قريبًا بإذن الله. شكرًا لصبركم. | Tanwin form only (اً → ًا), per the tanwin rule guarded by arCopy.test.ts |
| 72 | memoryEditHint | الحفظ ينشئ إصداراً جديداً ويبقي القديم في السجل. | الحفظ ينشئ إصدارًا جديدًا ويبقي القديم في السجل. | Tanwin form only |
| 78 | inviteExpired | منتهية الصلاحية | منتهي الصلاحية | Consistency pass; asserted exactly by arCopy.test.ts (gender agreement) |
| 79 | inviteUsedUp | مستنفدة | مستنفد | Consistency pass; asserted exactly by arCopy.test.ts |
| 118 | notifGmailReauthBody | انتهى ربط Gmail وما انجدد تلقائياً. رسائل رموز الدخول وإعادة تعيين كلمة المرور رح تفشل لحد ما تعيد ربط Google من صفحة التكاملات. | انتهى ربط Gmail وما انجدد تلقائيًا. رسائل رموز الدخول وإعادة تعيين كلمة المرور رح تفشل لحد ما تعيد ربط Google من صفحة التكاملات. | Tanwin form only |
| 120 | usageChartDaily | الإنفاق اليومي (آخر 30 يوماً) | الإنفاق اليومي (آخر 30 يومًا) | Tanwin form only |
| 126 | purposeMemoryExtraction | استخراج ذاكرة | استخراج الذاكرة | Same استخراج term as the consistency pass (arCopy.test.ts asserts taskTypeMemoryExtraction contains استخراج) |
| 141 | pwaInstallButton | تثبيت | تثبيت التطبيق | No checked source in arCopy.test.ts; recorded as-is |
| 149 | voiceRetry | أعد المحاولة | إعادة المحاولة | Consistency pass; asserted exactly by arCopy.test.ts |
| 226 | subAgentsEmpty | لا توجد وكلاء بعد. | لا يوجد وكلاء بعد. | Consistency pass; asserted exactly by arCopy.test.ts (gender agreement) |
| 292 | socActionNotifySoc | إشعار فريق الأمن | تنبيه فريق الأمن | Consistency pass; asserted exactly by arCopy.test.ts |
| 317 | ruleInvalidJson | الشرط ليس JSON صالحاً. | الشرط ليس JSON صالحًا. | Tanwin form only |
| 323 | budgetTokens | الرموز | التوكنات | Consistency pass; asserted exactly by arCopy.test.ts |
| 341 | incidentMarkAs | وضع كـ {status} | تعيين كـ {status} | Consistency pass; arCopy.test.ts asserts it contains تعيين كـ |
| 342 | rateLimitPanel | ضربات تحديد المعدل | محاولات تحديد المعدل | Same المحاولات term as the consistency pass (arCopy.test.ts asserts rateLimitHits = المحاولات); this row itself is not asserted in the test |
| 343 | rateLimitNone | لا توجد ضربات مسجلة منذ إقلاع الخادم. | لا توجد محاولات مسجلة منذ إقلاع الخادم. | Same المحاولات term as above |
| 346 | rateLimitHits | الضربات | المحاولات | Consistency pass; asserted exactly by arCopy.test.ts |
| 351 | auditNewest | الأحدث أولاً | الأحدث أولًا | Tanwin form only |
| 352 | auditOldest | الأقدم أولاً | الأقدم أولًا | Tanwin form only |
| 374 | emailLogRetryQueued | في الطابور: | في قائمة الانتظار: | Consistency pass; arCopy.test.ts asserts it contains قائمة الانتظار |
| 383 | confirmRevokeAssetMsg | هل أنت متأكد من إلغاء اعتماد هذا الأصل؟ سيؤدي ذلك إلى إيقاف مراقبته. | هل أنت متأكد من إلغاء تفويض هذا الأصل؟ سيؤدي ذلك إلى إيقاف مراقبته. | Consistency pass; arCopy.test.ts asserts it contains تفويض and not اعتماد |
| 397 | taskTokens | توكن | التوكنات | Consistency pass; asserted exactly by arCopy.test.ts |
| 402 | statusBounced | ارتد | مرتد | Consistency pass; asserted exactly by arCopy.test.ts |
| 419 | statusQueued | بالانتظار | في قائمة الانتظار | Consistency pass; asserted exactly by arCopy.test.ts |
| 427 | taskTypeMemoryExtraction | استخلاص الذاكرة | استخراج الذاكرة | Consistency pass; arCopy.test.ts asserts it contains استخراج |
| 437 | approvalFilterDecided | المقررة | المنتهية | Consistency pass; asserted exactly by arCopy.test.ts |
| 439 | approvalSelectAll | تحديد كل المعلقة | تحديد كل المعلّقة | Shadda added; no checked source in arCopy.test.ts, recorded as-is |
| 446 | noApprovalsForFilter | لا توجد موافقات لهذا الفلتر | لا توجد موافقات لهذه التصفية | Consistency pass; arCopy.test.ts asserts it contains التصفية |
| 447 | usageColCost | الكلفة (دولار) | التكلفة ($) | Consistency pass; arCopy.test.ts asserts it contains التكلفة (the ($) vs (دولار) part is not asserted in the test) |
| 459 | docStatusQueued | بالانتظار | في قائمة الانتظار | Consistency pass; asserted exactly by arCopy.test.ts |
| 461 | docStatusProcessing | عم يتعالج | قيد المعالجة | Consistency pass; asserted exactly by arCopy.test.ts |
| 462 | docStatusIndexed | جاهز | مفهرس | Consistency pass; asserted exactly by arCopy.test.ts |
| 468 | loadMessagesFailed | تعذّر تحميل الرسائل. تحقّق من الاتصال وحاول مجدداً. | تعذّر تحميل الرسائل. تحقّق من الاتصال وحاول مجددًا. | Tanwin form only |
| 469 | retryLoad | حاول مجدداً | إعادة المحاولة | Consistency pass; asserted exactly by arCopy.test.ts |
| 540 | sfSaved | تم الحفظ. أُعيد ضبط أي اعتماد سابق، لذا اختبر المهارة وانشرها من جديد. | تم الحفظ. أُعيد ضبط أي موافقة سابقة، لذا اختبر المهارة وانشرها من جديد. | Consistency pass; arCopy.test.ts asserts it contains موافقة سابقة |
| 541 | sfEditResets | حفظ أي تعديل يعيد هذه المهارة إلى المسودة لتُختبر وتُعتمد من جديد. | حفظ أي تعديل يعيد هذه المهارة إلى المسودة لتُختبر ويُوافَق عليها من جديد. | Consistency pass; arCopy.test.ts asserts it contains يُوافَق عليها |
| 586 | sfErrDOCKER_SOCKET | لا يمكن تفعيل الوصول إلى Docker socket. | لا يمكن تفعيل الوصول إلى مقبس Docker. | Task 1 (muse/arabic-review); arCopy.test.ts allows only the Docker brand in Latin here |

Whitespace only (wording identical): rows 474 (youPrefix) and 475 (draftPrefix) — the
table cell carries one extra trailing space; the live value is `أنت: ` / `مسودة: ` (one
trailing space). Not a wording change.

### Numbers and dates — second pass (task 182, batch 7, 2026-12-05)

Checked 2026-12-05 by Muse (branch `muse/p3-ar-review`, task 182, batch 7) against the
`ar` block of `apps/web/src/i18n/translations.ts` on live main at base commit
3211453d ("MUSE_TASKS: batch 7 (179-228)"), and at 68c3855 for the as-of comparison.
Method: mechanical recount of the table and digit-by-digit comparison of every row
against live `ar`. Table rows were left as written; nothing was rewritten.

- Sums recomputed — all check out: 594 rows, numbered sequentially 1–594;
  591 new + 3 changed = 594 (changed rows 592–594, as the header states);
  26 rows marked OK, so 594 − 26 = 568 rows still open (empty owner column);
  the "Rows whose live wording no longer matches" table holds 37 rows, as stated.
- OK marks cross-check: the 26 OK rows are exactly the 23 applied 2026-12-05 on
  branch muse/arabic-review plus the 3 already live with no code change
  (rows 527–529: sfStep1, sfStep2, sfStep3) listed in the task-33 note above.
  No stale, missing or extra OK mark was found; none was changed.
- Digits inside the quoted UI strings: 20 of the 594 rows contain digits, and all
  of them match live `ar` at 3211453d exactly (0 mismatches) — row 13 budgetInvalid
  (0 / 100000 / 1000000), row 81 devicePairCodeShownOnce (10 minutes),
  row 120 usageChartDaily (30 days), row 121 usageChartMonthly (6 months),
  row 221 subUsageTotal (14 days), row 336 loginHeatmapHint (100 events),
  row 504 attachmentTooManyImages (4 images), rows 527–529 sfStep1–3 (steps 1–3),
  row 562 sfNoHistory (version 1), row 583 sfErrBAD_TIMEOUT (1–120 seconds),
  row 588 sfErrBAD_STEPS (10 steps max), rows 592–593 healthCompleted24 /
  healthMessages24 (24h). Two Arabic/English digit differences are the same
  numbers, not errors: row 13 English repeats "0 to" where the Arabic elides it,
  and rows 55, 56, 59, 60 English writes "1 minute / 2 minutes / 1 hour /
  2 hours" where the Arabic uses the singular/dual form with no numeral.
- No percentages anywhere in this file (grep for `%`: 0 hits), so there is no
  percentage claim to source.
- Coverage drift since the task-33 note (not an error in that note, which was
  correct as of 68c3855): live `ar` held 968 keys at 68c3855 and holds 969 keys
  at 3211453d. One key was added and none removed: `copyFailedMsg`
  (absent at 8410fbe2, present at 2648f4ec). All 594 reviewed keys still exist
  in live `ar`. So "374 keys were added after 2026-12-03 and are not in this
  review" is now 375 (969 − 594 = 375) as of 3211453d.
- Dates with no independent source checked (stated in the file, recorded as-is,
  not changed): "since 2026-12-03" / "during the 2026-12-03 work" (header);
  "2026-12-04 snapshot" for the table's "Arabic (current)" column; "applied
  2026-12-05, muse/arabic-review" in the 23 OK marks. No git-history check was
  run to confirm the 2026-12-03 / 2026-12-04 dates; open for the owner/lead.
- Conflicts with other docs: none found. MUSE_TASKS.md task 182 restates this
  task without giving counts. AR_REVIEW_FLAGGED.md agrees with this file:
  594 rows, and 53 flagged rows = 27 correct-as-is + 26 proposed changes,
  matching the 26 OK marks here.

### Structure and terms — fourth pass (task 232, batch 8, 2026-12-05)

Checked 2026-12-05 by Muse (branch `muse/p4-ar-review`, task 232, batch 8) against
this file at base commit 51f45025, `docs/GLOSSARY_AR_EN.md` at the same base, and
the `ar` block of `apps/web/src/i18n/translations.ts` at 51f45025. No table row
was rewritten; the only change in this pass is this note.

- Headings: one H1, one `## Review notes (2026-12-05)`, two `###` subsections — no
  duplicate or contradictory headings. The H1 "since 2026-12-03" and the
  "2026-12-04 snapshot" label for the table are different dates for different
  things, not a contradiction.
- Tables: main table holds 594 rows, numbered 1–594 with no gaps and no
  duplicate keys, every row 6 cells against a 6-column header. The mismatch
  table holds 37 rows, every row 5 cells against a 5-column header. No broken
  table was found; no cell-count fix was needed.
- Glossary: every glossary term that appears as a UI string in this table
  matches the live label — e.g. المعرفة (`navGroupKnowledge`,
  translations.ts:9), مساحة العمل (`deviceWorkspaceSlug`, translations.ts:156),
  سجل التدقيق (`emptyAudit`, translations.ts:35). Glossary terms with no UI
  string among these 594 keys (SOC / الأمن الدفاعي, RLS / عزل الصفوف, Gate /
  البوابة, smoke test, APK, cold start, soon badge, remember button, command
  palette, expiry, candidate, pin, memory item) do not occur in the table, so
  there is nothing to contradict.
- Coverage unchanged since the task-182 note: live `ar` still holds 969 keys at
  51f45025, all 594 reviewed keys still exist, so 969 − 594 = 375 keys are not
  in this review, as stated there.

Judgement calls (not changed, recorded here):

- Row 141 `pwaInstallButton`: the table snapshot says تثبيت, while live `ar`
  says تثبيت التطبيق (translations.ts:225) and the glossary says Install (PWA)
  = تثبيت التطبيق. Left the snapshot row as written, per the earlier passes'
  convention (the table is a 2026-12-04 snapshot; live values are listed in
  the mismatch table, where row 141 already appears). Rewriting this one row
  while leaving the other 36 mismatch rows untouched would be inconsistent.
- `socActionNotifySoc` live "تنبيه فريق الأمن" (translations.ts:442) vs
  glossary SOC = الأمن الدفاعي: the glossary term names the SOC centre as a
  concept; the UI label is فريق الأمن, asserted exactly by arCopy.test.ts.
  Not a mismatch; left as is.

## Source: AI-Platform/docs/AR_REVIEW_FLAGGED.md

## Review notes (2026-12-05)

Checked 2026-12-05 by Muse (branch `muse/ar-review-status`, task 33, batch 4) against the
`ar` block of `apps/web/src/i18n/translations.ts` at base commit 68c3855; `arCopy.test.ts`
read first. Table rows above left as written; corrections to the header's claims are
recorded here, not by rewriting the header.

### The 26 proposals, verified against live ar

- 21 applied exactly as proposed: notifBellUnread, unreadLabel, unreadMessages,
  unreadNotifSr, confirmCancelTaskMsg, approvalBulkConfirmMsg, deviceCommandApproveMsg,
  notifPrefsHint, subProfileMfaOff, emptyInvites, confirmRevokeInviteMsg,
  attachmentUnsupported, sfDroppedTools, sfStep1, sfStep3, sfTested, sfRolledBack,
  sfPlanOk, sfAdapterOff, sfStepUnknown, sfEgressDenied.
- 4 applied with the tanwin form corrected to tanwin-then-alef (ًا), as the header's own
  tanwin sentence already says — the Proposed column still prints the old اً form:
  deviceCommandRejectMsg (أبداً → أبدًا), confirmRevokeDeviceMsg (فوراً → فورًا),
  confirmDisconnectIntegrationMsg (فوراً → فورًا), subExportHonestScope (أصلاً → أصلًا).
- 1 not applied as proposed: sfStep2 — the proposal printed "2. راجع ملف التعريف (manifest)"
  but live is "2. راجع ملف التعريف" with no "(manifest)"; arCopy.test.ts forbids Latin in
  sfStep2. The header's "sfStep1, sfStep2 and sfStep3 were already live with the proposed
  wording" is therefore not accurate for sfStep2 (sfStep1 and sfStep3 do match the proposal
  exactly). AR_REVIEW.md row 528 already records the live wording without "(manifest)".

### The 27 flagged-but-correct rows, verified against live ar

- 25 still match live exactly — left unchanged, as the header says.
- 2 have since changed, so "left unchanged" no longer holds for them:
  - Row 341 incidentMarkAs: wording changed from "وضع كـ {status}" to "تعيين كـ {status}"
    (consistency pass, asserted by arCopy.test.ts); the {status} placeholder itself is
    unchanged, which was the flagged item.
  - Row 586 sfErrDOCKER_SOCKET: changed from "لا يمكن تفعيل الوصول إلى Docker socket."
    to "لا يمكن تفعيل الوصول إلى مقبس Docker." (Task 1, muse/arabic-review;
    arCopy.test.ts allows only the Docker brand in Latin here). The flagged Latin word
    "socket" is gone.

Counts check out: 26 proposal rows, 27 flagged-but-correct rows, 53 flagged rows total,
594 strings — all consistent with AR_REVIEW.md.

### Second pass (2026-12-05) — Muse, task 183, batch 7, branch `muse/p3-ar-review-flagged`

Checked 2026-12-05 by Muse against the live file at base commit 3211453d; the
live `ar` block of `apps/web/src/i18n/translations.ts` at the same HEAD was read
for the two unsure sentences below. No table rows rewritten: both unsure
sentences are live UI strings, so they are listed here, not changed. Register
kept as written (Levantine stays Levantine, MSA stays MSA).

Confirmed still good, no change:
- Western digits in every Proposed cell (sfStep1-3: "1." / "2." / "3.").
  Arabic-Indic digits survive only in the Current column of rows 527-529, where
  they document the old live wording — correct as a historical record.
- Tanwin is the tanwin-then-alef form (ًا) in every Proposed cell and in the
  header's own examples (فورًا, أبدًا, أصلًا). The old اً form no longer appears
  in any table cell.
- The other 24 Proposed strings read naturally for a Syrian reader (مش، رح،
  هلق، بدك، عهالسيرفر، انشالت) and keep the Levantine register.
- The task-33 note on sfStep2 still holds: live is "2. راجع ملف التعريف" with
  no "(manifest)".

Unsure sentences — listed, not rewritten (both are live in translations.ts):
- Row 258, subExportHonestScope: "التصدير بينجم بمتصفحك من بيانات بتشوفها
  أصلًا؛ لسا ما في تصدير منفصل من السيرفر." — "بينجم" does not read as natural
  Syrian; the Levantine passive of "يجمع" would be "بينجمع". Likely a dropped
  ع, but that is a guess — owner/lead to confirm before any edit.
- Row 547, sfRolledBack: "رجّعنا الإصدار {from}. وهو هلق الفعّال كإصدار {n}."
  — "وهو هلق الفعّال كإصدار {n}" reads stiff; "وهو هلق الإصدار الفعّال" would
  read more smoothly, but reordering a live string is a judgement call —
  owner/lead to decide.

Stale note from the task-33 pass (recorded here, that note not rewritten):
- Task 33 recorded that "the Proposed column still prints the old اً form" for
  deviceCommandRejectMsg, confirmRevokeDeviceMsg, confirmDisconnectIntegrationMsg
  and subExportHonestScope. At this HEAD all four Proposed cells print the
  correct ًا form (verified code point by code point: tanwin U+064B then alef
  U+0627). The old اً form survives only as a quotation inside the task-33 note
  itself. The lead evidently corrected the four cells when applying/merging; the
  live strings match the corrected form.

## Source: AI-Platform/docs/AR_RTL_AUDIT_2026-12-04.md

## Review notes (2026-12-05)

Accuracy re-check of every finding above against live `main` (task base 68c3855; live HEAD at check time 9402a78c, 2026-12-05 10:41 +03 — main has advanced past the task base, so all checks below are against live HEAD, fetched via raw.githubusercontent.com). Method: `scripts/ar_copy_audit.py` run locally against the live `translations.ts`, plus grep over the live CSS, `translations.ts`, `tools/android-smoke/smoke.mjs`, and all 121 tsx files under `apps/web/src/`. No build or test run (the lead verifies). Status per finding:

### Fixed on this branch — verified still fixed
1. **Eastern-Arabic digits in `sfStep1/2/3` — FIXED, still holds.** Live `translations.ts` ar: `sfStep1` "1. صف المهارة", `sfStep2` "2. راجع ملف التعريف", `sfStep3` "3. تشغيل تجريبي واختبار ونشر" — Western digits, no Eastern-Arabic digits. Audit script run live: `eastern_digits: 0`.
2. **Inline logical shorthands rewritten to longhands — FIXED, still holds.** No `padding-inline:` / `margin-inline:` / `padding-block:` / `margin-block:` shorthand in any of the four shipped CSS files (`global.css`, `tokens.css`, `wave8.css`, `wave-ar-mobile.css`); longhands (`padding-inline-start/end`, `margin-inline-start/end`, `padding-block-start/end`) used throughout. Note: the "12 declarations" count from the audit no longer matches — `global.css` alone now carries 30+ such longhands, so later edits added more; the fix itself (no shorthands) is what was re-verified, not the count. `inset-inline: 0` (`global.css:842`) and `inset-block: 0` (`global.css:786`) remain, but esbuild lowers those (per the guard test's own comment); no one-sided `inset-inline-start/end` declarations exist in any of the four files (only a comment at `global.css:1704`).
3. **`100dvh` fallback — SUPERSEDED, as the Update says, and the superseding fix is in place.** No `dvh` in any of the four CSS files. Heights use `calc(var(--vh, 1vh) * N)` and `var(--app-h, ...)`; `apps/web/src/viewportHeight.ts` (live) sets `--vh` and `--app-h` in px from `window.innerHeight` and documents that `100vh` computes to 0 in the Android WebView shell. Precision note: the Update's "has no vh units" is slightly overstated — literal `1vh` still appears as the fallback inside `calc(var(--vh, 1vh) * ...)` (15 `vh` matches in `global.css`, all inside those fallbacks or the `vh-short` class name). Harmless only while the JS shim runs; if `viewportHeight.ts` fails to run, the fallback is 0 on Chrome 83. The lead's call whether that fallback should be a px value instead.
4. **Guard test `src/styles/oldWebView.test.ts` — FIXED, still present.** File exists live; its three checks (no logical shorthands, `dvh` paired with a `vh` fallback, no one-sided `inset-inline-start/end`) would pass against the current CSS — verified by grep over all four imported files, not by running the test suite.

### Audit results — re-checked
- **Key parity: was 941 / 941, now 968 / 968.** The count grew by 27 keys since the audit; parity still holds. Audit script run live against current `translations.ts`: `missing_in_ar: 0`, `missing_in_en: 0`, `placeholder_mismatch: 0`, `empty: 0`, `keys ar=968 en=968`. (Original 941 figure left as written; the new count is the checked source, `translations.ts` at live HEAD.)
- **Identical in both languages — unchanged, still intentional:** `ruleMitre` ("MITRE") and `langEnglish` ("English (LTR)") are the only two `same_as_en` hits in the live script run.
- **Latin text inside Arabic:**
  - `sfStep2` — FIXED since the audit: ar is now "2. راجع ملف التعريف", no Latin at all; guarded by `apps/web/src/i18n/arCopy.test.ts` ("sfStep2 drops the English word manifest"). The audit's candidate entry for `sfStep2` is closed.
  - `promptPlaceholder` — FIXED since the audit: ar now names "المخطّط", no "Planner"; guarded by `arCopy.test.ts`.
  - `workspaceSlug` — FIXED since the audit: ar is now "معرّف مساحة العمل", no Latin; guarded by `arCopy.test.ts`.
  - `sfErr*` validation errors — STILL OPEN as worded: raw identifiers remain in live ar strings (`egress_allowlist` in `sfErrBAD_EGRESS`, `allowed_tools` in `sfErrTOOLS_TYPE`, `permissions` in `sfErrPERMISSIONS_TYPE`, `max_cost_usd` in `sfErrBAD_COST`, `budget_limits` in `sfErrBUDGET_TYPE`, `execution_policy` in `sfErrEXEC_POLICY_TYPE`, `steps` in `sfErrBAD_STEPS`). The audit's own judgement stands — acceptable if the foundry stays an advanced screen; owner's/lead's call, unchanged.
  - `sfDroppedTools`, `sfEgressDenied` — UNCHANGED as described: the only Latin is the `{tools}` / `{host}` placeholder tokens, not prose.
  - `lockdownHowDisable` (production, staging), `auditFilterAction` (`auth.login` example), `memoryExpiresOn` (`{date}` placeholder) — UNCHANGED, still as the audit describes them; fine per the audit.
  - `qaPreviewBanner` — STILL OPEN: still contains `?qa={mode}` in both languages; the LTR-span wrap was not done. Dev/QA only, as the audit says. (The audit script flags it under `latin`: `QA`, `qa`, `mode`.)
  - Note on the script's live `latin: 41` total: most hits are placeholder tokens (`{tools}`, `{host}`, `{items}`, `{date}`, `{field}`) or allow-listed brands (MITRE, Docker, IP, CIDR, CSRF) — not prose leftovers. The named candidates above are the ones that matter.
- **`youPrefix` / `draftPrefix` trailing space — unchanged, still intentional.** Live script run: `spacing` flags exactly those two keys; both ar values still end with a space ("أنت: ", "مسودة: ").

### Not covered by the Chrome 83 fix — re-checked
- **Flexbox `gap` — STILL OPEN, essentially unchanged.** Live count over all 121 tsx files under `apps/web/src/`: 119 inline `gap:` uses in 37 files (audit said 118 — one more, within noise of later edits). Spot-checked: these are real flex rows, e.g. `components/ui.tsx` (`display: "flex"` + `gap: 8`), and `wave8.css` has 7 `gap:` uses including flex contexts (`.w8-fullpage-actions`, `.w8-status`, `.w8-onb-step`, `.w8-row` are `display: flex`/`inline-flex` with `gap`). The built-bundle count (73) could not be re-verified — no build is run for this task. The audit's decision point stands: per-component margin work, or state the emulator as unsupported for spacing polish, or test on a newer WebView.
- **`:has()` — CLOSED, fixed a different way.** No `:has(` in any of the four shipped CSS files (it is gone entirely). The PWA install banner no longer relies on a `:has()` rule to stay off the login card: `apps/web/src/pwa/InstallPrompt.tsx:22` (live) gates it in JS — "Only offer install once signed in: on the login/register screen the fixed banner covers the form buttons." So on Chrome 83 the banner does not show on the login card at all; the cosmetic caveat no longer applies.

### Next in this front — still open
- **Rendered AR pass at 390 and 1280 px — STILL OPEN.** No evidence in the repo of screenshots or a completed rendered pass. Partial support exists: `tools/android-smoke/smoke.mjs` (live) has step `6c Arabic pass of the 5 screens` (line 443), and the `vh` guards the Update names — steps 3b (line 167, "login card vertically centered (vh-independent layout)"), 5b (line 213, "drawer fills the viewport height"), 6a (line 253, "conversation layout") — all exist live, with 6a also probing `100vh`/`100dvh` units directly (line 279). The rendered pass itself still needs the lead's QA session or the `?qa=` preview mode.

### Numbers-and-dates second pass (2026-12-05 11:23 +03, task 184)

Scope: every count, date and percentage in this file, re-checked against live `main`
fetched 2026-12-05 11:23 +03 (latest known commit `3211453d`, "MUSE_TASKS: batch 7
(179-228)", per the lead's 11:16 MUSE_CHAT.md review; the fetched tree has no embedded
hash, so the commit is recorded as latest-known, not re-derived). Method:
`scripts/ar_copy_audit.py` run locally against the live `translations.ts`, plus grep over
the live CSS, `translations.ts`, `tools/android-smoke/smoke.mjs` and all tsx files under
`apps/web/src/`; the audit-base figure was recomputed from `translations.ts` at commit
`3144ee7e` and the 10:41 figure from `translations.ts` at `9402a78c`, both fetched by SHA
via raw.githubusercontent.com. No build or test run. No percentages appear anywhere in
this file. No UI string was removed or altered.

#### Recomputed counts (live now)
- **Key parity: 969 / 969** (was 968 / 968 at the 10:41 check, HEAD `9402a78c`).
  Audit script run live: `missing_in_ar: 0`, `missing_in_en: 0`,
  `placeholder_mismatch: 0`, `empty: 0`, `keys ar=969 en=969`, `same_as_en: 2`
  (`ruleMitre`, `langEnglish`), `latin: 41`, `eastern_digits: 0`, `spacing: 2`
  (`youPrefix`, `draftPrefix`). Net change since the 10:41 check: +1 key, added
  `copyFailedMsg`, 0 removed. Net change since the audit base `3144ee7e`: +28
  (28 added, 0 removed) — the audit's original **941 / 941 was recomputed from the
  audit-base commit and is correct**; the first-pass note "grew by 27" (941 → 968)
  is arithmetically correct, and the growth is now 28 (941 → 969).
- **tsx files: 124** under `apps/web/src/` (was 121 at the 10:41 check — 3 files
  added since). Inline `gap:` uses in tsx: **119 in 37 files — unchanged** since the
  10:41 check. Audit-time figure was 118; the drift (+1) is from later edits.
- **Logical longhands: 33**, all in `global.css` (first pass said "30+"). Logical
  shorthands (`padding-inline:` / `margin-inline:` / `padding-block:` /
  `margin-block:`): **0** in all four shipped CSS files — the fix still holds.
- **`vh` matches in `global.css`: 15 — unchanged.** All 15 verified line by line:
  7 are `calc(var(--vh, 1vh) * …)` fallbacks (lines 41, 279, 370, 1099, 1395, 1428,
  1890), 1 is the comment at 1427, 7 are the `vh-short` class name (lines 2650–2656).
- **`dvh`: 0 in the four CSS files — unchanged.** The only 2 `dvh` matches under
  `src/styles/` are inside `oldWebView.test.ts` itself (test-code strings, lines 40
  and 45), not shipped CSS.
- **`:has(`: 0 in the four CSS files — unchanged.**
- **`latin: 41` — unchanged** since the 10:41 check (same 41 hits, same keys).
- **`sfStep1/2/3` ar values unchanged**: "1. صف المهارة", "2. راجع ملف التعريف",
  "3. تشغيل تجريبي واختبار ونشر" (Western digits, `translations.ts` lines 819–821).

#### Corrections to the first-pass review notes above
- **Guard test has FOUR checks, not three.** `oldWebView.test.ts` contains four
  `it(` blocks: (1) reads non-empty CSS, (2) no logical shorthands, (3) `dvh`
  paired with a `vh` fallback, (4) no one-sided `inset-inline-start/end`. The first
  pass counted only the three CSS-rule checks and missed the non-empty-read check.
- **Line numbers shifted since 10:41:** `inset-block: 0` is now `global.css:823`
  (was 786); `inset-inline: 0` is now `global.css:879` (was 842). Both still exist
  and are still lowered by esbuild per the test's comment.
- **`global.css:1704` is no longer "only a comment".** Line 1704 is now a real
  declaration, `inset-block-start: 8px` (the `.skip-link` rule, added since the
  10:41 check); the comment mentioning `inset-inline-start` moved to line 1742.
  This is a block-axis one-sided inset, not the inline-axis form the guard test
  bans, so the test still passes — but the first-pass claim about line 1704 is stale.
  No `inset-inline-start/end` declaration exists in any of the four CSS files
  (only that comment at 1742).

#### Unchanged since the 10:41 check (re-verified, same values)
- Smoke steps: 3b line 167, 5b line 213, 6a line 253, unit probe line 279,
  6c line 443 in `tools/android-smoke/smoke.mjs` (560 lines). Step 6c's "5 screens"
  is exact: the `screens` array lists 5 entries (dashboard, conversations, tasks,
  memory, documents).
- `wave8.css` `gap:` uses: **7 — unchanged.**
- `viewportHeight.ts` exists live; `sfStep` values, `latin: 41`, `same_as_en: 2`,
  `eastern_digits: 0`, `spacing: 2` all as above.

#### Audit-time figures (2026-12-04, branch b7/ar-rtl-audit, base 3144ee7e) — no live source, kept as-of
- **Built-bundle counts cannot be re-verified without a build (none run for this
  task):** "21 + 7 + 2 uses" of the logical shorthands in the built bundle
  (arithmetic: 21 + 7 + 2 = **30**, correct) and "73 `gap:` in the built CSS".
  Both stand only as audit-time figures from the 2026-12-04 audit; do not quote
  them as current.
- **"12 declarations" rewritten** is audit-time; the live count is 33 longhands
  (see above) because later edits added more. The fix (no shorthands) is what was
  re-verified, not the count.

#### Dates and version numbers
- Audit date **2026-12-04 was a Friday**; "the Saturday handover" in the audit is
  therefore **Saturday 2026-12-05** (verified with `date`).
- **390 and 1280 px** are the planned widths for the rendered AR pass, not measured
  claims — no source needed, still open (no rendered pass found in the repo).
- Chrome version numbers, sources: flex `gap` is Chrome **84+** (July 2020,
  caniuse); `dvh` is Chrome **108+** (caniuse/MDN baseline); CSS logical-property
  longhands are Chrome **69+** and the shorthands Chrome **87+** (MDN baseline
  data) — consistent with the audit's "Chrome 69+" for the longhands and with the
  guard test's own "(Chrome 87+)" label for the shorthands. "Chrome 83 ignores
  them" (the shorthands) follows from 87 > 83. No conflict.

#### Conflicts with other docs (live count is now 969, these still say 968)
- `docs/AR_REVIEW.md:622` — "live `ar` holds 968 keys".
- `docs/AR_ERROR_COPY.md:4` and `:150` — "968 مفتاحًا" / "كل مفتاح عربي (968)".
- `docs/AR_EN_PARITY.md:16` and `:18` — "968 ar keys / 968 en keys" and "zero
  `اً` violations in all 968 ar values" (dated 2026-12-05).
  All three were correct at the 10:41 check (968) and are now one key behind live
  (`copyFailedMsg` added since). They need a refresh to 969, or an as-of date;
  not changed here — this task touches this file only.
- No other doc states a conflicting gap count, Chrome version, or date for the
  claims in this file. Other docs agree on Chrome 83 as the emulator WebView
  (e.g. `docs/release/V0_1_KNOWN_LIMITS.md:34`, `docs/POST_V1_PLAN.md:129`).

#### Open
- Refresh the three 968-key docs above to 969 (owner/lead's call; out of scope here).
- The built-bundle figures (30 shorthand uses, 73 `gap:`) stay unverified until a
  build is run; the lead verifies.
- The new `inset-block-start: 8px` (skip-link, `global.css:1704`) is outside the
  guard test's inline-axis ban — lead's call whether the test should also cover
  one-sided block-axis insets.

## Source: AI-Platform/docs/AR_WAVE678_WORDING.md

## Review notes (2026-12-05)

Status of each candidate above, checked 2026-12-05 against live
`apps/web/src/i18n/translations.ts` (main tip; verified identical for every
key below at base commit 68c3855) and, for section D,
`apps/api/app/digest_api.py`. `arCopy.test.ts` was read first: tanwin is
tanwin-then-alef (ًا, never اً) and `sfStep2` has no "(manifest)". Statuses:
applied / partially applied / open. Original findings above are unchanged.

### A. Mixed register inside a single string (highest priority)

1. `healthWorkerAlarm` — **partially applied**. The calque is fixed:
   "عامل المهام" is now "منفّذ المهام", matching reviewed `healthWorker`
   ("منفّذ المهام", guarded by `arCopy.test.ts`). Current value:
   "تنبيه: منفّذ المهام متوقف منذ أكثر من دقيقتين. المهام الجديدة ما رح
   تشتغل قبل ما يرجع." The register mix remains: the first half is still
   MSA ("متوقف منذ أكثر من دقيقتين") while the second half is Levantine.
2. `personaToneHint` — **applied**. Now "اسحب لتضبط نبرة ردود المساعد. ما
   بتغيّر شخصية المساعد نفسها." (Levantine imperative "لتضبط" replaces
   the MSA "لضبط").
3. `uploadingFile` — **applied**. Now "جارٍ رفع {name}" — the full-MSA
   option from the finding, guarded by `arCopy.test.ts`
   (`uploadingFile` contains "جارٍ رفع").

### B. MSA placeholder blocks vs the Levantine target

- `w8NotFoundBody` — **applied**. Now "هالعنوان مش موجود. تأكد من الرابط
  أو ارجع للتطبيق." — the exact Levantine wording suggested.
- `w8OnbTitle` — **applied**. Now "ابدأ من هون" (Levantine "هون").
- `w8OnbTask` — **open**. Unchanged: "أنشئ مهمة" (still the MSA
  imperative).
- `w8Print` — **applied**. Now "اطبع هالصفحة" — the exact wording
  suggested.
- `w8CaptureSaved` — **applied**. Now "انحفظ بالذاكرة." (Levantine).
- `skillRunsEmpty` — **partially applied**. Grammar fixed: now "لا توجد
  تشغيلات بعد لهذه المهارة." (feminine agreement, guarded by
  `arCopy.test.ts`), but the register is still MSA, not the suggested
  Levantine "ما في تشغيلات لهالمهارة لسا."
- `approvalBulkApprove` — **open**. Unchanged: "الموافقة على المحدد".
- `approvalBulkReject` — **open**. Unchanged: "رفض المحدد".
- `approvalSelectAll` — **partially applied**. Hamza fixed: now "تحديد كل
  المعلّقة" (was "المعلقة"), but still MSA.
- `tablePrev` / `tableNext` / `tablePageOf` — **open**. Unchanged:
  "السابق" / "التالي" / "صفحة {page} من {pages}". (The audit itself
  notes MSA is acceptable for pagination.)

Note: the audit's "~67 keys" count for the `w8*` block checks out — 67
`w8*` keys in the `ar` block of `translations.ts`.

### C. Duplicate copy with divergent wording

- `w8StatusFrozen` — **open**. Unchanged: "مغلقة للتطوير. تسجيل الدخول
  متوقف حاليًا." The duplication with reviewed `freezeNotice` ("المنصة
  مغلقة مؤقتًا لأعمال التطوير والتحسين، وستعود قريبًا بإذن الله. شكرًا
  لصبركم.") is still present; no alignment has happened.

### D. Server-side strings bypass i18n entirely

- Daily digest — **applied**. `apps/api/app/digest_api.py` now has a
  per-user locale branch: it reads `pref_lang` from `user_settings`
  (W29) and selects from `_DIGEST_STRINGS`, with an Arabic entry:
  title "ملخص اليوم", body "خلصت {tasks} مهمة اليوم، وفي {approvals}
  موافقة بانتظارك." English stays the default and is byte-identical to
  the pre-i18n strings. Caveat, from the code comment itself: the Arabic
  wording is a "Levantine-voice placeholder pending Ali's review"
  (docs/AR_WAVE678_WORDING.md), so the copy still awaits the owner's
  wording pass.

### E. Grammar / calque nits in the MSA placeholders

1. `w8CiHelp` — **applied**. The MSA sentence is gone; rewritten in
   Levantine: "الصف الأول عناوين فيها عمود الاسم، وإذا بدك البريد
   الإلكتروني والهاتف والملاحظات. لحد 200 صف و200 كيلوبايت."
2. `w8RiHelp` — **applied**. Rewritten in Levantine: "بيعيد تضمين النص
   المحفوظ للمستند بنموذج التضمين الحالي. استخدمه إذا البحث ما عاد
   يلاقي مستند." ("تضمين" for embeddings kept, as the finding allows.)
3. `w8CaptureRejected` — **applied**. Rewritten in Levantine: "ما انحفظ.
   شكله محتوى مش مفيد أو مكرر." (the "يبدو كـ" calque is gone).
4. `w8CiReasonLimit` — **applied**. Now "وصلت للحد الأقصى لجهات
   الاتصال" — the Levantine "وصلت" replaces "تم بلوغ".
5. `w8StatusUnreachable` — **applied**. Rewritten in Levantine:
   "الخدمة ما ردّت. يمكن عم تفيق، جرّب مرة تانية بعد دقيقة." (the
   "إقلاع" calque is gone).
6. `w8ErrorBody` — **applied**. Now Levantine: "الصفحة واجهت خطأ مش
   متوقع. بياناتك بأمان. أعد التحميل وجرّب مرة تانية." — no tanwin
   needed in the Levantine reading.

### Tally (21 items)

- Applied: 13 — A2, A3; B `w8NotFoundBody`, `w8OnbTitle`, `w8Print`,
  `w8CaptureSaved`; D digest; E1–E6.
- Partially applied: 3 — A1 (`healthWorkerAlarm`, calque fixed, register
  still mixed), B `skillRunsEmpty` (grammar fixed, still MSA), B
  `approvalSelectAll` (hamza fixed, still MSA).
- Open: 5 — B `w8OnbTask`, `approvalBulkApprove`, `approvalBulkReject`,
  `tablePrev`/`tableNext`/`tablePageOf`; C `w8StatusFrozen` duplication.

### Verification (2026-12-05)

- `docs/AR_WAVE678_WORDING.md`, `apps/web/src/i18n/translations.ts`,
  `apps/web/src/i18n/arCopy.test.ts`, and
  `apps/api/app/digest_api.py` all fetched live (HTTP 200) from
  `raw.githubusercontent.com/aliwakkaf103-collab/My-workspace/main/...`.
- Every status above was set by comparing the quoted string in the
  finding with the live value in `translations.ts` (ar block); no value
  was taken from memory. The `w8*` count (67) was counted from the live
  file. The digest status was checked against the live `digest_api.py`,
  including the `pref_lang` lookup and the `_DIGEST_STRINGS` table.
- `translations.ts` at base commit 68c3855 was also fetched and
  compared: it differs from the main tip elsewhere, but is identical
  for all 21 keys checked here, so every status holds against the base
  commit too. `AR_WAVE678_WORDING.md` is byte-identical at 68c3855 and
  at the main tip.
- No product strings were modified by this task; only this notes
  section was added to the doc. No build or test run was done — the lead
  verifies.

### Second pass — Arabic read-through (2026-12-05)

Read-through of every Arabic sentence in this doc (original findings and
the 2026-12-05 review notes above), as a Syrian reader. Register kept as
written; no sentence was rewritten here — unsure sentences are listed
below for the owner/lead. Base: main HEAD `3211453d`.

Re-verification at the new HEAD: all 21 statuses were re-checked against
live `translations.ts` at `3211453d` and all still hold — the open and
partial items are unchanged (`w8OnbTask` "أنشئ مهمة",
`approvalBulkApprove` / `approvalBulkReject`, `tablePrev` / `tableNext` /
`tablePageOf`, `w8StatusFrozen`, `healthWorkerAlarm` still register-mixed,
`skillRunsEmpty` still MSA, `approvalSelectAll` still MSA). Two quoted
values have grown a second sentence since the notes were written; the
statuses are unaffected: `w8CaptureRejected` is now "ما انحفظ. شكله محتوى
مش مفيد أو مكرر. جرّب بجملة أوضح." and `w8CiReasonLimit` is now "وصلت
للحد الأقصى لجهات الاتصال. احذف بعض جهات الاتصال وحاول مرة تانية."
(`arCopy.test.ts` guards re-checked live: `skillRunsEmpty`,
`uploadingFile`, `healthWorker` / `healthWorkerAlarm` — all as noted.)

Digits and tanwin scan of this file: no Eastern Arabic digits anywhere;
tanwin is tanwin-then-alef throughout (حالًا, مؤقتًا, قريبًا, مستندًا).
The single alef-then-tanwin occurrence (line 102) is the intentional
"never اً" citation, not an error.

Reads naturally, no change: `w8NotFoundBody` "هالعنوان مش موجود. تأكد من
الرابط أو ارجع للتطبيق.", `w8OnbTitle` "ابدأ من هون", `w8Print` "اطبع
هالصفحة", `w8CaptureSaved` "انحفظ بالذاكرة.", `w8CaptureRejected` (first
sentence), `w8CiReasonLimit` (first sentence), `w8StatusUnreachable`
"الخدمة ما ردّت. يمكن عم تفيق، جرّب مرة تانية بعد دقيقة.",
`personaToneHint`, `w8RiHelp`, and `uploadingFile` "جارٍ رفع {name}"
(consistent MSA, as the finding chose).

Unsure sentences — listed, not rewritten:

1. `w8ErrorBody` (applied rewrite): "الصفحة واجهت خطأ مش متوقع.
   بياناتك بأمان. أعد التحميل وجرّب مرة تانية." — "أعد التحميل" is an
   MSA imperative inside an otherwise Levantine sentence; the register
   mix the finding warned about is reintroduced here. Levantine would
   say "أعيد التحميل" or "حدّث الصفحة". Owner/lead to decide.
2. `w8CiHelp` (applied rewrite): "الصف الأول عناوين فيها عمود الاسم،
   وإذا بدك البريد الإلكتروني والهاتف والملاحظات. لحد 200 صف و200
   كيلوبايت." — "الصف الأول عناوين" (plural predicate for a single row)
   reads off, and the "وإذا بدك…" clause dangles. Owner/lead to decide
   whether to smooth it.
3. Digest Arabic body (`digest_api.py`, `_DIGEST_STRINGS["ar"]`): "خلصت
   {tasks} مهمة اليوم، وفي {approvals} موافقة بانتظارك." — singular
   "مهمة" / "موافقة" with a variable count reads wrong for any count
   other than 1 (e.g. "خلصت 5 مهمة"). Needs a plural-aware form or a
   count-neutral phrasing. Owner/lead to decide; the code comment
   already marks this copy as pending Ali's review.
4. `healthWorkerAlarm` — no new finding: the register mix noted as
   partially applied above is confirmed still present ("متوقف منذ أكثر
   من دقيقتين" MSA + "ما رح تشتغل قبل ما يرجع" Levantine).

No product strings were modified by this task; only this notes section
was added to the doc. No build or test run was done — the lead verifies.

### Fourth pass — structure and terms (2026-12-05)

Structure-and-terms pass only (duplicate/contradictory headings, broken
tables, terms vs `docs/GLOSSARY_AR_EN.md`). Base: batch-8 HEAD
`51f45025`. No facts or numbers were changed; no original finding was
rewritten. Every live value below was re-checked against
`apps/web/src/i18n/translations.ts` at `51f45025` (ar block).

Headings: sections A–E appear twice — once as `##` findings (lines 14–68)
and once as `###` status mirrors under Review notes (lines 105–164).
That is intentional mirroring, not duplication: the mirrors carry the
applied/open statuses, and their text now matches the findings headings
exactly. The one mechanical fix in this pass: the `### A` mirror had
dropped the "(highest priority)" qualifier from the `## A` heading; it
is restored so all five mirrors match. No heading contradicts another:
"## Summary" (3 register-mixing keys) agrees with the Tally, and the
Tally arithmetic checks out (13 applied + 3 partially applied + 5 open
= 21).

Tables: the file contains no markdown tables (no `|` lines), so there
are no broken tables to fix.

Terms vs glossary: every glossary Arabic term used in this file matches
the glossary — مستند (Document, 5 uses), مهمة (Task, 7), موافقة
(Approval, 5), مهارة (Skill, 4), ميزانية (Budget, 1, in quoted
`budgetSaved` "انحفظت حدود الميزانية."), قريبًا (Soon badge, 3, incl.
quoted `freezeNotice` "ستعود قريبًا"). No glossary term is used with a
different Arabic rendering anywhere in the file. The `w8*` count in the
notes also checks out at this base: 134 `w8*` lines in
`translations.ts`, 67 ar + 67 en.

Digits and tanwin re-scan: no Eastern Arabic digits anywhere; tanwin is
tanwin-then-alef throughout (14 occurrences of ًا). The alef-then-tanwin
string اً now occurs twice (lines 102 and 236) — both are the intentional
"never اً" citations, not errors. (The second-pass note counted one
because its own section added the second citation.)

Open/partial statuses re-verified unchanged at `51f45025`:
`w8OnbTask` "أنشئ مهمة" (`translations.ts:919`),
`approvalBulkApprove` "الموافقة على المحدد" (`:693`),
`approvalBulkReject` "رفض المحدد" (`:694`),
`tablePrev` / `tableNext` / `tablePageOf` "السابق" / "التالي" /
"صفحة {page} من {pages}" (`:966`–`:968`), `w8StatusFrozen`
"مغلقة للتطوير. تسجيل الدخول متوقف حاليًا." (`:894`) vs
`freezeNotice` (`:25`), `healthWorkerAlarm` still register-mixed
(`:957`), `skillRunsEmpty` "لا توجد تشغيلات بعد لهذه المهارة." (`:960`),
`approvalSelectAll` "تحديد كل المعلّقة" (`:691`).

Judgement calls — listed, not changed:

1. Bare "الذاكرة" in quoted `w8CaptureSaved` "انحفظ بالذاكرة."
   (`translations.ts:910`) vs glossary "عنصر ذاكرة" (Memory item) and
   live nav label `navMemory` "الذاكرة طويلة الأمد"
   (`translations.ts:399`). "الذاكرة" here is the generic feature word,
   not a memory item, and the string is a live quoted value — not a
   glossary deviation. Whether capture copy should say "الذاكرة طويلة
   الأمد" is for the owner/lead.
2. "منفّذ المهام" (`healthWorker` / `healthWorkerAlarm`) has no glossary
   entry, but it is the live label guarded by `arCopy.test.ts:91-92`
   and matches the doc — no change.
3. "تضمين" for embeddings (`w8RiHelp`, `translations.ts:938`) has no
   glossary entry; the original finding already allows it — no change.
4. The `w8StatusFrozen` / `freezeNotice` duplication (section C, open)
   is a wording-alignment decision for the owner/lead, not a mechanical
   fix — left as is.
5. None of the lead/owner-reserved items (P9 vs P9.1 verdict, ten vs
   50-domain matrix, traceability path prefix, root README items 1–7,
   endpoint-count drift) is mentioned in this file, so nothing here
   touches them.

No product strings were modified by this task; only this notes section
was added to the doc and the one heading qualifier restored. No build or
test run was done — the lead verifies.

## Source: AI-Platform/docs/BACKLOG.md

## Review notes (2026-12-05)

Scope of this review: wording and consistency only. Item order unchanged
(B111-B140, 30 items, 6 per lane, verified present and in order). Neither
reviewed file contains Arabic wording (0 Arabic characters; no "اً", no
"(manifest)"), so the arCopy.test.ts rules (tanwin-then-alef ًا; sfStep2 has no
"(manifest)") required no change. Files checked live against main on
2026-12-05; each note names its checked source. Anything not listed as
verified below is left as written because it could not be checked from a
doc/code fetch alone (CI history, runtime behaviour, emulator evidence);
the lead verifies at implementation time.

- B111 — verified: `docs/COVERAGE_CI.md` (live) confirms the B090 finding
  (no coverage tooling installed) and the baseline (web 124 files / 571
  tests; API 1947 tests collected).
- B112 — verified in part: `apps/api/app/main.py:501-502` defines
  `_set_auth_cookies` using `effective_cookie_secure`, and the
  `ai_access_token` / `ai_refresh_token` / `ai_csrf_token` names are present.
  Whether a live `Set-Cookie` has ever been asserted could not be checked
  here; left as written.
- B113 — verified: `render.yaml` (live) declares no `SUPPORT_` keys, and
  `apps/api/app/support_api.py` returns `None` for both `email` and
  `whatsapp` when unset.
- B115 — correction: the risk note says "pin the generator's sort order
  first", but `scripts/gen_api_reference.py` (live) already sorts paths
  (line 24) and groups (line 40). The sort-order prerequisite is already
  met on live main; lead to confirm the risk note can be dropped.
- B116 — verified in part: `ERROR_COPY_BY_CODE` exists in
  `apps/web/src/api/errorCopy.ts:14`. Full coverage of every API error code
  was not checked here.
- B117 — CORRECTED (task 345, 2026-12-05, checked at base 39aaf91): the
  item text above is now rewritten as a decision, replacing the inverted
  wording. Verified live at 39aaf91: `apps/web/src/drafts.ts:4-6` states
  logout and session expiry KEEP drafts so the same user finds the text
  again on the next sign-in, and a different account signing in wipes the
  previous account's drafts; `setDraftScope` (`drafts.ts:13-26`) wipes on
  account switch via `purgeOtherUsers` (`drafts.ts:28-36`), wired at
  sign-in in `apps/web/src/App.tsx:402`. `handleLogout` (`App.tsx:346-357`)
  only clears the scope (`setDraftScope("")`, with the comment "B117:
  drafts stay (scoped to this user) so they are back after the next
  sign-in") and never calls `purgeDrafts`; `purgeDrafts(false)` is the
  explicit wipe ("e.g. logout from all devices", `drafts.ts:63-65`). A
  repo-wide sweep of `apps/web/src` (226 files at 39aaf91) found the only
  production `purgeDrafts` call is `purgeDrafts(true)` at startup
  (`App.tsx:27`, legacy unscoped keys only); no production caller of
  `purgeDrafts(false)` exists. The behaviour is already covered by
  `apps/web/src/drafts.test.ts:102-145` ("B117: drafts survive logout and
  session expiry"). Open: the owner decision (keep vs purge) — see the
  item's acceptance line.
- B118 — verified: `apps/web/src/components/WakingHint.tsx` keeps a local
  `WAKING_HINT_COPY` dict (line 7) and never references `translations`.
- B121 — verified in part: `notifySessionExpired` exists in
  `apps/web/src/api/sessionExpiry.ts:6` and only dispatches the
  session-expired event; the file's own comment says the app returns to the
  login screen. The return-to-after-re-login behaviour is a proposed
  enhancement, as written. Related observation (not a doc change):
  `SESSION_EXPIRED_COPY` in the same file also holds AR/EN strings outside
  `translations.ts`, the same pattern B118 fixes for `WakingHint`.
- B122 — verified in part: `swUpdateReady` keys exist in
  `apps/web/src/i18n/translations.ts`.
- B129 — partially verified, line numbers approximate:
  `apps/api/app/main.py` has 5748 lines on live main; system-prompt markers
  appear near lines 3017 and 3209 but not near 3234 (within +/-5 lines).
  Treat the line numbers as approximate; verify at implementation time. The
  owner name is deliberately not reproduced here.
- B130 — NOT verified: the claim that `chat-samples/*.html` contain real
  third-party contact details could not be checked (GitHub API
  unauthenticated rate limit; no exact file paths in the item). Left as
  written; implementation must verify before any scrub, and must not
  reproduce contact details in the patch.
- B132 — verified: `Idempotency-Key` is in the CORS `allow_headers` list
  (`apps/api/app/main.py`, around line 269) and two endpoints accept it
  (around lines 2043, 2366).
- B133 — verified: `apps/web/src/api/client.ts` stores tokens in
  `localStorage` (lines 31-33) with a comment noting the trade-off.
- B134 — verified in part: `apps/api/app/analytics.py:52` logs the
  `POSTHOG_PROJECT_TOKEN is not configured` warning, as stated for the
  server side. The web-bundle half (only the public key ships) was not
  checked here.
- B135 — wording: "the support-contact doc (`docs/` B100 deliverable)"
  names no file; B100 is a master-list item not in this file. Lead to name
  the file.
- B136 — verified in part: `docs/API_REFERENCE.md` mentions the 175-path
  route list, and `scripts/check_api_reference.py` exists.
- B114, B119, B120, B123-B128, B131, B137-B140 — not independently
  verifiable from doc/code fetches (CI run history, emulator evidence,
  runtime behaviour, Play Console answers); left as written.
- Cross-references: the B113 -> B119 -> B135 -> B138 chain is consistent
  (nulls until B113 lands; doc update after B113; runbook entry for the
  null case). The header cites audit findings B052, B053, B057, B060-B062,
  B065, B069, B070 that no item in B111-B140 ties to by number (only B029,
  B048, B063, B087, B090 appear in item evidence notes) — lead to confirm
  those are covered elsewhere or intentionally deferred. B127's "pairs with
  B005/B035" refers to master-list items not in this file; not verified.

- Numbers-and-dates second pass (task 163, 2026-12-05):
  - Item counts verified: 30 items total, B111-B140 complete with no gaps,
    6 per lane (Tests and CI B111-B116, UI B117-B122, Performance B123-B128,
    Security B129-B134, Docs B135-B140).
  - B111 baseline verified against `docs/COVERAGE_CI.md` (live main):
    web 124 files / 571 tests, API 1947 tests collected, dated 2026-12-05.
    Conflict in the source doc, not changed here: the per-directory file
    split in COVERAGE_CI.md adds to 123
    (41+22+20+11+9+7+5+3+2+1+1+1), one short of the 124 headline; lead to
    reconcile in COVERAGE_CI.md.
  - B136: the 175-path figure now carries its as-of date (2026-12-05, per
    `docs/API_REFERENCE.md` line 22). Live `openapi.yaml` on main now lists
    176 top-level paths, so the 175 figure is dated, not current; the
    freshness-date convention in B136 is the right fix for exactly this
    drift.
  - Dates: the only date in the file is 2026-12-05 (header and review
    notes); consistent, no stale date found.
  - Unverified, left as written: B114 run IDs (47441323642, 47433352507,
    47432286688) need CI history, and the open-item count behind the
    "100 or more open items" rule needs the master list B001-B110, which
    is not in this repo. `docs/BOARD.md` (live) confirms the 100-plus rule
    applies to the B-series backlog, not the board's 100 tracks.
  - B127 (30-row / 10-row / empty), B124 (weekly), B125 (monthly), B140
    (monthly) and B114 ("three consecutive green runs") state proposed
    measurements or cadences, not claims; nothing to verify.

## Source: AI-Platform/docs/BACKLOG_PROCESS.md

## Review notes (2026-12-05)

Scope of this review: wording and consistency only. This file contains no
Arabic wording, so the arCopy.test.ts rules (tanwin-then-alef ًا; sfStep2 has
no "(manifest)") required no change. Checked live against main on
2026-12-05; each note names its checked source.

- Lane coverage: the title and lane table cover B001-B110 only; the
  B111-B140 batch in `BACKLOG.md` reuses the same five lanes but has no
  lane mapping here. Lead to confirm the same lanes apply or extend the
  table.
- Rule 1 staleness: "Work on a branch named `b7/...`" does not match
  current coordination, which uses `muse/<topic>` branches (this review's
  branch is `muse/backlog-doc-review`, per the lead's protocol). Lead to
  reconcile; not rewritten here.
- Rule 2 verified: `tests/unit/test_docs_b7.py` exists on live main.
- Consistency question: "The list lives in `BACKLOG.md` (owned by the
  lead)" vs `BACKLOG.md`'s "The master list B001-B110 lives with the lead"
  — `BACKLOG.md` currently carries only the proposed B111-B140 batch, so it
  is unclear whether the master list is in this file or held separately.
  Lead to clarify.
- The 100-plus open-items rule is stated consistently in both files. The
  voice-note reference (voice 61280415, 2026-12-05 02:49) could not be
  checked from a doc fetch; left as written.

Second pass — links and paths only (2026-12-05, base 3211453d):
- `BACKLOG.md` resolves: `docs/BACKLOG.md` exists on live main (HTTP 200);
  there is no `BACKLOG.md` at the `AI-Platform/` root (HTTP 404), so the
  bare name only works as a same-directory reference from `docs/`. Not
  plainly wrong; lead to confirm whether it should be written
  `docs/BACKLOG.md`.
- `tests/unit/test_docs_b7.py` exists on live main (HTTP 200).
- No URLs are named anywhere in this file, so there is nothing to check
  externally.
- No plainly wrong path found; no path changed in this pass.
- Open: the note above names `muse/backlog-doc-review` as "this review's
  branch", but no such branch exists on the remote (no `muse/*` branch
  listed at all) and this task's assigned branch is
  `muse/p3-backlog-process`. Cannot decide whether the name was a planned
  branch that was never pushed or a wrong name; left as written.

## Source: AI-Platform/docs/BACKUP_STATUS.md

## Review notes (2026-12-05)

Task 49 (backup status review): dates and numbers in this file, checked against the live sources. Nothing in the body above was changed; facts stay as written unless a checked source says otherwise.

Dates: this file states no calendar dates. (The restore proof it points to is dated in `docs/DISASTER_RECOVERY.md`: a restore was proven on 2026-12-03.)

Numbers checked against code (source named here; the body itself does not name these sources):

- `A30_BACKUP_MAX_AGE_DAYS` default 8 — `apps/api/app/services/monitors.py:113` (`float(os.getenv("A30_BACKUP_MAX_AGE_DAYS", "8"))`).
- Report timeout 30 s — `scripts/neon_backup.py`, `report()` (`urlopen(req, timeout=30)`).
- Monitor cycle default every 15 minutes — `apps/worker/worker/main.py:950` (`A30_MONITORS_INTERVAL_SECONDS` default `900`).
- Statuses 201 / 401 / 404 — `apps/api/app/backup_status.py`: 201 on a recorded report (line 59), 401 on a bad token (line 48, `hmac.compare_digest`), 404 unless both env vars are set (line 44) or the tenant is unknown (line 53).
- One `monitor_backup` notification per owner per day — `apps/api/app/services/monitors.py`, `check_backup` + `_notify` dedupe on the `{"backup_day": day}` marker; covered by `tests/integration/test_postgres_new_sql.py::test_backup_monitor_alerts_owners_only_and_dedupes`.
- `monitor_backup` is mutable per user — `_notify` checks `notification_enabled(...)` before inserting.
- Report body fields (`ok`, `bytes`, `table_data_entries`, `sha256`) and the both-flags rule — `scripts/neon_backup.py` (`reporting = bool(a.report_url and a.report_token_file)`; a failed `pg_dump` posts `{"ok": false}` and still exits 1; an undelivered report prints `backup report not delivered` to stderr and never changes the exit code).

Unlabelled numbers/dates (no source named in the body):

- Token "32+ characters" — operator recommendation; the code enforces no minimum length (`report_config` in `apps/api/app/backup_status.py` accepts any non-empty token; the Postgres test uses 24- and 32-character tokens).
- "The first call can take up to a minute while the API wakes" — free-tier cold-start behaviour; no code source states it.
- "Weekly" backup cadence — the schedule lives in the external Instinct backup task, not in this repo; no repo source states the cadence.
- `chmod 600` on the token file — standard operator practice, not a repo value.
- `A30_BACKUP_MAX_AGE_DAYS=0.001` — an example value for one test cycle, not a fact; the body already presents it as an example.
- The tenant-id lookup via DevTools (`POST /api/v1/auth/session`) — an operator procedure; no repo source is cited for the field name.

Checked-source correction (body left as written; the lead decides the edit):

- The closing note says the Postgres fix (`backup_status.py` outcome `failed`, branch `test-postgres-new-sql`, `00f8bbd2`) must be merged first "or a failed report returns 500 on Neon". That fix is already on main: `apps/api/app/backup_status.py:56` already uses `outcome="success" if body.ok else "failed"`, and `tests/integration/test_postgres_new_sql.py` (added by commit `00f8bbd2`, whose test states "the outcome must satisfy the PG check constraint") exists on main. The "500" describes pre-fix behaviour and is now moot on main; the note can be dropped once the lead confirms the merge.

Task 168 (second pass, numbers and dates only; re-checked 2026-12-05 against main at 3211453d):

Re-verified, unchanged — every number task 49 checked still matches the live code at the same lines: `A30_BACKUP_MAX_AGE_DAYS` default 8 (`monitors.py:113`); report timeout 30 s (`neon_backup.py`, `report()`, line 45); monitor cycle 900 s / 15 minutes (`worker/main.py:950`); 201 / 401 / 404 (`backup_status.py` lines 59 / 48 / 44 and 53); one `monitor_backup` notification per owner per day (`monitors.py`, `check_backup` + `_notify` dedupe on the `{"backup_day": day}` marker; test `test_backup_monitor_alerts_owners_only_and_dedupes` present on main); report body fields and the both-flags rule (`neon_backup.py:59`); a failed `pg_dump` posts `{"ok": false}` and exits 1 (`neon_backup.py:74-79`); the Postgres fix (`backup_status.py:56`, `outcome="failed"`) is on main.

New checks in this pass:

- "Weekly" cadence now has a doc source: `docs/DISASTER_RECOVERY.md` status banner (2026-12-03) states "A weekly Neon dump is scheduled as an Instinct backup task running `scripts/neon_backup.py`". The schedule itself still lives in the external Instinct task and no run log is in the repo, so actual runs remain not repo-verifiable.
- Sum recomputed: the restore proof cited from `DISASTER_RECOVERY.md` (47 tables matched, 3 differed) totals 50 tables. That doc's own review note phrases the same fact as "47 identical row counts" in `AI_STATE.md`; `docs/AI_STATE.md` could not be fetched (raw returns 404 — the path issue already flagged in that doc's review notes), so the 47/3 count is unverified against a second source from this task.
- "The first call can take up to a minute": the report call itself times out at 30 s (`neon_backup.py:45`); the 60 s timeout in the same file (line 36) is on the Neon console API call, not the report. "Up to a minute" is a cold-start estimate, not a code value; the body already tells the operator to run the first test twice if it times out, so no body change.
- Number in the code the body does not state: `A30_BACKUP_MIN_TABLES` defaults to 30 (`neon_backup.py:83`) — a dump with fewer than 30 table data entries is rejected and reported `{"ok": false}`. The `table_data_entries` field in the report is checked against this floor.
- `A30_BACKUP_MAX_AGE_DAYS=0.001` recomputed: 0.001 days = 86.4 seconds; still an example value, not a fact.
- Body counts rechecked: "Three places" = 3 (API service, external runner, notifications); "two report flags" = 2; "one `audit_events` row" = 1; "one in-app notification per day" = 1. The 8-day default gives one day of slack over a 7-day weekly cadence — consistent.
- No calendar dates in the body — re-confirmed; the only dates are the ones cited in these notes.
- Conflict with another doc: none in this file's own numbers, but the doc it points to for restore proof (`DISASTER_RECOVERY.md`) contradicts itself — §1 still says "scheduled six-hour probes" while its 2026-12-03 banner and its own review notes say the uptime-monitor workflow runs daily. This file states no probe frequency, so nothing changes here; the lead should fix `DISASTER_RECOVERY.md` §1.

## Source: AI-Platform/docs/BOARD.md

## Review notes (2026-12-05)

Task 67 (batch 4), branch `muse/board-doc-review`. Docs-only clarity pass and status check against `docs/BACKLOG.md` and `docs/BACKLOG_PROCESS.md` (read only). No existing line was changed — every finding is listed here instead of rewriting content. Facts, numbers and dates stay as written unless a checked source says otherwise; each checked claim names its source below.

Base: task brief says main @ 68c3855 (2026-12-05). Note: the files below were fetched live from `main` on 2026-12-05, and the standing record now lists main as 7adcab44 with 68c3855 as its parent — so the live content may already include the 7adcab44 merge. All fetches returned HTTP 200 unless stated.

Checked live (raw.githubusercontent.com, 2026-12-05): `docs/BOARD.md`, `docs/BACKLOG.md`, `docs/BACKLOG_PROCESS.md`, `apps/web/src/i18n/arCopy.test.ts`, `docs/MATRIX_wave34.md`, `docs/ops_plan.md`, `docs/OPEN_ITEMS.md`, `docs/COVERAGE_CI.md`, `tests/unit/test_docs_b7.py`.

1. Counts check out: 100 tracks (10 lanes x 10). Statuses on track lines: 12 live (`[x]`: C01–C10, D05, G01), 64 verify, 23 queued, 1 building (D04 only — inside the 1–3 cap in the honesty note). 88 unchecked boxes, 12 checked.
2. The header's drift example is accurate against live sources: `docs/MATRIX_wave34.md` lists S12, S13 (non-owner) among live results, S14, S15 as "not wired", and S16, S17 as "built, unit-only"; `docs/OPEN_ITEMS.md` row 4 lists the same set (S14, S15 not wired; S16, S17 unit-only). The header's example stands as written.
3. Migration filenames in the header example (`0022_access_tier`, `0032_invite_tier`) are NOT verified: raw fetch returned 404 at five candidate paths (`apps/api/app/migrations/versions/`, `apps/api/migrations/versions/`, `apps/api/alembic/versions/`, `apps/api/app/alembic/versions/`, `migrations/`), and the GitHub API was rate-limited, so this is unverified — not disproven. Open item for the lead: confirm the real migration paths or correct the names. The claim was left untouched (batch-3 lesson: do not edit on an unchecked claim).
4. Cross-reference gap: neither `docs/BACKLOG.md` (B111–B140 proposed batch, 2026-12-05) nor `docs/BACKLOG_PROCESS.md` (B001–B110) mentions this board, and the board never mentions the B-series backlog. They are separate systems — board = A01–J10 implementation tracks; backlog = B-series findings/tasks. The standing "100 or more open items" rule in `BACKLOG.md` applies to the B-series backlog, not to this board (88 unchecked tracks here); the two 100s must not be conflated.
5. Two different planning authorities are named: the board header says do not plan from this file, status lives in `MATRIX_wave34.md` / `ops_plan.md`, open work in `OPEN_ITEMS.md`; `BACKLOG_PROCESS.md` says the list lives in `BACKLOG.md` (owned by the lead). A reader planning work has to reconcile which doc governs. Owner/lead decision needed; no wording changed.
6. "verify (merged+deployed …)" tracks (64 of them) are unchecked by design — verify means merged but not yet probe-confirmed, per the status key. The parenthetical "merged+deployed" can misread as done; the unchecked box is the signal. No wording changed; the lead may add one clarifying line to the status key.
7. Gate mismatch noted, not changed: the board's rules say "verify on PG16 before merge"; `BACKLOG_PROCESS.md` rule 2 says a task is done when the patch includes a test and the gate passes (tsc, vitest, pytest; for docs the test is `tests/unit/test_docs_b7.py`). Different gates for different work types. Also, `test_docs_b7.py` references `BACKLOG_PROCESS.md` but not `BOARD.md`, so this file has no automated docs-test coverage.
8. Arabic copy: no tanwin issue — zero occurrences of "اً" in the file; the only Arabic word is "مساحتي" (C01–C10 probe notes). `apps/web/src/i18n/arCopy.test.ts` was read before this check (tanwin-then-alef "ًا", never "اً"; sfStep2 has no "(manifest)" — no sfStep2 string exists in this file). No Arabic wording changed.

Open items: (a) migration filename verification (item 3); (b) planning-authority decision — board header vs `BACKLOG_PROCESS.md` (item 5); (c) optional one-line status-key clarification for "verify (merged+deployed …)" (item 6).

Task 162 (batch 6), branch `muse/nums-board`. Second pass, numbers and dates only, against live sources fetched 2026-12-05 from `main`. No existing line was changed — every finding is listed here.

Base: main @ 3211453d ("MUSE_TASKS: batch 7 (179-228)", 2026-12-05T11:16:22+03:00; parent 2648f4ec), verified via the GitHub commits page. Task 67's base was 68c3855/7adcab44-era main; the track lines are unchanged since that check — all counts below were recomputed from the live file, not copied.

1. Counts recomputed and confirmed: 100 track lines (10 lanes x 10), 12 live (`[x]`: C01–C10, D05, G01), 64 verify, 23 queued, 1 building (D04 only — inside the 1–3 cap). 12 + 64 + 23 + 1 = 100; 88 unchecked + 12 checked = 100. Title "100 tracks" and "Total tracks: 100" both check out. Caution for future counters: a plain grep for "— verify" returns 65 because task 67's note 6 itself contains that phrase; track lines are 64.
2. Header drift example re-verified: `docs/MATRIX_wave34.md`, "Live PASS" section, lists "S12, S13 (non-owner)"; its "Built + gated" section lists S14, S15 "not wired" and S16, S17 "owner-only, unit-only"; `01_Projects/A30_AI_Executive/AI_STATE.md` line 52 says the same. Qualifier on record: S13 owner paths are unit-only (MATRIX line 12) — the header's "S12/S13 live PASS" holds for non-owner paths only. Left as written.
3. Migration names, partial resolution of task 67 item 3: `0032_invite_tier` is now VERIFIED — `AI_STATE.md` line 59: "Alembic head 0033_memory_pin on 0032_invite_tier". `0022_access_tier` remains UNVERIFIED: zero hits in `AI_STATE.md`, and 404 at four further candidate raw paths (`apps/api/alembic/versions/`, `apps/api/app/alembic/versions/`, `apps/api/migrations/versions/`, `apps/api/app/migrations/versions/` — file `0022_access_tier.py`), on top of task 67's five 404 directory probes. Not disproven; left untouched.
4. Probe dates 2026-12-03 (C01–C10, D05) are consistent with live sources: `MATRIX_wave34.md` is dated 2026-12-03, its item-4 probes ran 2026-12-03 22:02 +03, `AI_STATE.md` tallies waves 1–4 "as of 2026-12-03 22:03" and Wave 5 probes "2026-12-03 ~22:55". The "STALE tracker (2026-12-03)" marker still describes the tracker content; the 2026-12-05 review notes do not refresh it.
5. "390px" (C01–C10 probe notes) is consistent with `AI_STATE.md`: "390 px no horizontal scroll" in the live-proven list.
6. All six short SHAs on track lines resolve on GitHub (commit pages HTTP 200, checked 2026-12-05): 47f121c, 924ff86, 7a6316e, 08dc7ae, 09d952c, 24219e0. Existence only; merge/deploy content not re-verified.
7. Header cross-reference "ops_plan.md (the 100-op plan)" verified: `docs/ops_plan.md` line 1 reads "100 operations, 3 areas, 8 waves".
8. Task 67's note 4 spot-checked again: `BACKLOG.md` contains B111–B140 (B140 present); `BACKLOG_PROCESS.md` runs to B110. The single "board" hit in `BACKLOG.md` is the substring inside "dashboard" — neither backlog doc references `BOARD.md`. Stands.
9. Correction to task 67 note 8: its claim of "zero occurrences" of the incorrect alef-then-tanwin form is literally off by one — the incorrect form appears once in the file, inside note 8 itself, as the quoted example of the form to avoid. Board copy (track lines, header, rules) still has zero occurrences. No wording changed.
10. Unverified, left as written: G01 "(Testing mode 7 days)" — no repo source fetched states the 7-day token-expiry figure; "PG16" (rules line) — no fetched source states the Postgres version. Neither conflicts with any checked source.

Open items: (a) `0022_access_tier` migration filename/path still unverified (item 3); (b) G01 "7 days" and "PG16" figures have no repo source on record (item 10); (c) task 67's open items (a)–(c) still open.

## Source: AI-Platform/docs/BROWSER_AUTOMATION.md

## Review notes (2026-12-05)

Clarity pass (task 64, branch `muse/browser-automation-review`): added the "Off by default" section above, restating only what this document already said elsewhere, so the default state is explicit in one place. Clarified the Vite dev-server sentence against the live `playwright.config.ts` (`reuseExistingServer: !isCI`): in CI Playwright starts its own server; locally it reuses an existing one. No facts, numbers, or dates were changed.

Verified live against `main` (2026-12-05):

- `docs/playwright-mcp.json` (HTTP 200): pinned command `npx --yes @playwright/mcp@0.0.86 --isolated --browser=chrome` matches this document exactly.
- `apps/web/playwright.config.ts` (HTTP 200): `testDir ./tests/e2e`, `browserName chromium`, `baseURL http://127.0.0.1:5173`, and a `webServer` block that starts `npm run dev`; `reuseExistingServer: !isCI`.
- `apps/web/package.json` (HTTP 200): `test:e2e` is `playwright test`; `@playwright/test` is a dependency.
- Root `.gitignore` (HTTP 200, lines 52-57): excludes `**/playwright-report/`, `**/test-results/`, `**/.auth/`, and `**/auth-state*.json`, matching the security-boundaries statement.
- OpenAI's custom MCP help article (checked 2026-12-05): full custom MCP on ChatGPT Business and Enterprise/Edu on the web; Pro limited to read/fetch; custom MCP not supported on mobile ("No - web only"); ChatGPT connects to remote MCP servers, not directly to a local stdio process. Matches the "ChatGPT custom MCP availability" section.
- Cloudflare Browser Run free-plan limits (public Cloudflare pricing documentation, checked 2026-12-05): Workers Free includes 10 minutes of browser time per day and 3 concurrent Browser Sessions, shared across Browser Run methods. Matches this document.

Not verified — left as written, unchanged:

- The GitHub Actions workflow file was not located at any of the paths checked on `main` (`.github/workflows/validate.yml`, `ci.yml`, `main.yml`, `tests.yml`, `e2e.yml`, `playwright.yml`, `validation.yml`, `check.yml`, `a30.yml`, `my-workspace.yml`, at the repo root and under `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`; all returned HTTP 404). The statements that the E2E suite "runs in the canonical My-workspace GitHub Actions validation workflow", that "Node.js 22 is used by the A30 web CI job", and that "CI installs Chromium and Linux browser dependencies with `npx playwright install --with-deps chromium`" therefore remain unverified from a live source and were not changed. The lead can confirm the workflow's actual path.
- The E2E spec files under `apps/web/tests/e2e/` were not individually fetched, so the "Validation and current limits" description of what the suite validates (Arabic RTL default, language switch, mobile overflow) was left as written.

Arabic wording: `apps/web/src/i18n/arCopy.test.ts` was read first (per task rules: tanwin-then-alef ًا, never اً; `sfStep2` has no "(manifest)"). This file contains no Arabic copy, so no Arabic wording decision arose.

Second pass — claims against code / live source (task 188, branch `muse/p3-browser-automation`, base `3211453d5c753d526fcda68ad92e732c86bda4cf`):

- Workflow located — supersedes task 64's "Not verified" workflow paragraph. `.github/workflows/a30-source-validation.yml` (name "A30 Source Validation"), job `Web Production Build & Playwright E2E`, confirms every CI claim in this document: `node-version: '22'`; step "Run Playwright E2E" runs `npx playwright install --with-deps chromium` then `npm run test:e2e` in `apps/web`; step "Verify pinned Playwright MCP CLI installation" runs `npx --yes @playwright/mcp@0.0.86 --help`, i.e. CI does validate that the pinned MCP package installs and its CLI starts.
- Precision nuance, no body change (the document does not claim otherwise): the workflow triggers on `pull_request` to `main` and `workflow_dispatch` only, not on push to `main`; and the E2E job is gated by preflight (`if: needs.preflight.outputs.a30_code == 'true'`), so it runs only on PRs that touch A30 code.
- E2E specs fetched — supersedes task 64's "Not verified" spec paragraph. `apps/web/tests/e2e/ar-flow.spec.ts`: line 29 asserts `html` has `dir="rtl"` by default; lines 112-130 switch to English LTR and back and check persistence across reload. `apps/web/tests/e2e/chat-mobile-viewports.spec.ts`: line 47 "compact header, no horizontal overflow", line 60 checks `document.documentElement.scrollWidth > document.documentElement.clientWidth`. The "Validation and current limits" description of what the suite validates is confirmed.
- `@playwright/mcp@0.0.86` on the npm registry declares engines `node >= 20`, and the upstream README states "Node.js 20 or newer" — the document's "Node.js 20 or newer" is correct. The upstream README lists `--browser` values `chrome, firefox, webkit, msedge`, confirming "Chromium, Firefox, WebKit support".
- OpenAI custom MCP help article re-checked 2026-12-05: full custom MCP on ChatGPT Business and Enterprise/Edu on the web; Pro limited to read/fetch; "Can I connect custom MCP servers on mobile? No - web only"; "Can I connect to a local MCP server? Not directly. ChatGPT connects to remote MCP servers" (private servers need a Secure MCP Tunnel). Matches the "ChatGPT custom MCP availability" section.
- Cloudflare Browser Run limits page re-checked 2026-12-05: Workers Free "10 minutes of Browser Run usage per day" and "Concurrent browsers per account (Browser Sessions only): 3 per account". Matches this document. The Cloudflare CDP/MCP-clients guide lists prerequisite "Node.js v20.19 or newer", matching the document's "Node.js 20.19+".
- No wrong statement was found in the body, so no body text was changed. The task-64 notes above are kept as history; the two items it marked "Not verified" are now verified as listed here.
- Not re-verified — left as written, unchanged: the 2026-11-30 account-specific Cloudflare connector claims (authenticated connector, empty Worker Script list, live Browser Run script execution) — no live ChatGPT-session source was available to this worker to re-check them; and "No paid browser/cloud service has been provisioned", an operator statement with no repo source.

Fourth pass — structure and terms only (task 238, branch `muse/p4-browser-automation`, base `51f450250181adc526f9db62da6d437e6b1b9ca4`):

- Headings: 17 headings, no duplicates; hierarchy is H1 → H2 → H3 with no skipped levels and no contradictory headings.
- Tables: the single table ("Alternatives considered", lines 91–97) has a 3-column header and all 7 rows have exactly 3 cells — not broken.
- Glossary: this file contains no Arabic UI copy (the only Arabic characters are the quoted tanwin-rule examples in the task-64 note above, which quote the rule itself and are not UI strings), so no Arabic term needed matching against `GLOSSARY_AR_EN.md`. The generic words "tool", "task", and "skill" are used in their ordinary developer-tooling sense (e.g. "Playwright CLI + skills" means coding-agent skills), not as the glossary's A30 app concepts — left as written.
- No mechanical fix was needed in the body; no facts, numbers, or dates were changed.

## Source: AI-Platform/docs/CALENDAR_READONLY_SPIKE.md

## Review notes (2026-12-05)

Checked live against main (raw.githubusercontent.com, 2026-12-05). No Arabic
wording in this file; `apps/web/src/i18n/arCopy.test.ts` was read first per
task rules (tanwin-then-alef ًا, never اً; sfStep2 has no "(manifest)") — no
Arabic change needed.

Verified — no change:

- Finding 1: `POST /api/v1/integrations/connect` and `POST
  /api/v1/integrations/callback` exist in live `apps/api/app/main.py`
  (lines 5224, 5397); the callback stores `encrypt_secret` tokens in
  `oauth_tokens`. `_refresh_gmail_token` exists in live
  `apps/api/app/services/transactional_mail.py:46`, and
  `calendar_connection_token` reuses it
  (`apps/api/app/services/calendar_readonly.py:26`).
- Finding 3: `CALENDAR_EVENTS_URL` and the `urllib` request pattern match
  the Gmail send in `transactional_mail.py:185-193`.
- Finding 4: the 7-day Testing-mode refresh-token expiry is confirmed by
  `docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md` (lines 4, 15); sensitive-scope
  review of 3–7 days is on line 38.
- Probe code: `calendar_connection_token` and `list_upcoming_events` exist
  in live `apps/api/app/services/calendar_readonly.py` (lines 26, 67);
  `list_upcoming_events` returns `[]` and never raises, and normalizes to
  id, summary, start, end, location as written. Defaults
  (`hours_ahead=24`, `max_results=10`) are not stated in the doc; left
  as-is, no claim to correct.

Correction — finding 2 is stale (checked source: live
`packages/providers/providers/oauth.py:39-47`):

- `https://www.googleapis.com/auth/calendar.readonly` is already in
  `GOOGLE_CONFIG.allowed_scopes` (line 43). "Adding the calendar.readonly
  scope to the google provider's allowed set is the one-line enablement"
  is no longer true — that step is already done. The remaining step is
  requesting the scope at connect time (i.e. a reconnect), not adding it
  to the allowed set.
- Same for the Recommendation: the `A30_CALENDAR_SCOPE=on` env flag was
  not found in live `oauth.py`, `main.py`, `calendar_readonly.py`, or
  `transactional_mail.py` (checked 2026-12-05). GitHub code search needs
  authentication, so repo-wide absence of the flag is not confirmed —
  the lead should confirm whether the flag exists anywhere else before
  relying on it.

Open items:

- The probe module is not referenced in live `apps/api/app/main.py`
  (checked 2026-12-05) — consistent with "spike only, not built", and
  now recorded in the status line above.
- Whether the scope is actually requested at connect time today (i.e.
  whether any live Google connection already holds `calendar.readonly`)
  was not verified — it needs a live connection/token check, which is
  outside this docs-only task.

Second pass (2026-12-05, base 3211453d — re-verified against live main;
first-pass notes above re-checked, all still accurate):

Verified — no change:

- Finding 1, callback storage: `POST /api/v1/integrations/callback`
  (`apps/api/app/main.py:5397`) inserts encrypted tokens into `oauth_tokens`
  with `encrypt_secret` (main.py ~5443-5454), as the doc states.
- Finding 2, corrected in the body above: `calendar.readonly` is in
  `GOOGLE_CONFIG.allowed_scopes` (`packages/providers/providers/oauth.py:43`),
  and the connect endpoint passes caller-supplied scopes straight through —
  `body.scopes` → `validate_request` → `build_authorization_url`
  (`apps/api/app/main.py:5224-5256`; scope gate at
  `packages/providers/providers/oauth.py:107-115`). The scope is requestable
  today with no code change; a reconnect requesting it is the only step.
- Finding 3: the code sends two query params the doc's URL omits
  (`orderBy=startTime`, `maxResults`) alongside `timeMin`, `timeMax`,
  `singleEvents` (`apps/api/app/services/calendar_readonly.py:73-84`); the
  doc's URL is not wrong, just incomplete — left as-is.
- Status line: still true — zero matches for "calendar" in live
  `apps/api/app/main.py`, so the probe is still not wired into chat, sync,
  or any UI.
- `A30_CALENDAR_SCOPE` flag: still absent from `oauth.py`, `main.py`,
  `calendar_readonly.py`, and `transactional_mail.py` at this HEAD.
  Repo-wide absence still unconfirmed (GitHub code search needs auth).

Corrections made in this pass (body text, not just notes):

- Finding 2 and the Recommendation no longer say the scope must be added
  to the allowed set — that step is already done (source above).
- Recommendation no longer presents `A30_CALENDAR_SCOPE=on` as the
  mechanism — the flag was not found in the four checked files.

Minor note on the first pass: the checklist citation "lines 4, 15" for the
7-day expiry — line 4 states it; line 15 lists scopes requested, and the
7-day risk is restated at line 16 of
`docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md`. The claim itself stands.

Open items (carried over, unchanged):

- Whether any live Google connection already holds `calendar.readonly`
  still not verified — needs a live connection/token check, outside this
  docs-only task.

## Source: AI-Platform/docs/COVERAGE_CI.md

## Review notes (2026-12-05)

Clarity pass and link check (task 54, branch `muse/coverage-ci-review`). Every
claim below was checked against the live repo on `main` (raw.githubusercontent.com
and the workflow listing) before changing anything; facts, numbers and dates in
the body stay as written unless a checked source says otherwise.

### What changed and why (checked sources named)

- Web coverage config: the doc said "Optional `vitest.config` coverage block".
  Checked live: there is no `vitest.config.ts` / `vitest.config.js` under
  `apps/web/` (both 404); the vitest config is the `test` block in
  `apps/web/vite.config.ts` (200, imports `vitest/config`). Fixed to name that file.
- Web CI step: the doc said "after the existing vitest step". Checked live:
  `.github/workflows/a30-source-validation.yml` (200) runs `npm run test`
  (vitest) inside the "Install & Build Web Dashboard" step, not as a standalone
  vitest step. Fixed to name the workflow and the step.
- API requirements file: the doc said "the API test requirements (the same file
  CI installs for the pytest job)" without naming it. Checked live: CI installs
  `pip install -r requirements.txt -r requirements-dev.txt -c requirements-constraints.txt`
  (`a30-source-validation.yml`, pytest job) and `requirements-dev.txt` (200) is
  the test/dev-only file (currently only Pillow lines). Fixed to name
  `requirements-dev.txt`.
- API CI command: the doc gave `PYTHONPATH=apps/api python3 -m pytest
  tests/unit tests/security`. Checked live against the pytest job in
  `a30-source-validation.yml`: the job uses
  `PYTHONPATH=apps/api:apps/worker:packages/domain:packages/contracts:packages/policies:packages/providers`
  and runs `python -m pytest tests/test_platform.py tests/unit tests/security -q`.
  Fixed the command to match (same working directory, `python -m pytest`,
  full `PYTHONPATH`, `tests/test_platform.py` included).
- PR-workflow wording: checked live, `a30-source-validation.yml` triggers on
  `pull_request` to `main` plus `workflow_dispatch` — no `push` trigger. So
  "PR workflow only" is right, but "not on every push to feature branches"
  was imprecise: every push to an open PR does re-run it. Reworded.
- Docs-guard claim: the doc said the guard test "applies to any doc quoting
  reports". Checked live: `tests/unit/test_docs_b7.py` (200) exists and runs in
  `.github/workflows/a30-docs-check.yml`, but its `B7_DOCS` list does not
  contain `COVERAGE_CI.md` (grep: no match). The guard therefore does not run
  on this file. Reworded to state that; adding this doc to `B7_DOCS` is a
  lead decision (the test file is code, out of scope for this docs-only task).

### Link / file-reference check (all live, 2026-12-05)

- This doc has no markdown links; all references are file/code paths, all resolve:
  `docs/PERF_BUDGET.md` (200), `tests/unit/test_docs_b7.py` (200),
  `apps/web/package.json` (200), `apps/web/vite.config.ts` (200),
  `requirements-dev.txt` (200), `requirements-constraints.txt` (200),
  `.github/workflows/a30-source-validation.yml` (200),
  `.github/workflows/a30-docs-check.yml` (200).
- Status claims re-verified live: `apps/web/package.json` has no `coverage`
  script and no `@vitest/coverage-v8` (only `vitest` `^5.1.1`); neither
  `requirements.txt` nor `requirements-dev.txt` contains `pytest-cov`
  (`requirements.txt` has no pytest line at all — CI installs bare `pytest`).
- Arabic: `apps/web/src/i18n/arCopy.test.ts` was read first (200). This doc
  contains no Arabic strings, so no Arabic wording decision was needed
  (tanwin-then-alef `ًا`, never `اً`; `sfStep2` has no "(manifest)").

### Not changed / not verified

- Baseline numbers (web 124 files / 571 tests; API 1947 tests, 569 unit files,
  28 security files; main @ `bce4d15d`) are left exactly as written: verifying
  them would need a test run, and no build/test runs are done in this task.
  The lead verifies.
- No thresholds, retention, or artifact names were changed; the 7-day retention
  and "no threshold gates at first" rules stay as written.

### Open items

- Lead decision: add `COVERAGE_CI.md` to `B7_DOCS` in
  `tests/unit/test_docs_b7.py` so the link/secret guards run on this file
  (code change, out of scope here).
- Lead verifies the corrected API coverage command and the baseline counts
  when the plan is implemented; nothing here is tested.

### Second pass — claims against code / live source (task 190, branch `muse/p3-coverage-ci`)

Every body claim was re-checked against live `main` on 2026-12-05 before
changing anything. No body line was wrong, so no body line changed; the
findings below are the verification record, with sources named.

- Status still "proposed, not implemented" — re-verified live:
  `apps/web/package.json` (200) has no `coverage` script and no
  `@vitest/coverage-v8` (only `vitest` `^5.1.1`, script `"test": "vitest run"`);
  neither `requirements.txt` nor `requirements-dev.txt` contains `pytest-cov`
  (CI installs bare `pytest`, see below); `apps/web/vite.config.ts` has a
  `test` block and no `coverage` block; there is still no
  `apps/web/vitest.config.ts` / `vitest.config.js` (both 404).
- Web CI step — correct as written: `.github/workflows/a30-source-validation.yml`
  (repo root; the doc's path is repo-root-relative) runs `npm run test` inside
  the "Install & Build Web Dashboard" step (after `npm ci`, `npm audit`,
  `npm run build`).
- API CI command — correct as written: the pytest job in
  `a30-source-validation.yml` installs
  `pip install -r requirements.txt -r requirements-dev.txt -c requirements-constraints.txt pytest`
  and runs
  `PYTHONPATH=apps/api:apps/worker:packages/domain:packages/contracts:packages/policies:packages/providers python -m pytest tests/test_platform.py tests/unit tests/security -q`
  with working directory `01_Projects/A30_AI_Executive/Implementation/AI-Platform`
  — the doc's proposed command matches except for the `-q` flag, which is a
  verbosity choice, not an error.
- PR-workflow gating — correct as written: the workflow triggers on
  `workflow_dispatch` and `pull_request` to `main` only (no `push` trigger),
  and its concurrency group cancels the superseded run on a new push, so every
  push to an open PR does re-run it.
- Docs-guard claim — still correct: `tests/unit/test_docs_b7.py` (200) has no
  `COVERAGE_CI.md` in its `B7_DOCS` list (grep: no match), and
  `.github/workflows/a30-docs-check.yml` runs that test file — so the guards
  still do not run on this file. The open item above (lead adds it) stands.
- `docs/PERF_BUDGET.md` (200) exists and contains no "coverage" mention yet —
  consistent with "record the first numbers" being a future step, not a done one.
- Retention note (not a fix): the doc says set coverage-artifact retention to
  7 days. The workflow's existing artifact upload sets `retention-days: 90`
  explicitly (sourcemaps artifact) and the other uploads use the GitHub
  default — so 7 days is a deliberate shorter choice for coverage artifacts,
  not the repo convention. Lead decision; left as written.

### Not changed / not verified (second pass)

- Baseline numbers (web 124 files / 571 tests; API 1947 tests, 569 unit
  files, 28 security files; main @ `bce4d15d`) are still left exactly as
  written: verifying them needs a test run, and no build/test runs are done
  in this task. The `bce4d15d` tag is the baseline's own dated measurement,
  not a claim about current main (now `3211453d`). The lead verifies.
- No thresholds, retention, or artifact names were changed.

## Source: AI-Platform/docs/CREDENTIAL_SWEEP.md

## Review notes (2026-12-05)

- Schedule: `apps/worker/worker/main.py` (`run_credential_sweep_safely`, main loop) calls `sweep_expired_credentials(dry_run=False)` every `A30_CREDENTIAL_SWEEP_INTERVAL_SECONDS` (default 86400), with the first run at worker start (`last_credential_sweep == 0.0`).
- Margin: `apps/api/app/services/credential_sweep.py` (`sweep_expired_credentials`) deletes only rows with `expires_at` before now minus `A30_CREDENTIAL_SWEEP_MARGIN_DAYS` (default 14, floored to 1 by `max(1, ...)`); covered by `test_margin_has_a_floor_of_one_day` in `tests/unit/test_credential_sweep_b7.py`.
- Tables: `TENANT_TABLES = (refresh_tokens, oauth_states, idempotency_records)` swept once per tenant via `db_session(tenant_id=...)`; `GLOBAL_TABLES = (email_login_codes, password_reset_tokens)` swept once. `refresh_tokens` is protected by FORCE RLS (`apps/api/app/main.py`, `refresh_session`).
- Cap: `BATCH_LIMIT = 5000` in `_sweep_table` applies per table per tenant for tenant tables, so the total per run can exceed 5000 across tenants; global tables are capped at 5000 per table per run.
- Kept rows: the delete predicate is only `expires_at < cutoff`, so used or revoked but unexpired rows stay; refresh-token reuse detection reads `refresh_tokens` in `apps/api/app/main.py` (`refresh_session`, `auth.refresh_reuse_detected`).
- Failure handling: `run_credential_sweep_safely` catches `BaseException`, logs `worker.credential_sweep_failed`, and returns `None`; a successful run logs `worker.credential_sweep` with the total. `KeyboardInterrupt`/`SystemExit` are re-raised, so only a shutdown signal stops the worker.
- Role: tenant-table sweeps run as `ai_app_user` (`apps/api/app/db.py`, `DBConnection.set_tenant_context`, `SET LOCAL ROLE ai_app_user`); the global-table sweep uses a plain `db_session()` with no tenant context, so it runs as the connecting `DATABASE_URL` role. The PostgreSQL test (`tests/integration/test_credential_sweep_pg.py`) runs in CI (`.github/workflows/a30-postgres-tests.yml`, `pgvector/pgvector:pg16`, `pytest tests/integration`) and connects as the `postgres` user, so the `ai_app_user` wording above applies to the per-tenant sweep only.
- No secret values or personal data appear in this document (checked 2026-12-05): only table names, environment-variable names, log-event names, and the role name.

## Source: AI-Platform/docs/DATA_SAFETY.md

## Review notes (2026-12-05)
- Retention section corrected: expired `refresh_tokens`, `email_login_codes`, `password_reset_tokens`, `oauth_states` and `idempotency_records` are cleaned up by the credential sweep (`apps/api/app/services/credential_sweep.py`, `sweep_expired_credentials`; worker loop every 24 h, `apps/worker/worker/main.py:889,1012-1014`; 14-day margin, 5000 rows per table per run). The "Not cleaned up by any job (checked 2026-12-04)" line was stale.
- Still not cleaned up by any job: image uploads never attached to a message (`chat_attachments`); the retention sweep deletes only blobs referenced by a purged conversation (`apps/api/app/services/conversation_retention.py`, `sweep_soft_deleted_conversations`; worker loop every 6 h, `apps/worker/worker/main.py:874,1009-1011`; 30 days, `A30_CONVERSATION_RETENTION_DAYS`).
- Export claims verified against live code: `scripts/backup_export.py` exports 30 tables (`EXPORT_TABLES`: 13 base + 17 added 2026-12-04) and the "never exported" list matches `EXPORT_EXCLUDED` (credentials/tokens, tool connection config, document chunks/embeddings, attachment binaries, transient queues, security telemetry). User export routes exist: `GET /api/v1/memory/export` and `GET /api/v1/conversations/{id}/export` (`apps/api/app/main.py:3859,2960`).
- Backup guard verified: `scripts/neon_backup.py` rejects dumps `pg_restore -l` cannot list or with fewer than 30 table-data entries (`A30_BACKUP_MIN_TABLES`) and always deletes the plaintext dump.
- Account deletion verified: `DELETE /api/v1/admin/accounts/{user_id}` (`apps/api/app/main.py:1835`) calls `purge_user` (`apps/api/app/services/admin_purge.py`); no self-service delete route exists. Restore-rehearsal numbers (55 tables, 48 forced-RLS tables, 49 policies, 117 indexes, revision 0037) and the migration chain (0001-0037) are the 2026-12-04 local-run record stated in the header, not re-run here.
- Not verified: whether the deployed Render worker actually runs this commit (code is wired in; production run not checked).

## Source: AI-Platform/docs/DATA_SAFETY_AR.md

## Review notes (2026-12-05)

قراءة ثانية للعربية فقط (المهمة 191). الجمل التالية لم تُعد صياغتها لأن الصياغة البديلة غير مؤكدة؛ تُترك لقرار المالك:

- «ويرفض النسخة إذا تعذر سردها» — «سردها» غير طبيعية هنا؛ المقترح «إذا تعذر عرض محتوياتها»، لكنه غير مؤكد.
- «ولم تُقَس أرقام زمن التعافي أو مقدار البيانات الذي قد يضيع» — «أرقام زمن التعافي» ثقيلة؛ المقترح «ولم تُقَس مدة التعافي ولا كمية البيانات التي قد تضيع»، لكنه غير مؤكد.
- «تُفرَّغ أعمدة المراجع والموافق التي تقبل الفراغ» — «الموافق» كاسم لأعمدة غير واضحة للقارئ؛ تحتاج تسمية أدق من الكود.
- «المساحة التي لها صفوف تدقيق تبقى كشاهدة باسم `deleted-<...>`» — «كشاهدة» ترجمة حرفية لكلمة tombstone؛ المقترح «تبقى كأثر» أو «كعلامة باقية»، لكنه غير مؤكد.
- «لا مفاتيح بريد فيه» — الضمير «فيه» يعود على حقل `metadata`، لكنه قد يُقرأ عائدًا على الصف كله؛ التوضيح المقترح «لا مفاتيح بريد في حقل `metadata`» غير مطبق.
- «تُحذف مساحات المستخدم المنفردة كلها، وفي المساحات المشتركة» و«المساحة التي لها صفوف تدقيق تبقى كشاهدة» — «مساحة» مختصرة من مصطلح المسرد «مساحة العمل» (وهو التسمية الحية في الواجهة)؛ التوسيع إلى «مساحة العمل» في المواضع الثلاثة مقترح، لكن الصياغة الناتجة («مساحات العمل المنفردة للمستخدم») غير مؤكدة.
- «الرموز المنتهية تُمسح يوميًا» و«رموز دخوله» — «رمز» في الواجهة الحية تعني رمز الدعوة ورمز الاقتران ورمز التحقق، بينما المقصود هنا صفوف الاعتماد (`refresh_tokens` وغيرها)؛ التسمية الأدق غير مؤكدة («رموز الاعتماد»؟ «رموز الجلسة»؟)، و«التوكنات» غير مناسبة لأنها في الواجهة تعني توكنات النموذج اللغوي.

## Source: AI-Platform/docs/DISASTER_RECOVERY.md

## Review notes (2026-12-05)

Task 48 (branch `muse/disaster-recovery-review`): clarity pass on
`docs/DISASTER_RECOVERY.md`; checked whether the doc promises anything the
free tier cannot do. Body text above is unchanged; findings are listed here
only. Facts, numbers and dates stay as written unless a checked source says
otherwise (sources named per item).

- **Free-tier check: no over-promise found.** RPO/RTO are labelled design
  targets, explicitly "not achieved service levels" and "do not advertise
  either target as currently met". The doc states there is no verified
  production dump/restore drill, managed backup, or point-in-time recovery
  on the Render Free plan; Render Key Value is treated as volatile; the
  worker is co-hosted, not independent always-on; the uptime monitor is
  described as basic endpoint availability checking only, not continuous
  telemetry or a guaranteed alert service. Nothing in the body promises a
  free-tier capability that does not exist.
- **Uptime-monitor frequency is stale (checked source:
  `.github/workflows/a30-uptime-monitor.yml` at repo root, live 2026-12-05).**
  Section 1 says "scheduled six-hour probes"; the live workflow runs once a
  day (`cron: '23 5 * * *'`), and its own comment says "Once a day instead
  of every 6 hours". The lead should correct section 1 to daily, or confirm
  if the schedule changed back. Kept as written here per review rules.
- **Neon status contradicts itself (checked source:
  `01_Projects/A30_AI_Executive/AI_STATE.md`, live 2026-12-05).** The
  2026-12-03 status banner and `AI_STATE.md` say production data lives in
  Neon and a restore was proven 2026-12-03 (47 tables identical, 3 differing
  only by rows added after the dump). Section 1 still says Neon "contains
  the default empty database ... Neither contains migrated production rows;
  Neon is a prepared destination, not the live database", and section 2
  still says "The production database has not yet been copied" and
  `A30_NEON_MIGRATION_URL` is empty. The banner does warn the sections
  below are partly outdated (written 2026-11-30), but a reader cannot tell
  which Neon statements are current. Lead to reconcile sections 1-2 with
  the banner; nothing changed here.
- **"See `AI_STATE.md`" path is ambiguous.** The file does not exist under
  `Implementation/AI-Platform/` (`AI_STATE.md` and `docs/AI_STATE.md` both
  404 live); it lives at `01_Projects/A30_AI_Executive/AI_STATE.md`. A
  reader following the reference from `docs/` will not find it. Suggest
  giving the repo-relative path.
- **Weekly Neon dump: design confirmed, actual runs not repo-verifiable.**
  `scripts/neon_backup.py` exists live and matches the banner (encrypted
  `pg_dump -Fc` via the Neon API, AES-256-CBC); `docs/BACKUP_STATUS.md`
  documents the weekly external runner and an 8-day max-age default. Whether
  a new dump actually lands on the owner's cloud drive after each run is an
  operational check outside the repo and was not verified here.
- **Scripts and wiring verified live (all HTTP 200, 2026-12-05):**
  `infra/backup/backup_postgres.sh` (custom-format dump, SHA-256,
  `pg_restore --list` check), `infra/backup/restore_postgres.sh`
  (checksum verify, restore into a verification database, RLS check),
  `infra/backup/migrate_render_to_neon.py` (`ai_app_user` role, completion
  marker, Alembic check), `apps/api/render_entrypoint.py`
  (`A30_NEON_MIGRATION_URL` / `A30_MAINTENANCE_MODE` wiring). The
  migration-test run number cited in section 2 (46507910680) was not
  re-verified; the GitHub API returned rate-limited during this check.
- **Not verified, kept as written:** the Render Postgres expiry timestamp
  `2026-12-24T14:15:50Z` (suspension 2026-12-24 / deletion about
  2027-01-07 is corroborated by `AI_STATE.md`, the exact timestamp is not);
  the 2026-12-04 GitHub Actions health claim and run 47226802825 (GitHub
  API rate-limited, could not confirm); the "47 tables matched" wording in
  the banner vs "47 identical row counts" in `AI_STATE.md` (same fact,
  different phrasing — no change).
- **Arabic copy:** no Arabic wording in this file; `arCopy.test.ts` was read
  first per task rules (tanwin-then-alef ًا, `sfStep2` has no "(manifest)")
  and no Arabic decision arose.
- **Open items for the lead:** (1) correct the six-hour probe claim to
  daily; (2) reconcile sections 1-2 Neon/migration status with the
  2026-12-03 banner; (3) fix the `AI_STATE.md` reference path.

Task 192 (branch `muse/p3-disaster-recovery`): second pass, claims against
code or live source. Base: main `3211453d` (live 2026-12-05). Two body fixes
below; everything else is listed here, not silently rewritten. Facts,
numbers and dates stay as written unless a checked source says otherwise.

- **Six-hour probes fixed in the body (verified live:
  `.github/workflows/a30-uptime-monitor.yml` at repo root, 2026-12-05).**
  Section 1 said "scheduled six-hour probes"; the live workflow runs once a
  day (`cron: '23 5 * * *'`) and its own comment says "Once a day instead
  of every 6 hours". Body now says "scheduled daily probes". This closes
  open item (1) from the task-48 note above. The rest of the sentence is
  accurate: the workflow probes the Cloudflare Pages frontend, the Render
  API readiness endpoint and the Pages-to-API proxy, with retries (20x wake
  call, 12x per check) for Free-tier cold starts.
- **`AI_STATE.md` reference fixed in the banner (verified live,
  2026-12-05).** The banner said "See `AI_STATE.md`"; that path 404s under
  `Implementation/AI-Platform/` and under `docs/`. The file lives at
  `01_Projects/A30_AI_Executive/AI_STATE.md` (HTTP 200) and the banner now
  gives that repo-relative path.
- **Neon contradiction still open — not rewritten (checked source:
  `01_Projects/A30_AI_Executive/AI_STATE.md`, refreshed 2026-12-03 ~22:45,
  re-checked by the lead 2026-12-03 ~23:10).** The 2026-12-03 banner and
  `AI_STATE.md` say production data lives in Neon (db
  `a30_ai_platform_migrated`) and a restore was proven 2026-12-03 (50 of 50
  tables, 47 identical row counts, 3 differing only by rows written after
  the dump). Sections 1-2 (written 2026-11-30) still say Neon "contains the
  default empty database ... Neither contains migrated production rows",
  "The production database has not yet been copied" and
  `A30_NEON_MIGRATION_URL` is empty. The banner warns the sections below
  are partly outdated, so the contradiction is flagged, not silently
  rewritten: the current Render env values (`A30_NEON_MIGRATION_URL`,
  `A30_MAINTENANCE_MODE`) are live service state, not repo-verifiable.
  Lead to reconcile sections 1-2 with the banner (task-48 open item 2).
- **Render Free-plan claims verified live (`render.yaml` at
  `Implementation/AI-Platform/`, 2026-12-05):** API service
  `a30-ai-platform-api`, `plan: free`, Docker, runs
  `render_entrypoint.py`; Key Value `a30-ai-platform-redis`, `plan: free`,
  `persistenceMode: off` (section 1 Redis-volatility claim correct);
  database `a30-ai-platform-db`, `plan: free`, `postgresMajorVersion: 16`,
  `ipAllowList: []` (empty allowlist and PG16 claims correct). No separate
  worker service exists in `render.yaml`.
- **Worker co-hosting verified live (`apps/api/render_entrypoint.py`,
  2026-12-05):** the entrypoint spawns the worker as a subprocess
  (`subprocess.Popen([sys.executable, "-m", "worker.main"])`, lines 75-76;
  restarted if it exits, lines 110-112) and skips it in maintenance mode
  (`A30_MAINTENANCE_MODE`, line 74). Section 1 "co-hosted with the Free
  API service and is not an independent always-on worker" is correct.
  The same file reads `A30_NEON_MIGRATION_URL` (line 28, validated as a
  PostgreSQL URL with a database name, lines 43-49) — the wiring claim in
  section 2 is correct.
- **Backup/restore/migration scripts verified live (all HTTP 200,
  2026-12-05):** `infra/backup/backup_postgres.sh` (`pg_dump
  --format=custom`, `sha256sum`, `pg_restore --list` readability check);
  `infra/backup/restore_postgres.sh` (SHA-256 verify, restore into
  verification database `ai_platform_restore_verify`, RLS forced-table
  count check); `infra/backup/migrate_render_to_neon.py` (recreates
  `ai_app_user` with restricted grants, completion marker tied to the
  configured source database, Alembic version comparison, lines 58, 199-219,
  316-322). Section 2's description of all three matches the code.
- **Weekly Neon dump verified as designed, runs not repo-verifiable
  (`scripts/neon_backup.py`, `docs/BACKUP_STATUS.md`, live 2026-12-05):**
  the script does an encrypted `pg_dump -Fc` via the Neon API
  (AES-256-CBC, pbkdf2) and optionally reports to the app;
  `BACKUP_STATUS.md` documents the weekly external runner and an 8-day
  max-age default (`A30_BACKUP_MAX_AGE_DAYS`, default 8) and states the
  cadence lives in the external Instinct backup task, not the repo. Whether
  a new dump actually lands on the owner's cloud drive after each run is
  an operational check outside the repo and was not verified here. Same
  finding as task 48; unchanged.
- **Cited Actions runs exist and show success (run pages, HTTP 200,
  2026-12-05):** migration-test run 46507910680 (section 2) and the
  2026-12-04 health run 47226802825 (banner) both load and show a Success
  status. The GitHub API was rate-limited during this check, so run
  conclusions were read from the run pages, not the API.
- **Section 3 outbox claim not verified against code.** The publisher
  sentence is phrased as a requirement ("the publisher must require a
  reachable broker before marking an outbox row as published"), not as a
  statement of current behaviour, and the section itself says no durable
  consumer-acknowledgement path is currently evidenced. The publisher
  source file was not located from the raw repo (candidate paths under
  `apps/api/` 404; no directory listing available; GitHub API
  rate-limited), so no behaviour claim is made here either way. Lead or a
  code search can pin the file (`worker.main` is spawned by
  `render_entrypoint.py`).
- **Not verified, kept as written:** the Render Postgres expiry timestamp
  `2026-12-24T14:15:50Z` (suspension 2026-12-24 / deletion about
  2027-01-07 is corroborated by `AI_STATE.md`, the exact timestamp is
  not); the banner's "47 tables matched" vs `AI_STATE.md`'s "47 identical
  row counts" (same fact, different phrasing — no change).
- **Arabic copy:** no Arabic wording in this file; no Arabic decision arose.
- **Open items for the lead:** (1) reconcile sections 1-2 Neon/migration
  status with the 2026-12-03 banner (see above); (2) pin the outbox
  publisher source file for the section 3 requirement; (3) nothing else —
  the six-hour claim and the `AI_STATE.md` path are fixed in the body by
  this task.

Task 342 (branch `muse/p10-dr-neon`): Neon contradictions — listed with line
numbers, then fixed in the body. Base: commit `39aaf91` (live 2026-12-05).
Sources checked live at 39aaf91 (all HTTP 200): `docs/BACKUP_STATUS.md`,
`scripts/neon_backup.py`, `01_Projects/A30_AI_Executive/AI_STATE.md`
(refreshed 2026-12-03 ~22:45, re-checked by the lead 2026-12-03 ~23:10),
`.github/workflows/a30-uptime-monitor.yml`, `MASTER_PLAN_FULL_VERSION.md`
(section 5). Line numbers below are the lines at base 39aaf91.

- **Six-hour probes: already fixed in the body, re-verified (not a live
  contradiction any more).** Task 192 changed section 1 to "scheduled daily
  probes" (line 26) and the banner (line 3) says the uptime-monitor workflow
  "runs daily". The live workflow confirms it: `cron: '23 5 * * *'` with the
  comment "Once a day instead of every 6 hours". "Six-hour" now appears only
  in the historical review notes above (tasks 48/192), which record what was
  found and fixed — not live claims. No body change for this item.
- **C1 — Section 1 Neon bullet (line 22) vs the banner (line 3).** Line 22
  said Neon "contains the default empty database ... Neither contains
  migrated production rows; Neon is a prepared destination, not the live
  database". The banner says "Production data lives in Neon (main
  branch)"; `AI_STATE.md` says "Production database is Neon (project A30
  AI Executive, db a30_ai_platform_migrated)"; `scripts/neon_backup.py`
  calls itself an "Encrypted pg_dump of the live Neon database" and dumps
  `NEON_DATABASE` (default `a30_ai_platform_migrated`). Fixed in the body:
  the bullet now states production data lives in Neon in
  `a30_ai_platform_migrated`. The word "empty" for the default database
  was dropped, not re-asserted — no source at this base states whether
  `a30_ai_platform_db` is still empty. Project name, region, PostgreSQL 16
  and both database names kept as written.
- **C2 — Section 2 migration status (line 43) vs the banner (line 3).**
  Line 43 said "The production database has not yet been copied", the
  Render service was "back online against its original Render database",
  "`A30_NEON_MIGRATION_URL` is empty" and "No production rows were moved
  or changed". The banner says production data lives in Neon, a restore
  was proven 2026-12-03 (47 tables matched, 3 differed only by rows added
  after the dump) and "Do not remove `A30_NEON_MIGRATION_URL`" — which
  only makes sense if the variable is set. `AI_STATE.md` agrees:
  "Production database is Neon ... db a30_ai_platform_migrated" and
  "Restore proven 2026-12-03 ... 50 of 50 tables, 47 identical row
  counts, 3 differ only by rows written after the dump". Fixed in the
  body: the paragraph now states the production database was copied to
  Neon. The Render env values are live service state, not repo-verifiable,
  so the body no longer states any value for them and points at the Render
  dashboard instead (same caution task 192 applied).
- **C3 — Section 2 "remaining credential step" (line 45) vs the banner
  (line 3).** Line 45 presented setting `A30_NEON_MIGRATION_URL` as still
  remaining, with "enable maintenance mode, deploy, verify the migration
  marker and counts" still to do, and the Render database to be kept
  "until a separate encrypted backup and restore have been proven". The
  banner says the migration is done (production data lives in Neon),
  "Do not remove `A30_NEON_MIGRATION_URL`", an encrypted dump is on the
  owner's cloud drive and a restore was proven 2026-12-03 — so the step
  and the condition it waited on are both met. Fixed in the body: the
  paragraph now states the step was completed before the 2026-12-03
  status update (inferred from the banner + `AI_STATE.md`: production
  data could only live in Neon via that step) and keeps the
  secret-handling guard ("in Render's secret environment only; do not
  commit it or paste it into chat").
- **C4 — Acceptance item 1 (line 49) and the section 4 checkbox (line 69)
  vs the banner (line 3).** Line 49 listed completing the controlled
  Neon migration as still to do; line 69 left "Neon target populated from
  a verified source dump; schema, row counts, sequences, roles, and
  tenant RLS compared" unchecked. The banner + `AI_STATE.md` say the
  migration is done and the restore proof compared row counts (47
  identical of 50). Fixed in the body: item 1 is marked done
  (2026-12-03); the section 4 checkbox stays unchecked with an
  annotation — the 2026-12-03 proof covers row counts only, so the full
  schema/sequences/roles/RLS comparison after restore is still open.
  No untested success is claimed.
- **C5 — Status line (line 6) vs the banner (line 3).** The status line
  (written 2026-11-30) said only "a CI-only restore test" exists and
  "production backup and recovery are not operationally verified", while
  the banner says a restore of a real dump was proven 2026-12-03 and a
  weekly Neon dump is scheduled. Fixed in the body: the status line now
  records the one proven restore (2026-12-03, 50 of 50 tables) and the
  scheduled weekly dump, and keeps the caution as "not yet verified as a
  repeating routine" — the weekly runs are not repo-verifiable
  (`BACKUP_STATUS.md`: the schedule lives in the external Instinct backup
  task; its D2 check needs a second report after the next weekly run plus
  a decrypting dump). Status words follow `MASTER_PLAN_FULL_VERSION.md`
  section 9: Neon migration **built**; weekly dump **in progress**
  (scheduled, runs not repo-verifiable); the restore is a one-off proof
  (2026-12-03), not a verified routine.
- **"Last reviewed" (line 7)** updated from 2026-11-30 to 2026-12-05 —
  this task reviewed the page against the live sources above.
- **Backup sources re-checked (`docs/BACKUP_STATUS.md`,
  `scripts/neon_backup.py`, live at 39aaf91):** the script dumps the live
  Neon database (`NEON_DATABASE` default `a30_ai_platform_migrated`,
  role default `a30_app`) via the Neon API, `pg_dump -Fc`, AES-256-CBC
  (pbkdf2, 200000 iterations), rejects dumps under 30 table data entries
  (`A30_BACKUP_MIN_TABLES`, default 30), prints `{file, bytes,
  table_data_entries, sha256}` and optionally reports to the app;
  `BACKUP_STATUS.md` documents the weekly external runner, the report
  route (201/401/404) and the 8-day max-age default
  (`A30_BACKUP_MAX_AGE_DAYS`, default 8). No numbers were invented; every
  number in the body fixes above comes from the banner, `AI_STATE.md` or
  these two files. The "47 tables matched" wording in the banner vs "47
  identical row counts" in `AI_STATE.md` is the same fact in different
  phrasing — no change.
- **Not verified, kept as written:** the Render Postgres expiry timestamp
  `2026-12-24T14:15:50Z`; the 2026-12-04 GitHub Actions health claim and
  run 47226802825 (task 192 re-verified both from the run pages; not
  re-checked here); whether a new dump actually lands on the owner's
  cloud drive after each weekly run (operational check outside the repo).
- **Arabic copy:** no Arabic wording in this file; no Arabic decision arose.
- **Open items for the lead:** (1) confirm the Render service env values
  (`A30_NEON_MIGRATION_URL`, `A30_MAINTENANCE_MODE`) in the Render
  dashboard — the body no longer states them; (2) the section 4 Neon
  checkbox stays open until the full schema/sequences/roles/RLS
  comparison after restore is evidenced; (3) the weekly dump's D2 check
  (second report after the next weekly run, dump decrypts) is still
  pending.

## Source: AI-Platform/docs/FINISH_LINE.md

## Review notes (2026-12-05)

- Item 1 APK name corrected: FINISH_LINE.md said the owner installs `A30-debug-2.1.0.apk`, but no such file exists. Verified live 2026-12-05 against `.github/workflows/a30-android-apk.yml` (artifact `A30-debug-apk`, path `.../apk/debug/app-debug.apk`) and `docs/ANDROID_INSTALL.md` (artifact `A30-debug-apk`, a zip holding `app-debug.apk`; install `app-debug.apk`). The version string `v2.1.0 (3)` in item 1 is correct — ANDROID_INSTALL.md gives the app as `com.a30.executive`, v2.1.0 (3) — so it is unchanged.
- No Arabic wording changed in this file (item 1 has no Arabic text); `apps/web/src/i18n/arCopy.test.ts` was read first per the task rules (tanwin-then-alef ًا; sfStep2 has no "(manifest)").
- No other item touched: scope is item 1 wording only.
- Task 161 (numbers and dates only, second pass, 2026-12-05): verified — Wave 5 "7 of 13 live-probed" recomputes: MATRIX_wave34.md lines 37-38 list 7 PASS live (S04, S05, S06, S07, P10, P13, P15) and 6 not live-tested, 7+6=13; OPEN_ITEMS.md also states "Wave 5, 7 of 13 live-probed PASS". Item 11 "48 ops" recomputes: Wave 5 is 13 ops and Waves 6-8 are 35 ops (OPEN_ITEMS.md), 13+35=48. Item 8 "100 CU-h" = 360000 seconds (100 x 3600) recomputes. Item 1 "v2.1.0 (3)" re-verified against docs/ANDROID_INSTALL.md ("App: package com.a30.executive, v2.1.0 (3)"). Item 2 lists three behaviours (Back, upload, download) — count matches. The file has 11 numbered items, matching "all eleven".
- Task 161 conflict (not changed — needs the lead's call): the header update tally "41 live / 4 partial / 6-7 owner-only or unit-only / 1 unprovable of 51" does not sum to 51: 41+4+6+1=52, or 41+4+7+1=53. It also disagrees with item 4's own body ("Today 40 live, 3 partial, 8 built but not counted", which does sum to 51). Neither figure was changed; a recount against MATRIX_wave34.md is needed to say which tally is right.
- Task 161 conflict (not changed): item 4 calls the list the "capped 100-op list", but waves 1-4 are 51 ops and waves 5-8 are 48 ops (item 11), and 51+48=99, not 100. Unverified whether a 100th op exists outside waves 1-8 or the cap number is stale.
- Task 161 date note (not changed): the header update is timestamped "2026-12-03 ~23:10" but item 11's status line inside it says "Status today (2026-12-04)" — the 2026-12-04 date is one day after the update timestamp; left as written, unverified.
- Task 161 unverified (not changed): item 3 "15/15 live" (server side) — no source checked; AI_STATE.md could not be fetched live (404 at both docs/AI_STATE.md and AI-Platform/AI_STATE.md on main, 2026-12-05). Items 6 (2 dumps, 7 days apart), 7 (restore, 2026-12-03), 9 (one green run) and 10 (one TTS call) — Neon drive, CI and TTS state are not checkable from here; left as written. Live API checked 2026-12-05: /api/v1/readyz returns status ready, db ok, no degraded components; web root returns HTTP 200 — but neither proves any item-4/11 op count.
- No Arabic wording changed in this file (it has no Arabic text); tanwin rule checked, nothing to fix.

### Task 347 recount (2026-12-05): header tally vs docs/MATRIX_wave34.md

The header tally cannot be made to sum to 51 from dated sources. Recount (op level, one bucket per op) and the exact blockers:

- **Universe: 52 ops, not 51.** `docs/ops_plan.md` wave headers, counted by ID: W1 14 (S01 S02 S03 S09 S10 W01 W02 W05 W08 W09 W31 P12 P31 P33), W2 13 (S11 S19 S20 S22 S23 W03 W04 W06 W07 W10 P04 P20 P22), W3 13 (S12 S13 S21 S28 S29 W11 W12 W13 W14 P01 P08 P18 P25), W4 12 (S14 S15 S16 S17 S18 W15 W16 W19 W20 P05 P09 P26). No doc names the op the "51" cap removed. **Blocker 1.**
- **Built-not-counted (op level): 6** — S21 (not provable live; the banner's "1 unprovable" is S21 double-listed as its own bucket), S14 and S15 (not wired), S16 and S17 (owner-only, unit-only), op-10 retry path (unit-only). Source: `MATRIX_wave34.md` lines 10-14 and 31-33, `AI_STATE.md` "Failing or not verified".
- **Partial: 3 named with evidence** — W13 (label unification shipped, not counted), W14 (code table served, not rendered-verified at tally time), P09 (Live PASS but "PEM fix needs re-probe"). The 4th partial in the banner tally is named in no dated source. **Blocker 2.**
- **Live: 16 waves-3/4 ops named** in the Live PASS list (S12, S13, S18, S28, S29, P01, P05, P09, P18, P26, W11, W12, W15, W19, W20, W16). Waves 1-2 (27 ops) have no per-op live-probe record in the repo, so the claimed 41 live is not re-derivable: 52 - 6 - 4 = 42 and 52 - 6 - 3 = 43, neither is 41. **Blocker 3.**
- **P08 (W3, approvals inbox filters) has no status bucket** in `MATRIX_wave34.md`, `AI_STATE.md` or `OPEN_ITEMS.md` — listed neither live, partial nor not-counted. P25 is named only as owner-only unit-only. **Blocker 4.**

What would make it sum to 51 (the lead's call): name the capped op removed from the 52 (P08 is the only waves-1-4 op with no status record — the candidate) and name the 4th partial (P25 is the remaining candidate). Then 41 + 4 + 6 = 51 with S21 counted once. Until then the honest statement is: 52 ops; 6 built-not-counted; 3 partial named; 16 named live for waves 3-4; 27 wave-1-2 ops and P08 without dated per-op records.

Other count findings: item 4's body tally ("Today 40 live, 3 partial, 8 built but not counted") sums to 51 but is undated and cites no source; the banner tally (41 / 4 / 6-7 / 1) is dated 2026-12-03 ~23:10 but sums to 52-53 with S21 double-listed. Item 4's check references `docs/MATRIX`, which does not exist; the matrix file is `docs/MATRIX_wave34.md`. Later probes (2026-12-04) upgraded W14 to PASS live and gave S21 a live count for the login route only; both postdate the tally and do not fix the sum. No original claims edited; this note adds the recount only.

## Source: AI-Platform/docs/FREE_TIER_LIMITS_AND_MONITORING.md

## Review notes (2026-12-05)

Checked 2026-12-05 against live repo files on `main` (`render.yaml`,
`apps/api/render_entrypoint.py`, `docs/release/V0_1_KNOWN_LIMITS.md`,
`docs/DISASTER_RECOVERY.md`, `01_Projects/A30_AI_Executive/AI_STATE.md`,
`.github/workflows/a30-uptime-monitor.yml`,
`.github/workflows/a30-android-smoke.yml`) and each provider's public
pricing/docs page. No numbers in the table above were changed by this
review; corrections that need an owner/lead decision are listed here with
their sources.

- Render API (free, virginia, sleeps) - confirmed. `render.yaml` has
  `plan: free`, `region: virginia`, `healthCheckPath: /api/v1/readyz` on
  the API service, and `render_entrypoint.py` starts the worker
  (`worker.main`) as a subprocess inside the same API service, so the
  "API and the worker share one service" line is correct. Render's docs
  say a free web service spins down after 15 minutes without inbound
  traffic and spin-up takes up to about a minute; the 10-45 s in the
  table is the measured range from KNOWN_LIMITS, not a Render figure.
  Source: https://render-web.onrender.com/docs/free
  and https://render.com/articles/platforms-with-a-real-free-tier-for-developers-in-2026
- Render free instance-hours - gap: the table does not mention Render's
  750 free instance hours per workspace per month. One always-on service
  uses about 720-744 hours a month, so the pool covers a single service;
  a second free web service would exhaust it and Render suspends free
  web services until the next month. Source:
  https://render-web.onrender.com/docs/free
- Render static web, cold 3-15 s - kept as a measured figure from
  KNOWN_LIMITS. Render publishes no cold-start figure for static sites
  (they do not spin down; they count against bandwidth and pipeline
  minutes), so 3-15 s is an observation, not a provider limit. Source:
  https://render-web.onrender.com/docs/free
- Render Postgres (old) - confirmed. DISASTER_RECOVERY.md and
  AI_STATE.md both say suspended 2026-12-24, deleted about 2027-01-07;
  the provider rule is 1 GB, expires 30 days after creation, 14-day
  grace period before deletion. Source:
  https://render-web.onrender.com/docs/free
- Render Key Value - confirmed. `render.yaml` has `plan: free` and
  `persistenceMode: off`; Render's docs say a free Key Value instance is
  in-memory only, so "volatile / treat as cache only" is correct.
  Source: https://render-web.onrender.com/docs/free
- Neon Postgres - MOVED (the one limit that changed framing): the table
  says "account cap 360000 s per month". Neon's current Free plan is
  100 CU-hours per project per month - the unit is CU-hours, not
  seconds, and the cap is per project, not per account. 360000 s is
  100 hours of wall-clock, which equals 100 CU-hours only at 1 CU; at
  Neon's 0.25 CU minimum compute the same allowance is about 400 hours
  of runtime. The account-level cap is 20 GB of storage in total across
  projects (1 GB per project, 5 GB egress per project, compute scales
  to zero after 5 idle minutes). The table row was left unchanged
  pending the lead's decision; apply the CU-hours wording with these
  sources. Sources: https://neon.com/docs/introduction/plans and
  https://neon.com/pricing
- Neon "checked on 2026-12-31" - that date is in the future relative to
  this review (2026-12-05). It is a planned check date copied verbatim
  from KNOWN_LIMITS, not a completed check; the check still has to
  happen.
- Gemini API - confirmed as written (the table carries no numbers, so
  nothing to move). Google no longer publishes per-model free-tier
  RPM/TPM/RPD numbers in its docs; the active limits are shown per
  project in AI Studio and Google states they are not guaranteed.
  Third-party readings of AI Studio in October 2026 put Flash-Lite
  3.5/3.1 at 15 RPM and 500 requests/day. Note: Gemini 2.5 Flash-Lite
  access is now limited to developers who previously used the 2.5
  models, and 2.5 requests route to 3.5/3.1 Flash-Lite from 2026-12-01,
  so the exact model IDs pinned in code still need confirming (open
  item below). TTS returning 429 matches KNOWN_LIMITS. Sources:
  https://dev.to/hassann/gemini-api-free-tier-in-2026-limits-models-and-when-you-get-billed-4081
  and https://techpilot.ai/google-ai-studio-free-tier-limits-2026/
- GitHub Actions - confirmed as written for this repo. Public repos run
  on standard runners free (unlimited minutes), and the smoke workflow
  (`a30-android-smoke.yml`) sets `retention-days: 1` on its artifact,
  verified live. GitHub's own default artifact retention is 90 days, so
  the "artifacts kept 14 days" figure is a repo-level setting, not a
  GitHub default - it could not be verified from repo files (open item
  below). Since 2026-10-28 GitHub states the Free plan's included
  compute as $12/month rather than a minute count; public repos are
  unaffected. Sources:
  https://dev.to/kiril_urbonas_a66499a89ad/github-actions-pricing-in-2026-per-minute-rates-and-how-to-cut-the-bill-4ekn
  and https://leanopstech.com/blog/github-actions-storage-billing/
- Monitoring - confirmed. The uptime workflow
  (`.github/workflows/a30-uptime-monitor.yml`, repo root) has cron
  `23 5 * * *` (daily) and its own comment says "Once a day instead of
  every 6 hours". Monitors OFF is confirmed by KNOWN_LIMITS
  (`A30_MONITORS_ENABLED` not set) and the variable is absent from
  `render.yaml`. Note: DISASTER_RECOVERY.md still says "scheduled
  six-hour probes" - that line is stale against the daily workflow, not
  this file's content; flagged for the lead.
- Source-path note: the header cites `AI_STATE.md`, but no
  `AI_STATE.md` exists under the base directory or `docs/`; the live
  file is at `01_Projects/A30_AI_Executive/AI_STATE.md`. The other
  cited sources resolve: `render.yaml` at the base, `release/` and
  `DISASTER_RECOVERY.md` under `docs/`.

Open items (not verified in this review): (1) confirm the "artifacts
kept 14 days" figure in repo Settings > Actions > General (GitHub's
default is 90 days); (2) confirm the exact Gemini model IDs pinned in
code against Google's current free-tier list (2.5 Flash-Lite is
restricted for new projects); (3) run the Neon check planned for
2026-12-31 and record the actual CU-hours used; (4) decide whether to
apply the Neon CU-hours wording and the 750 Render instance-hours gap
to the table above.

### Second pass (2026-12-05) - numbers and dates only

Re-verified 2026-12-05 against live `main`, the live API, and the
providers' public docs. No number in the table above was changed by
this pass; findings are listed here.

- Recomputed sums: 360000 s / 3600 = 100 h (exact); 100 CU-hours at
  Neon's 0.25 CU minimum compute = about 400 h of runtime; one
  always-on Render service uses 720 h in a 30-day month and 744 h in
  a 31-day month, inside Render's 750 free instance-hours per
  workspace per month. Arithmetic confirmed.
- Neon 100 CU-hours per project per month re-verified live on
  https://neon.com/docs/introduction/plans (checked 2026-12-05). The
  table row still frames the cap as "account cap 360000 s per month";
  the CU-hours correction from the first review is still pending a
  lead decision - not restated in the table here.
- Render 750 free instance-hours per workspace per month re-verified
  live on https://render.com/docs/free (checked 2026-12-05); the gap
  (table does not mention the pool) is still open.
- Dates: suspension 2026-12-24 is 19 days after this review; the
  exact timestamp is 2026-12-24T14:15:50Z and deletion is about
  2027-01-07 (14 days later), per DISASTER_RECOVERY.md - the table's
  "deleted soon after" is consistent but undated. The Neon check
  planned for 2026-12-31 is 26 days after this review; it is a
  planned check, not a completed one.
- "10-45 s" (Render API first request) and "3-15 s" (static web cold
  request): NEW - neither range appears in the live
  `release/V0_1_KNOWN_LIMITS.md` (61 lines), DISASTER_RECOVERY.md, or
  `01_Projects/A30_AI_Executive/AI_STATE.md` on `main` today, so the
  first review's attribution of both ranges to KNOWN_LIMITS does not
  verify. Both ranges are kept as measured figures; the source
  document (or a fresh measurement) still needs naming. Listed as
  unverified, not changed.
- "tasks 24 h" in the `/admin/health` card: could not be verified
  from the cited sources or public repo docs; listed as unverified,
  not changed.
- "artifacts kept 14 days": still unverified - it is a repo Settings
  value, and GitHub's default is 90 days. "Smoke artifacts 1 day"
  re-verified live in `.github/workflows/a30-android-smoke.yml`
  (line 62, `retention-days: 1`).
- Uptime cron `23 5 * * *` (daily) re-verified live in
  `.github/workflows/a30-uptime-monitor.yml` (line 12, repo root).
- Live API check 2026-12-05 (`/api/v1/readyz`): status ready, db ok,
  worker_heartbeat_age_seconds 191, llm_key_present true,
  degraded [] - the worker was alive at check time.
- Conflict (unchanged since first review): DISASTER_RECOVERY.md
  line 26 still says "scheduled six-hour probes" while this file
  correctly says daily per the live workflow. DISASTER_RECOVERY.md's
  own 2026-12-03 status update says the monitor runs daily, so that
  file contradicts itself; this file is correct.
- No conflict: KNOWN_LIMITS counts three external providers (Render,
  Neon, GitHub) while this file lists seven service rows - providers
  versus services (Render alone is four rows), plus Gemini.
- No Arabic text in this file, so the tanwin rule does not apply.
- Numeric claims in this file: nine (10-45 s; 3-15 s; 2026-12-24;
  360000 s; 2026-12-31; 14 days; 1 day; cron 23 5 * * *; 24 h). Of
  these, 10-45 s, 3-15 s, 24 h and 14 days are unverified as to
  source; the rest are verified above.

## Source: AI-Platform/docs/GLOSSARY_AR_EN.md

## Review notes (2026-12-05)

- The intro says the Arabic labels are the UI strings in `apps/web/src/i18n/translations.ts`. 21 of the 28 labels appear there verbatim; the 7 below do not, so they read as glossary glosses rather than quoted UI strings — lead to confirm they are intended as glosses: عنصر ذاكرة، اقتران جهاز، بدء بارد، عزل الصفوف، البوابة، اختبار الدخان، ملف التطبيق.
- No Arabic sentence needed rewording: the file is a table of short labels, MSA register throughout. No wrong tanwin form (اً) found; the one tanwin (قريبًا) is already tanwin-then-alef (ًا). Western digits only.

## Source: AI-Platform/docs/GLOSSARY_BY_SCREEN_AR.md

## Review notes (2026-12-05)

- هذا المسرد مختارات: 969 مفتاحًا عربيًا في `translations.ts`،
  والمسرد يغطي الكلمات الرئيسية الظاهرة فقط. مفاتيح الخطأ الكاملة
  في `docs/AR_ERROR_COPY.md`، ومسرد الأخطاء في
  `docs/GLOSSARY_ERRORS_AR.md` (المهمة 326).
- تسميتا `navBudgets` («الميزانيات والتكلفة») و`navKnowledge`
  («المستندات والمعرفة») منقولة حرفيًا من الترجمة الحيّة في هذا
  الالتزام؛ أي قرار بإعادة تسميتهما يبقى لليد.
- كلمات لوحات المشتركين (`sub*…`) فصحى بقرار سابق، وبقيت كما هي.
- لم أتحقق من أن كل كلمة تظهر فعلًا على شاشتها في الواجهة الحيّة؛
  التجميع حسب بادئة المفتاح والاسم، والتأكيد الحي على اليد.

## Source: AI-Platform/docs/GLOSSARY_ERRORS_AR.md

## Review notes (2026-12-05)

- ست رسائل في هذا المسرد تعرض الترجمة الحيّة، وهي تختلف عن جدول
  `AR_ERROR_COPY.md` (الذي يسجّل نص المهمة 25 المقترح): `ruleInvalidJson`
  و`errUNAUTHENTICATED` و`errNOT_FOUND` و`errCONFLICT` و
  `errINTERNAL_ERROR` تقول «حاول مجددًا» / «سجّل الدخول مجددًا» حيًّا
  بدل «حاول مرة تانية» / «سجّل دخولك مرة تانية»؛ و`sfEgressDenied`
  يقول «أضف هذا النطاق» حيًّا بدل «أضف {host}». الصيغة الحيّة أنسب
  أصلًا لأن عائلة `err*` فصحى.
- `deviceCommandNoPermission` بلا خطوة تالية في الترجمة الحيّة نفسها
  («لا يوجد إذن لعرض أوامر الجهاز.») — مَن يرى هالرسالة وما الإجراء
  المتاح له؟ سؤال مفتوح لليد من `AR_ERROR_COPY.md`.
- خطوة `w8CiReasonLimit` («احذف بعض جهات الاتصال…») اجتهاد من
  المهمة 25؛ إن كان الحذف غير متاح للمستخدم، البديل «تواصل مع مالك
  المنصة لرفع الحد» — سؤال مفتوح لليد من `AR_ERROR_COPY.md`.
- لم يُشغَّل بناء أو اختبار؛ التحقق يدوي من الترجمة الحيّة فقط.

## Source: AI-Platform/docs/GLOSSARY_REVIEW.md

## Review notes (2026-12-05)

- **Second pass, Arabic read-through (muse/p3-glossary-review, task 193):** no Arabic sentence in this file needed rewriting. The file's Arabic is glossary terms in the table plus quoted UI strings in the notes; there is no Arabic prose passage to smooth. Register kept: all terms stay MSA, as before.
- **Tanwin checked:** 2 occurrences of tanwin fatha in glossary terms (قريبًا, table + notes), both already in the required tanwin-then-alef form; no alef-then-tanwin form in any term.
- **Digits checked:** Western digits only (2026-12-05); no Arabic-Indic digits.
- **Unsure, listed not rewritten:**
  - SOC = الأمن الدفاعي — docs coinage; the UI only shows the inflected form (`socTitle`). Kept as-is; owner call if a plainer form is wanted.
  - Cold start = بدء بارد — literal MSA; no UI rival form found (docs-only).
  - Device pairing = اقتران جهاز — bare phrase has no standalone UI key (UI has رمز اقتران); kept as-is, already noted above.
- **Not touched:** quoted UI strings (e.g. ثبّت تطبيق A30…, تنبيه فريق الأمن) are verbatim live strings and were left exactly as recorded; changing them here would misquote the UI.
- **Fourth pass, structure and terms (muse/p4-glossary-review, task 243):** table verified — all 29 rows have 5 cells matching the header; headings unique, no contradictions; all 28 English/Arabic term pairs match `GLOSSARY_AR_EN.md` in the same order; sample keys spot-checked against `translations.ts` at base (`memoryPin`, `soonBadge`, `w8PaletteOpen`, `w8CaptureButton`, `pwaInstallButton`, `socTitle`). One mechanical fix: the tanwin note above quoted the forbidden alef-then-tanwin form as an example, so it was reworded to name the form in words instead of showing it.

## Source: AI-Platform/docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md

## Review notes (2026-12-05)

Checked 2026-12-05 against Google's current public help pages and the live
repo code. No step was rewritten: facts, numbers and dates above stay as
written except where a checked source below says otherwise. Base commit
68c3855; the file is byte-identical on main @ 7adcab44.

### Confirmed — no change needed

- 7-day Testing expiry (intro, Current state, step 4): Google's Manage App
  Audience page: "Authorizations by a test user will expire seven days from
  the time of consent. If your OAuth client requests an offline access type
  and receives a refresh token, that token will also expire." The only
  exception is an app requesting only name, email address and profile — this
  app also requests `gmail.send`, so the exception does not apply.
  Source: https://support.google.com/cloud/answer/15549945
- `gmail.send` is a sensitive scope (step 2): Google's Gmail scopes page
  lists `https://www.googleapis.com/auth/gmail.send` ("Send email on your
  behalf") under Sensitive scopes, not Restricted — so no third-party
  security assessment (CASA) is required for this scope, unlike
  `gmail.readonly` / `gmail.modify`.
  Source: https://developers.google.com/workspace/gmail/api/auth/scopes
- Publishing ends the 7-day expiry, and a reconnect afterwards is correct
  (step 4): in Production the app is available to any Google Account and the
  7-day rule no longer applies; tokens issued while in Testing still expire
  on their original schedule, so the owner's reconnect after publishing mints
  the long-lived token. Source: https://support.google.com/cloud/answer/15549945
- Consent-screen fields (step 1): app name, user support email, developer
  contact email, homepage URL and privacy policy URL are the branding fields
  Google requires for external production apps; the homepage must be publicly
  accessible, describe the app (not just a login page) and link the privacy
  policy, which must live on the same domain and disclose how Google user
  data is used. Source: https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification
- Demo video required for sensitive scopes (step 2): Google's demo-video
  guidance requires the end-to-end flow including the OAuth grant, the
  complete consent screen and the app functionality using the requested
  scopes. Source: https://support.google.com/cloud/answer/13804565?authuser=35&hl=hi
- Redirect URIs and mail log verified in code (Operational notes, step 4):
  both URIs exist as routes — GET `/api/v1/auth/google/callback`
  (`apps/api/app/main.py:941`, sign-in) and GET
  `/api/v1/integrations/google/callback` (`apps/api/app/main.py:5279`,
  integrations); the integrations URI is also in the default allowed list
  (`packages/providers/providers/oauth.py`). `gmail.send` is in the Google
  provider's allowed scopes there; sign-in requests only
  `openid email profile` (`apps/api/app/services/google_signin.py`). The mail
  log stores the channel (`INSERT INTO mail_deliveries (id, recipient, kind,
  channel, ...)` in `apps/api/app/main.py:783`) and transactional mail reports
  the channel used (`gmail` | `smtp` | `log`).
  `scripts/gmail_token_maintenance.py` exists live (HTTP 200).
- "In production" status (step 4): a project is In production after
  selecting Publish app. Source: https://support.google.com/cloud/answer/15549945

### Changed — update these steps when the checklist is next edited

1. Step 1 header, console path renamed: Google's console now calls it
   Google Auth Platform, with Branding / Audience / Data Access pages
   instead of "APIs & Services → OAuth consent screen". "Publish app" is on
   the Audience page. The old path still redirects in the console, but the
   current docs use Google Auth Platform.
   Sources: https://support.google.com/cloud/answer/15549945 and
   https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification
2. Step 3, "Publish app → submit for verification" merges two separate
   submissions: (a) Publish app flips publishing status to In production
   (Audience page); (b) verification is a separate flow — Verify Branding
   (automated check, usually minutes; manual review 2–3 business days) →
   Publish branding → then a data-access request in the Verification Center
   for the sensitive scope. Google: "you must have a published branding
   status before you can request verification for data access." Publishing
   while still unverified is possible; the unverified-app warning and the
   100-user cap remain until verification completes.
   Source: https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification
3. Step 3, "Typical review time: 3–7 days for sensitive scopes": Google now
   publishes two different figures — "up to 10 days" on the sensitive-scope
   verification page, and 3–5 business days on another developer page (the
   verification FAQ figure quoted in secondary summaries is 10 business
   days). The checklist's 3–7 days matches neither exactly, so it is kept
   as written; plan against the longer figure (up to 10 days) and keep brand
   verification (2–3 business days; automated check usually minutes) as a
   separate wait. Sources:
   https://developers.google.com/identity/protocols/oauth2/production-readiness/sensitive-scope-verification
   and https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification
4. Step 1, authorized domains "onrender.com entry": imprecise. Google
   requires Authorized domains to contain the top private domains used in
   the App-domain URIs and redirect URIs, verified in Search Console by a
   project owner/editor account. `onrender.com` is a public suffix, so the
   project cannot verify the bare domain; the entry must be the full app
   subdomain (`ai-platform-0f4e.onrender.com`), Search Console-verified.
   Source: https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification
5. Step 2, demo video: the checklist omits three of Google's requirements —
   the consent screen language must be set to English, the browser address
   bar must show the OAuth client ID, and the video must show the feature
   using each requested scope for every OAuth client in the project. Google
   also accepts a YouTube, Google Drive or otherwise accessible link —
   unlisted YouTube is the usual form, not the only one.
   Source: https://support.google.com/cloud/answer/13804565?authuser=35&hl=hi

### Open items (not verifiable from the repo)

- Daily G01 run: `render.yaml` (fetched live) defines no cron service or
  schedule, and the script's own docstring says "Render cron job or local
  cron" — confirm where the daily run is actually scheduled (Render
  dashboard cron vs local cron) before relying on the mitigation in
  Operational notes.
- Personal mode (Google's newer single-account user type: no verification,
  no 7-day expiry, no user cap) was considered and ruled out: it is a
  one-time selection for new apps — an existing External app cannot switch
  to it — and this app's Sign in with Google serves multiple users.
  Sources: https://support.google.com/cloud/answer/15549945 and
  https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification
- Reviewer follow-ups go to the developer contact information and the
  support email on the consent screen (step 3): keep both inboxes watched.
  Source: https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification

### Second pass — links and paths (2026-12-05)

Re-checked 2026-12-05 against live main @ 3211453d ("MUSE_TASKS: batch 7
(179-228)"). Links and paths only; no checklist step was changed. The
first-pass base line above ("Base commit 68c3855 … byte-identical on main @
7adcab44") is superseded by this base.

- File paths, all HTTP 200 on raw.githubusercontent.com/main:
  `scripts/gmail_token_maintenance.py`, `render.yaml`,
  `apps/api/app/main.py`, `packages/providers/providers/oauth.py`,
  `apps/api/app/services/google_signin.py`.
- Code references re-confirmed at the same line numbers: GET
  `/api/v1/auth/google/callback` (`apps/api/app/main.py:941`, POST at :1030),
  GET `/api/v1/integrations/google/callback` (`apps/api/app/main.py:5279`);
  `INSERT INTO mail_deliveries (… channel …)` at `apps/api/app/main.py:783`;
  integrations callback in the default allowed list
  (`packages/providers/providers/oauth.py:69`); `gmail.send` in the allowed
  scopes there (`:45`); sign-in scopes `openid email profile`
  (`apps/api/app/services/google_signin.py:26`).
- Redirect URIs live on the deployed API: GET
  `https://a30-ai-platform-api.onrender.com/api/v1/auth/google/callback`
  returns 200; GET `…/api/v1/integrations/google/callback` returns 400
  (route exists — it rejects the request for the missing OAuth `code`
  parameter; a missing route would be 404).
- Google help URLs, all live: Manage App Audience
  (https://support.google.com/cloud/answer/15549945 — curl returned 429
  rate-limit, confirmed by fetched page text instead), Gmail scopes
  (https://developers.google.com/workspace/gmail/api/auth/scopes — 200),
  brand verification
  (https://developers.google.com/identity/protocols/oauth2/production-readiness/brand-verification
  — 200), sensitive-scope verification
  (https://developers.google.com/identity/protocols/oauth2/production-readiness/sensitive-scope-verification
  — 200), demo video
  (https://support.google.com/cloud/answer/13804565 — curl 429, confirmed by
  fetched page text instead).

### Open items (second pass — links/paths only)

- None: no plainly wrong path or URL was found, so nothing was fixed and
  nothing is left undecided. The first-pass open item stands unchanged:
  `render.yaml` (fetched live) still defines no cron service or schedule,
  so where the daily G01 run is actually scheduled remains unconfirmed.

## Source: AI-Platform/docs/INDEX.md

## Review notes (2026-12-05)

Links-only second pass (task 150). Every file path, folder and URL named above was checked live against main at 3211453d on 2026-12-05: each named file returned HTTP 200 from raw.githubusercontent.com, each named folder returned HTTP 200 on its GitHub tree page.

- Fixed: bare `AI_STATE.md` and `AI_DECISIONS.md` in "Trust order" and in "Housekeeping rules" were plainly wrong — no such files exist under `docs/` (both return 404 there). The real files live at `01_Projects/A30_AI_Executive/AI_STATE.md` and `01_Projects/A30_AI_Executive/AI_DECISIONS.md`.
- Not decided: the "dated 2026-12-03" claim for `docs/images/A30_Project_Map.png` — the file exists, but its date could not be verified (GitHub API rate-limited, 403; the commits page gave no date). The "v2.1.0" Android version, the "100 ops" count for `docs/ops_plan.md`, the "11 yes/no checks" for `docs/FINISH_LINE.md`, and the "U-001.." / "ADR-025.." ranges are claims, not links, and were not re-verified in this pass.

## Source: AI-Platform/docs/KEYBOARD_NAVIGATION.md

## Review notes (2026-12-05)

Second pass, claims checked against code at main `3211453d`:

- Sidebar buttons / no roving tabindex — confirmed: `SidebarNav` renders native `<button class="nav-item">` items and `onNavKeyDown` queries `button.nav-item`; no `tabIndex` is set (`apps/web/src/components/chrome.tsx`, `SidebarNav`).
- Sidebar arrows wrap, Home/End jump, Ctrl/Alt/Meta ignored — confirmed: `nextNavIndex` in `apps/web/src/components/keys.ts` (modulo wrap; returns `null` on modified presses; `Home` → 0, `End` → count − 1). Tests in `apps/web/tests/unit/sidebar-keyboard-nav.test.tsx`.
- Mobile drawer focus trap and return — confirmed: `useFocusTrap(open, () => asideRef.current, onClose, ".drawer-head .icon-btn")` in `chrome.tsx`; `useFocusTrap` in `apps/web/src/components/focus.ts` moves focus into the container on open, wraps Tab via `nextTrapTarget`, and restores focus to the opener on close (falling back to `#main-content`).
- Palette Ctrl/Cmd+K toggle — confirmed: `setOpen((v) => !v)` in the window keydown handler in `apps/web/src/wave8/CommandPalette.tsx`; `isPaletteKey` requires Ctrl or Meta, key "k", no Alt.
- Palette chat-search exception — confirmed: `isPaletteKey` returns false when the event target is inside `[data-chat-search]` unless Shift is held; `data-chat-search="true"` is set on the chat search boxes in `apps/web/src/screens/ConversationsScreen.tsx` (lines 1417, 1575).
- Palette filter — confirmed: `filterCommands` in `CommandPalette.tsx` is a case-insensitive substring match on the visible label; an empty query returns every command.
- Palette strings — confirmed in `apps/web/src/i18n/translations.ts`: `w8PaletteTitle` "روح على", `w8PaletteHint` "Enter للفتح، Esc للإغلاق". Fixed in this pass: `w8PaletteOpen` ("افتح قائمة الأوامر") is defined in `translations.ts` but referenced by no component — there is no opener button; the palette is keyboard-only. The doc now says so instead of calling it "the opener label".
- Palette focus return — corrected in this pass: `useFocusTrap` returns focus to whatever element was focused when the palette opened, not to a dedicated opener button.
- Palette IME behaviour — confirmed for Enter (`onKeyDown` returns early when `isComposing` or `keyCode === 229`); corrected in this pass: Esc still closes the palette mid-composition, because the Escape branch in `useFocusTrap` (`apps/web/src/components/focus.ts`) checks only `event.key === "Escape"` and has no composition guard, unlike `isEscapeDismiss` in `keys.ts`, which is meant to let Esc cancel the candidate list only.
- Palette arrows / Enter / query reset — confirmed: ArrowDown/ArrowUp use modulo wrap over the filtered rows, Enter runs `choose(index)`, and `onChange` calls `setActive(0)` (`CommandPalette.tsx`).
- Tables — confirmed: native `<table>` with `<th scope="col">` in `apps/web/src/screens/KnowledgeAndGovernanceScreens.tsx` and `apps/web/src/screens/DeviceCommandsPanel.tsx`; `.table-wrap` has `overflow-x: auto` (`apps/web/src/styles/global.css`); no keydown handler intercepts arrow keys on tables and no `tabIndex` is set on table cells.
- Paths — corrected in this pass: the Logic lines used `src/...` and `tests/...` shorthand; the repo-relative paths are `apps/web/src/...` and `apps/web/tests/unit/sidebar-keyboard-nav.test.tsx`.

## Source: AI-Platform/docs/LIVE_AUDIT_2026-12-05.md

## Review notes (2026-12-05)

Task 169, branch `muse/nums-live-audit`, base main 3211453d (this file last changed in 8410fbe). Numbers and dates only; no numbers, facts or dates in the body were changed.

### Recomputed sums — all check out
- B059: 0 low + 0 moderate + 0 high + 0 critical = 0 vulnerabilities.
- B055/B063: 900 s = 15 minutes; refresh 30 days in both sections.
- B052: three origins listed (web origin, evil.example, localhost:5173); six methods listed (GET, POST, PUT, PATCH, DELETE, OPTIONS).
- B055: eight JWT claims listed (exp, iat, jti, role, sub, tenant_id, tier, ver); four tamper cases listed.
- B065: five error cases listed (404, 401, 422, malformed JSON, non-UUID device_id).
- B063: four cookies named (ai_access_token, ai_refresh_token, ai_csrf_token, a30_session_hint).
- B053: API HSTS max-age 31536000 s = 365 days = 1 year.

### Verified live on 2026-12-05 (~08:23 UTC)
- B052 preflight re-run (curl OPTIONS /api/v1/auth/login): web origin 200 with allow-origin echo and credentials allowed; https://evil.example 400; http://localhost:5173 400. Live allow-methods are exactly the six listed above; allow-headers is a fixed list.
- B053 headers re-read live: API HSTS max-age=31536000 with includeSubDomains, CSP default-src 'none'; frame-ancestors 'none', nosniff, DENY, referrer-policy strict-origin-when-cross-origin — all as stated. Web: HSTS preload, DENY, nosniff, no-referrer, permissions-policy microphone self with camera/geolocation/payment/usb off, CSP frame-ancestors 'none' — all as stated. Live web HSTS max-age is 315360000 s (10 years); the body states no web duration, so no conflict.
- Live API readyz: status ready, db ok, degraded empty.
- Dates: the file history page lists exactly three commits (8166538, 6d5e048, 8410fbe) building this file, part of the lead's 2026-12-05 audit work, matching the title date.

### Not verified in this pass (unverified, not disproven)
- Deployed build `f924a500`: no build or commit id is exposed by the live web homepage body or the readyz response, so it could not be tied to the live deployment.
- B059 (0 vulnerabilities), B060 (pattern scan), B061 ("two legal-page tests"): re-running the audits or scans was out of scope for this pass (no build or test run), so the counts stand as stated, unchecked.
- B065 "0 hits" grep and the B055/B063 live token and cookie checks: these need response bodies or a throwaway-account login, not re-run in this pass.

### Cross-doc note
- `docs/RENDER_HEADERS_STEP.md` says the four web headers were "not set as of 2026-12-04" — the 2026-12-05 audit above records them live, so that line is now stale by date, not wrong. No other checked doc states a conflicting number: `docs/counts-reconciliation.md` covers op counts only, and `docs/SECURITY_SOC_ARCHITECTURE.md` states no token or header values.

## Source: AI-Platform/docs/LOAD_AND_ZAP.md

## Review notes (2026-12-05)

- Verified live against `tests/load/target_guard.py`: it refuses `ai-platform-0f4e.onrender.com` and `a30-ai-platform-api.onrender.com`; the locust profile (`tests/load/locustfile.py`) and the ZAP workflow both call it, so "both tools refuse the production hosts" is correct.
- Verified live against `tests/load/locustfile.py`: all four endpoints are unauthenticated GETs under `/api/v1/` — the profile line now spells the full paths. No accounts, no writes, no model calls.
- Verified live: `locust` is not in `requirements.txt`.
- Verified live against `.github/workflows/a30-zap-baseline.yml` (repo root): manual run (`workflow_dispatch`) with a staging-URL input, passive baseline scan (`zap-baseline.py -t <target> -r report.html -J report.json -I`), report uploaded as artifact `zap-baseline-report`; `-I` means findings do not fail the run. The workflow name and file path are now spelled out in full.
- Open item: the doc's locust command uses `-r 5 -t 25s`, but the docstring in `tests/load/locustfile.py` documents `-r 2 -t 60s`. Both are valid locust flags; the command was left as written because the 2026-12-04 proof numbers may belong to that run. Lead to confirm which flags the proof run used, or align the doc to the locustfile's canonical command.
- The 2026-12-04 proof numbers (127 requests, 0 failures, median 4 ms, p99 66 ms) were left as written: no run log was found live to check them against.
- No Arabic wording in this file; `apps/web/src/i18n/arCopy.test.ts` was read first per the batch rules (tanwin-then-alef ًا, sfStep2 has no "(manifest)") and no Arabic change was needed.
- Base commit per task brief: 68c3855. Files fetched live from `main` on 2026-12-05.

- Second pass (2026-12-05, task 195, branch `muse/p3-load-and-zap`, base `3211453d`): re-verified live against `main` — no wrong statements found, no body text changed in this pass.
- Re-verified live against `tests/load/target_guard.py`: `PRODUCTION_HOSTS` still lists exactly `ai-platform-0f4e.onrender.com` and `a30-ai-platform-api.onrender.com`, and `assert_safe_target` raises on either. The locustfile's `_guard` listener and the ZAP workflow's "Refuse production hosts" step both call it, so "both tools refuse the production hosts" is still correct.
- Re-verified live against `tests/load/locustfile.py` and the live API: all four profile endpoints are unauthenticated GETs, and unauthenticated GETs to `https://a30-ai-platform-api.onrender.com/api/v1/livez`, `/readyz`, `/public/status`, `/auth/session-state` all returned HTTP 200 on 2026-12-05.
- Re-verified live: `locust` is still not in `requirements.txt` (the locustfile docstring says so too).
- Re-verified live against `.github/workflows/a30-zap-baseline.yml`: workflow name, manual `workflow_dispatch` with required staging-URL `target` input, `zap-baseline.py -t "$TARGET" -r report.html -J report.json -I`, artifact `zap-baseline-report` (`if: always()`), 20-minute timeout — all match the doc.
- Open, carried forward from the first pass: the doc's locust command uses `-r 5 -t 25s` but the locustfile docstring documents `-r 2 -t 60s`; the 2026-12-04 proof numbers (127 requests, 0 failures, median 4 ms, p99 66 ms) still have no run log live to check against; "no staging service exists yet" could not be independently re-verified (no staging host found; the workflow still requires a staging URL input).
- Correction: the first-pass note's "Base commit per task brief: 68c3855" was the batch-4 brief's value, not a verified live HEAD. Live `main` HEAD at this pass is `3211453d`, verified on the commits page 2026-12-05.

## Source: AI-Platform/docs/MATRIX_wave34.md

## Review notes (2026-12-05)

Task 69 (matrix-wave34-review): status-label vocabulary check against
built / gated / live-tested. No content rewritten; facts, numbers and dates
unchanged. Source checked: this file live at base 68c3855 (identical to main);
`apps/web/src/i18n/arCopy.test.ts` read first — no Arabic wording was added,
so the tanwin-then-alef (ًا) and sfStep2 "(manifest)" rules do not arise here.

Labels that fit the vocabulary (with variant spellings):
- live-tested: "Live PASS", "LIVE PASS", "PASS live", bare "PASS"
  (lines 5, 28, 37, 40, 43, 51, 56, 61).
- built + gated, not live-tested: "Built + gated, NOT live-counted" (line 9),
  "Built, gated and deployed, NOT live-tested" (line 44),
  "built, unit-only" (line 32).
- not live-tested: "NOT live-tested" (line 38), "NOT tested" (line 52),
  "Not live" (line 45).

Odd labels — outside the three-term vocabulary, or variant spellings of one state:
1. "LIVE PARTIAL" — W14 (line 29): partial live coverage; a fourth state
   with no agreed name.
2. "NOT PROVABLE LIVE" — S21 route limit table (line 30): cannot be probed
   live; distinct from "not live-tested".
3. "unit-only" / "unit-covered" — S21, S16/S17/P25/P26/S13 owner paths,
   op 10 retry (lines 10, 12, 13, 32); "unit-covered" for the 404
   stale-conversation row (line 14). A test-scope label, not a build/gate
   state; two spellings.
4. "not counted" / "NOT live-counted" — W13/W14 (line 11), S14/S15 (line 31):
   a counting decision, not a status.
5. "not wired" — S14, S15 (lines 12, 31): a build state distinct from "built".
6. "local-only" — Op 15 Android (line 13): 30 JVM tests, local only.
7. "partly by design" — W13, W14 (EN) (line 11).
8. "Not live" row (line 45) mixes a status with lifecycle states:
   "reverted, branch kept" (lang-split) and "parked" (OAuth state cookie).
9. "Not testable or not countable" — cookie-only auto-login, W27 bulk bar,
   subscriber table, W30 admin cards (line 46); "not testable" also for the
   email delivery log retry (line 40).
10. "SKIP" — subscriber table, W30 admin cards, W27 cancel step (line 61).
11. "Gate:" counts (line 58) — a gate tally, not a per-row status label.
12. "(live)" parenthetical — Android WebView chrome80 fix (line 39):
    an informal live marker.
13. "existed before" — W21 (line 38): not a status label.
14. Spelling/casing variants of the same state: "Live PASS" vs "LIVE PASS" vs
    "PASS live" vs bare "PASS" ("75 PASS", line 61; "34 PASS" in the AR 390 px
    probe, line 43); "NOT live-tested" vs "NOT tested"; lowercase "s08"
    (line 43) vs "S08" elsewhere.

Suggestion for the lead (not applied): one spelling per state —
live-tested / live-partial / not-live-tested / not-provable-live /
built-gated / unit-only / not-wired / local-only / not-counted /
parked / reverted.

### Task 196 (p3-matrix-wave34): numbers-and-dates second pass

Base main 3211453d. No numbers, facts or dates in the body were changed.
`apps/web/src/i18n/arCopy.test.ts` was read first — no Arabic wording was
added, so the tanwin-then-alef (ًا) and sfStep2 "(manifest)" rules do not
arise here.

#### Sums recomputed — check out
- Line 21: "7 tables" — 7 names listed (contacts, users, tenants,
  email_login_codes, invite_codes, mail_deliveries,
  password_reset_tokens). 7 = 7.
- Line 36: "Wave 5 (13 ops)" — 13 recomputed from
  `docs/PROBE_wave5_8_2026-12-04.md`: S04, S05, S06, S07, S08, P10, P13,
  P15, P27, W17, W18, W22, W21. Also matches
  `docs/counts-reconciliation.md` ("Waves 5-8: 13+13+12+10 = 48";
  52 + 48 = 100).
- Lines 43, 51: "command palette (19 options)" — confirmed by
  `docs/PROBE_wave5_8_2026-12-04.md` line 166 ("palette lists
  19 commands").
- Lines 5-6 Live PASS list: 18 entries, no total claimed — nothing to
  recompute.
- Line 57: "API 885 + 845" — no total stated in the file; 885 + 845 =
  1730 if summed, but the "+" reads as two separate suites, so no sum
  is asserted and none was added.

#### Numbers verified against code (live, main 3211453d)
- Line 17 "voice cap 4": `apps/api/app/main.py:3558` —
  VOICE_MAX_CONCURRENT default "4". Confirmed.
- Line 30 "S21 20/min rule": `apps/api/app/route_limits.py:31` —
  auth_login POST /api/v1/auth/session, 20 per 60 s sliding window.
  Confirmed.
- Line 30 "after 10 tries" (per-email login limiter):
  `apps/api/app/rate_limit.py:57-59` — login_email_limiter default
  10/min. Confirmed.
- Line 1 "as of b6017329", lines 40/43/49/60 prod codes 4cc4b379,
  3150ecc8, b814d162, 4b6bbc70, tag commit 6f8f3c8f: all six commits exist
  on the repo (HTTP 200 on their commit pages). The tag `v0.1-rc1`
  itself was not verified (no tag listing checked).

#### Conflicts and open items (not changed — lead to confirm)
1. Line 13 "Op 15 Android local-only (30 JVM tests)": does not
   reconcile. At the file's own as-of commit b6017329 only one JVM test
   file existed (AuthAndShizukuUnitTest.kt, 1 @Test); the other three
   test files 404 there. At current main the suite is 15 @Test in 4
   files (AuthAndShizukuUnitTest 1, ManifestTest 2, NetworkErrorsTest 5,
   WebPolicyTest 7; no parameterized tests). "30" matches neither.
   Source of "30" unknown — possibly a local run or a different suite.
2. Line 21 "7 tables without tenant RLS" (dated 2026-12-03): now stale.
   `docs/rls-audit-7-tables.md` records contacts as LIVE via migration
   0036 (merged, main bc179dd7); the other six remain without RLS
   (four by design, users/tenants deferred). Current count is 6, not 7.
   Historical 2026-12-03 claim left as written; needs a dated update,
   not an edit of the old line.
3. Line 30 "after 7 tries with distinct emails": code default is
   20/min (auth_rate_limiter, `rate_limit.py:48-50`), not 7. The "7" is
   a dated probe observation (2026-12-03 22:02) — possibly a prod env
   var (AUTH_RATE_LIMIT_PER_MINUTE) differs from the default. Needs the
   lead to confirm which value prod runs.
4. Line 30 "those 429 responses carry no Retry-After header": current
   code sets Retry-After on both limiters (`main.py:395-402`, ~750) and
   a handler backfills it for 429s (`main.py:305`). The 2026-12-03
   finding may predate that fix; needs a live re-probe to confirm
   Retry-After is now present. Note line 43's 2026-12-04 probe already
   reports "429 with Retry-After" — the two findings contradict each
   other across the two dates.
5. Line 18 "approvals filter 44px": a CSS value with no source named in
   the file; not verified against web code (file path not located in
   this pass). Unsourced, not changed.
6. Line 56 "projected total 0.020439 equals the forecast's projected
   month end": equality claim with no source named (no forecast value
   quoted). Not verifiable from docs; needs the forecast card as the
   source.
7. Line 57 "Gate: web 466, API 885 + 845": gate-run counts with no run
   id or date named; "885 + 845" is ambiguous (two API suites, or one
   total?). Not verifiable from docs.
8. Line 61 "75 PASS, 0 FAIL" and line 43 "16 of 16 screens, 34 PASS":
   probe-run counts; no independent recompute possible from docs (the
   pack list on line 62 names 14 areas, not 75 checks — checks are not
   areas, so no contradiction, just no second source).
9. Line 63 "APK: run 47319994660 ... expires 2026-12-18 10:53 UTC":
   run id not verifiable from docs (needs the Actions run page);
   expiry date is stated.
10. Line 1 title date "(2026-12-03, as of b6017329 + nits)": the file's
    updates run to 2026-12-04 13:58, so the title as-of date no longer
    covers the content. Dated per-section headers carry the real dates;
    title refresh is the lead's call.

### Task 246 (p4-matrix-wave34): structure-and-terms fourth pass

Base HEAD 51f45025. No facts, numbers or dates changed.
`apps/web/src/i18n/arCopy.test.ts` was read first — no Arabic wording was
added, so the tanwin-then-alef (ًا) and sfStep2 "(manifest)" rules do not
arise here (no اً anywhere in the file; "manifest" occurs only inside the
quoted rule in the task 69 / task 196 notes above).

#### Structure checked
- Headings: 13 top-level headings (plus the Review-notes subheadings), no exact duplicates. The "Update 2026-12-04"
  headings differ by time/subject (bare, 13:32, 13:52, 13:58) and are dated
  sections, not duplicates. No contradictory headings.
- Tables: the file contains no Markdown tables (no `|` rows), so there are
  no broken cell counts to fix.
- Title date "(2026-12-03, as of b6017329 + nits)" vs updates running to
  2026-12-04 13:58 — already flagged by task 196 item 10 as the lead's
  call; left unchanged.

#### Terms checked against GLOSSARY_AR_EN.md
- "command palette" (lines 43, 51, 62), "Gate:" (line 57), "APK"
  (line 63), "memory items" (line 52), "tenant", "Documents" (line 7) —
  all match the glossary.
- "Budgets & Usage" (line 56): the EN label matches live
  `apps/web/src/i18n/translations.ts:1390`
  (`navBudgets: "Budgets & Usage"`) exactly. No Arabic UI label is quoted
  anywhere in this file, so no Arabic term needed fixing.
- Line 25 "$ vs دولار in AR": "دولار" is an open question for the owner;
  the glossary has no Dollar entry, so it is not a deviation. Left as
  written.
- Observation, not this file's fix: glossary "Budget = ميزانية" vs live AR
  `navBudgets: "الميزانيات والاستخدام"`
  (`apps/web/src/i18n/translations.ts:402`) — plural, plus cost. If the
  glossary is meant to track live labels it needs its own update; out of
  scope here (this task touches only MATRIX_wave34.md).

#### Mechanical fixes applied
- Line 43: "s08" → "S08" (canonical uppercase;
  `docs/PROBE_wave5_8_2026-12-04.md` uses S08 throughout).
- Line 51: "w29" → "W29" (canonical uppercase;
  `apps/web/src/i18n/I18nContext.tsx:6`,
  `docs/PROBE_wave5_8_2026-12-04.md`, `docs/ops_plan.md` all use W29).

#### Judgement calls (not changed)
1. "op 10" (line 32) vs "Op 10" (line 13): within this file the
   capitalised form appears on line 13 (and "Op 15", lines 13, 33), but
   repo-wide the lowercase form dominates (`docs/OPEN_ITEMS.md:15`,
   `docs/counts-reconciliation.md:17`). Which house style wins is the
   lead's call; left as written.
2. "w27-bulk-bar" (line 61) left lowercase: it is the literal probe
   script filename `tools/probes/w27-bulk-bar.mjs`
   (`tools/probes/README.md:43`).
3. Status-label spelling variants ("Live PASS" vs "LIVE PASS" vs
   "PASS live" vs bare "PASS"; "NOT live-tested" vs "NOT tested") —
   catalogued by task 69 item 14; unifying them is a lead wording
   decision, not a mechanical fix. Left as written.
4. None of the do-not-fix items (P9 vs P9.1 verdict, ten vs 50-domain
   matrix, traceability path prefix, root README items 1-7,
   endpoint-count drift) appear in this file.

### Task 348 (2026-12-05): PASS rows without a dated live-probe source

Every PASS claim in this file was checked for a dated live-probe source (a probe date, deployed commit, or probe account named in this file or another doc).

**Dated — PASS with a source:** every PASS row in the dated update sections: 2026-12-03 22:02 (404 probes, W14 partial, S21); 2026-12-03 ~23:10 (S04, S05, S06, S07, P10, P13, P15, and the owner-session probes); 2026-12-04 (S08, command palette, W28 upload, print, session-hint cookie, memory import, AR 390 px, 429 Retry-After giving S21 a login-route count, B1 chat); 2026-12-04 13:32 (W29, offline indicator, draft autosave, quick capture, W26, P31, W14 rendered AR/EN); 2026-12-04 13:52 (usage outlook); 2026-12-04 13:58 (v0.1-rc1 pack, 75 PASS on prod 4b6bbc70, qa28).

**Marked [no dated live-probe source]:** all 18 rows of the header "Live PASS (probed on deployed build)" list at the top of this file: S12, S13 (non-owner), S18, S28, S29, P01, P05, P09, P18, P26 (non-owner revoke 403), W11, W12, W15, W19, W20, W16 (Tasks, Memory, Documents), "tail paging API", "P01/P05/P09/P18 web EN". Their only date is the file header "(2026-12-03, as of b6017329 + nits)" — a file-level date, not a per-row probe source: no probe date, request log, deployed-commit-plus-account citation, or probe doc names any of these rows. Searched `docs/` for wave-3/4 probe records by op ID; the only probe doc is `PROBE_wave5_8_2026-12-04.md` (waves 5-8). P09's row already carries its own caveat ("PEM fix needs re-probe"). Rows are marked here rather than edited in place to keep the original list verbatim.

## Source: AI-Platform/docs/OPEN_ITEMS.md

## Review notes (2026-12-05)

Task 39 (branch muse/open-items-currency): each open item compared live against 01_Projects/A30_AI_Executive/AI_STATE.md and docs/PROJECT_STATUS.md, both fetched HTTP 200 from raw.githubusercontent.com on 2026-12-05. apps/web/src/i18n/arCopy.test.ts was read first; this note adds no Arabic wording, so its tanwin-then-alef rule and the sfStep2 rule were not triggered. No content lines were changed: no clear typos were found, and every fact, number and date stays as written unless a checked source below says otherwise.

- Current, confirmed in both comparison sources: items 1 (Android WebView hang; owner phone check and scripted login test still open), 2 (Wave 5, 7 of 13 live-probed PASS), 3 (Waves 6-8, 35 ops, unassigned), 4 (S14/S15 not wired; S16/S17/P25/P26/S13/owner POST /admin/invites/op 10 retry unit-only), 7 (GitHub Actions green after going public 2026-12-04; on-device login run still needs QA secrets), 8 (Voice TTS, one live call still to prove), 10 (Android hardening CI-green, no device run), 11 (memory "Load more" B041 and immutable headers B042, no emulator check yet), 13 (account self-delete and cold-start patch held, not deployed), 14 (muse/<topic> branches reviewed as patches, never merged blindly). Sources: AI_STATE.md update 2026-12-05 ~03:30 and PROJECT_STATUS.md (live build aab4f7b0; Known gaps; Backlog and counters).
- Current, confirmed in AI_STATE.md: item 9 (standing backlog 100+ tasks; batches of 25/50) also matches PROJECT_STATUS.md "Backlog and counters"; item 12 (smoke write checks opt-in, not run against production) matches the AI_STATE.md 2026-12-05 update.
- Item 5 (S21): still open. AI_STATE.md records that observed 429 responses carry no Retry-After header because older login limiters trigger first; that does not contradict the shipped-code claim in this file, and no counting decision is recorded in either comparison source. Left as written.
- Item 6 (W14): discrepancy, left as written for the lead to reconcile. This file records DONE 2026-12-04 on b814d162 with the wrong-password login rendered in AR and EN. AI_STATE.md (update 2026-12-04 ~01:55 block) still calls W14 partial, "not checked in a rendered UI", and its 2026-12-05 update block does not mention W14, so it does not supersede that line. PROJECT_STATUS.md does not mention W14.
- RLS ("Needs the owner"): this file matches the newer AI_STATE.md block (2026-12-04 ~01:55): contacts hardened, migration 0036, live; the 4 pre-auth tables without RLS by design; users/tenants deferred pending ADR-0002. Note for the lead: AI_STATE.md's older "Failing or not verified" bullet still lists contacts among the 7 tables with no tenant RLS; that is AI_STATE.md's own stale line, not this file's.
- "Live-proven 2026-12-04 (prod f2e6578e, qa28)": commit f2e6578e is not named in AI_STATE.md or PROJECT_STATUS.md, which name 4cc4b379, 0188d09d, aab4f7b0 and 6100afc2. Left as written; lead to confirm provenance.
- Item 2, "Matrix rows not yet added": neither comparison source says whether MATRIX_wave34.md rows were added since. Left as written; unverified, not marked stale.
- Not covered by either comparison source, left as written: the two Post-v1 Google items (OAuth login-CSRF branch fix-google-oauth-state-cookie; Android sign-in custom-tab fix), the AR_REVIEW.md review (594 strings), the stray-zips proposal, and the "Done recently" weekly Neon backup line. A GitHub API check of the stray-zip files was rate-limited, so their presence was not verified live.
- Deploy-commit note: this file cites 4cc4b379-era commits as provenance of fixes (historical, still true). Current deployed commit per both comparison sources is now aab4f7b0, rollback point 6100afc2. No change made; provenance is historical, not a current-deploy claim.
- Neon dates: the 2026-12-31 free-cap check is still ahead (today 2026-12-05) and the Render old-DB deletion about 2027-01-07 matches AI_STATE.md. Both left as written.

Task 159 (branch muse/links-open-items): links-and-paths second pass on HEAD 3211453d ("MUSE_TASKS: batch 7 (179-228)", 2026-12-05 11:16 +03), verified by raw.githubusercontent.com fetches (200 = exists, 404 = does not). All relative paths resolved against this file's own folder, docs/.

- Fixed (plainly wrong as written): bare `AI_STATE.md` (3 places: intro, item 5, "Done recently") to `../../AI_STATE.md`; `docs/AR_REVIEW.md` to `AR_REVIEW.md`; `docs/rls-audit-7-tables.md` to `rls-audit-7-tables.md`; `scripts/neon_backup.py` to `../scripts/neon_backup.py`; bare `render.yaml` to `../render.yaml`. Each target fetched HTTP 200; each as-written form fetched 404 (docs/AI_STATE.md, docs/docs/AR_REVIEW.md, docs/docs/rls-audit-7-tables.md, docs/scripts/neon_backup.py, docs/render.yaml).
- Verified correct as written (same-dir bare names, HTTP 200 in docs/): `ops_plan.md`, `MATRIX_wave34.md`, `RENDER_HEADERS_STEP.md`, `BACKLOG_PROCESS.md`.
- Verified existing elsewhere: `route_limits.py` at Implementation/AI-Platform/apps/api/app/route_limits.py (HTTP 200); branches `fix-google-oauth-state-cookie` and `fix-web-google-btn-android` both return 200 on their GitHub tree pages.
- Cannot decide, left as written: the stray-zips line. All six named zips return 404 at 01_Projects/A30_AI_Executive/Implementation/AI-Platform/ on this HEAD, and the proposed destination folder 01_Projects/A30_AI_Executive/03_Archive/A30_AI_Executive/ also 404s (GitHub tree page). Either the zips were already moved or deleted, or the hygiene section is stale; lead to confirm before the proposal is acted on. The folder paths `Implementation/AI-Platform/` and `03_Archive/A30_AI_Executive/` are shorthand relative to 01_Projects/A30_AI_Executive/, not to this file's folder.
- Not paths: `WebPolicy.isExternalAuth` is a code symbol (not verified - GitHub code search needs sign-in, no file path given to fetch); `muse/<topic>` is a branch pattern; `onrender.com` is a bare domain, not a checkable URL. The task-39 note above is a historical record and was left untouched; its `docs/PROJECT_STATUS.md` and `apps/web/src/i18n/arCopy.test.ts` shorthand paths are relative to the AI-Platform root (both fetch 200 there), not to docs/.
- No Arabic wording added or changed, so the tanwin-then-alef rule was not triggered. No facts, numbers or dates changed.

## Source: AI-Platform/docs/OPERATOR_RUNBOOK.md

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

## Source: AI-Platform/docs/OWNER_GUIDE_AR.md

## Review notes (2026-12-05)

- §3: «إن ظهر "جاهز" فكل شيء بخير» — الرد الحي من رابط الجاهزية يعيد `"status":"ready"` بالإنجليزية (تم التحقق منه مباشرة 2026-12-05)، فهل يبقى «جاهز» بالعربية أم يُكتب «ready» كما يظهر في الرد؟ لم أغيّر الجملة؛ القرار لكم.
- §8: «فحص هاتفك الحقيقي يوم السبت هو الفحص الذي يُحسب» — أيّ سبت هو المقصود غير واضح من النص وحده؛ لم أغيّر الجملة.

## Source: AI-Platform/docs/OWNER_SESSION_CHECKLIST.md

## Review notes (2026-12-05)

Clarity pass, task 74 (branch `muse/owner-session-checklist-review`). Every step name was
checked against the live UI labels; three small label fixes were made in this file, everything
else matched and was left as written. Facts, numbers and dates were not changed.

Checked live (all HTTP 200, fetched 2026-12-05 from `main`, file identical at base commit
68c3855 — verified byte-for-byte against the 68c3855 raw copy):
- `apps/web/src/i18n/translations.ts` (en + ar strings)
- `apps/web/src/admin/HealthPanel.tsx` (health card rendering)
- `apps/web/src/admin/security/EmailLogPanel.tsx` (email log panel)
- `apps/api/app/member_roles_api.py`, `tests/unit/test_invite_tier_s17.py`,
  `tests/unit/test_tier_audit_s16.py`, `tests/unit/test_member_roles_route_s08.py`
- `docs/PROBE_wave5_8_2026-12-04.md` exists live (referenced in "Send back").
- `apps/web/src/i18n/arCopy.test.ts` was read first; this file has no Arabic wording, so no
  Arabic decisions were needed (no tanwin / sfStep2 issue applies here).

Fixes made (label did not match the current English UI label):
- Step 1: "pending events" -> "Outbox pending" (`healthOutbox`, translations.ts:1113;
  rendered by HealthPanel.tsx:79). The Arabic string ("أحداث بانتظار النشر", "events pending")
  is likely where "pending events" came from, but the English UI shows "Outbox pending".
- Step 1: "last updated time" / "last updated" -> "Updated" (`healthUpdatedAt`,
  translations.ts:1115; rendered by HealthPanel.tsx:84).
- Step 3: quoted "shown only once, copy it now" -> "The code is shown only once - copy it now"
  (`inviteCodeShownOnce`, translations.ts:1133; plain hyphen, as in the UI).

Verified matching — no change needed:
- Step 1: "Platform health" (`healthTitle`), "Deployed commit" (`healthCommit`),
  "Tasks completed (24h)" / "failed" (`healthCompleted24` / `healthFailed24`),
  "Messages (24h)" (`healthMessages24`), "Accounts" (`healthAccounts`), "Worker"
  (`healthWorker`), "LLM key" (`healthLlmKey`), "Present" (`healthYes`), "Refresh"
  (`healthRefresh`), "Unknown" (`healthWorkerUnknown`) — all rendered by HealthPanel.tsx.
- Step 2: "Worker: Healthy" (`healthWorker` + `healthWorkerOk`); alarm quote "the task worker
  has been silent for over 2 minutes" is an exact substring of `healthWorkerAlarm`
  (translations.ts:1939), shown by HealthPanel.tsx:33 when the worker is stale.
- Step 3: "Invite codes" (`inviteCodesTitle`), note box "Note (who is it for)"
  (`inviteNotePlaceholder`), "Max uses" (`inviteMaxUses`), "Revoke" (`inviteRevoke`),
  "Revoked" (`inviteRevoked`), "Active" (`inviteActiveLabel`); non-owner invite create
  returns 403 (test_invite_tier_s17.py:147-148).
- Step 4: "Email delivery log" (`emailLogPanel`), columns When / Recipient / Kind / Channel /
  Status / Error (`emailLogWhen` etc.), "All" filter (`emailLogFilterAll`), "Failed" filter
  option (`statusFailed`), "From date" / "To date" (`emailLogDateFrom` / `emailLogDateTo`),
  "Retry failed" (`emailLogRetryFailed`); retry message renders "Queued: n / Not retryable: n"
  (`emailLogRetryQueued` / `emailLogRetrySkipped`, EmailLogPanel.tsx:52-53).
- Step 5: invite create returns 201 (test_invite_tier_s17.py:107,115); default tier is
  "chat_user", `access_tier: "subscriber"` sets "subscriber" (same file:105-117); tier change
  writes a `tier.granted` audit event with old/new tier (test_tier_audit_s16.py:66).
- Step 5b: PATCH `/api/v1/tenants/{tenant_id}/members/{user_id}/role` returns 200 and the old
  token then answers 401 on `/me` (test_member_roles_route_s08.py:97-105); "reviewer" is a
  valid role (`Role.REVIEWER`, member_roles_api.py:40,67).

Open items / not verified live (lead verifies; no build/test run was done here):
- Behaviour claims (403 for non-owners on the list, 201/200 on invite create, `tier.granted`
  appearing in `/audit/events`, 401 after a role change) were checked against the API unit
  tests above, not against a live run.
- "Free API wakes slowly ... wait up to 45 seconds" and the "about 10 minutes" estimate were
  left as written; no live source was checked for them.
- The invite-codes card was verified by its label (`inviteCodesTitle`); the component file
  itself was not traced.

## Source: AI-Platform/docs/P9.2_PRODUCTION_BLOCKERS_AND_PATCHES.md

## Review notes (2026-12-05)

Numbers-and-dates second pass (task 199, branch `muse/p3-p9-2-production-blockers-and-patches`). Base: main `3211453d`, file fetched live 2026-12-05. Body text unchanged; only this section added.

Verified live against main at the base HEAD (sources in brackets):
- Gradle 8.9 — `.github/workflows/a30-source-validation.yml` sets `gradle-version: '8.9'`.
- `@types/react-dom` `^18.3.1` (and `react-dom` `^18.3.1`) — `01_Projects/A30_AI_Executive/Implementation/AI-Platform/apps/web/package.json`.
- Revision `0008_runtime_role_login` chained after `0007_p8_defensive_soc` — `migrations/versions/0008_runtime_role_login.py` header (`revision = "0008_runtime_role_login"`, `down_revision = "0007_p8_defensive_soc"`).
- Four Dockerfiles — `infra/containers/Dockerfile.api`, `Dockerfile.skill_runner`, `Dockerfile.web`, `Dockerfile.worker`.
- Web `package-lock.json` present — `apps/web/package-lock.json` returns HTTP 200.
- No Gradle wrapper launcher under the platform tree — no `gradlew` file anywhere under `01_Projects/A30_AI_Executive/Implementation/AI-Platform/` (consistent with the "no Gradle wrapper launcher or JAR in the 7x10 tree" line, and with the batch-5 finding that the Gradle wrapper is missing).
- Migrations `0001`–`0039`: 39 files in `migrations/versions/`, latest `0039_perf_indexes.py`.

Sums recomputed: the file contains no arithmetic totals built from listed parts, so there is nothing to add up. Count cross-checks: 4 Dockerfiles = "all four Docker image builds"; migrations numbered 0001–0039 = 39 files, no gap.

Not verified / no source or 'as of' date in the file (open, needs the lead or owner to source or date):
- "Node 20" (Scope/Applied corrections): ambiguous and in tension with main — `.github/workflows/a30-source-validation.yml` uses Node 22 (two `node-version: '22'` entries); only `.github/workflows/a30-android-smoke.yml` uses Node 20. The file does not name which CI workflow it means. Needs the workflow name or an as-of date; do not assume it means the main source-validation workflow.
- Validation run `45288707725`: no date and no link in the file, and the direct GitHub run URL (`github.com/aliwakkaf103-collab/My-workspace/actions/runs/45288707725`) returned 404 on 2026-12-05, so the run and its "all four Docker image builds passed" claim could not be verified. Needs a working link or a date.
- "7x10 snapshot": a label with no source; kept as-is (not a verifiable count).
- "Four Dockerfiles existed in the 7x10 ZIP" and "`.env.example` existed in the ZIP": archive facts about the ZIP, not verifiable from main.
- "Branched from 0002": describes the pre-fix state; not verifiable from current main (`0002_p1_rls_and_core_tables.py` exists, but the old branch point is history).
- "CI uses the repository-root `requirements.txt`": no `requirements.txt` at the `My-workspace` repo root at the base HEAD; the file does not say which root it means. Unverified from main.
- Three "Retest pending" items (Playwright, Android, Alembic) and the "Not production-ready" decision carry no date; "24/7 monitoring" is a requirement, not a measured value.

Conflicts with other docs: none found for the counts in this file. Note: the README's "Known limits" section is dated 2026-12-04 while this file carried no date before this review section.

## Source: AI-Platform/docs/P9_VALIDATION_REPORT.md

## Review notes (2026-12-05)

Second pass, numbers and dates only (task 200, branch `muse/p3-p9-validation-report`). No body text changed.

- Totals recomputed: 10 gates — 4 Passed, 6 Blocked; 4 + 6 = 10. No percentages anywhere in this file.
- No dates anywhere in this file; the report carries no "as of" date. Last change to the file on main: commit `7b4056c9`, 2026-12-05 03:05 +0300 ("ci: remove dead in-project workflow copies; p9 test checks the live one (N8)").
- Git Integrity row is stale (not corrected here — no replacement SHAs invented): `e2656c6`, `1e8a2f5`, `64f0074` do not exist in this repo (checked against a full clone of all refs on 2026-12-05; the GitHub commit pages also return 404). The branches `feat/p7-1-sandbox-hardening`, `feat/p8-defensive-security-soc` and `feat/p9-production-readiness` do not exist among remote branches. `main` is now at `3211453d` ("MUSE_TASKS: batch 7 (179-228)", 2026-12-05 11:16 +0300), not `e2656c6`. Needs the lead to re-verify or re-date this row.
- HTTP `429` verified: `tests/security/test_production_readiness_p9.py`, `test_02_auth_rate_limiter_enforces_429` (lines 62-73): 3 requests return 401, the 4th returns 429 with code `RATE_LIMITED` and a `Retry-After` header. The "3" is a test-only limit set inside the test.
- HTTP `503` verified in code, not in the cited test: `apps/api/app/main.py:5132-5133` maps `SkillSandboxUnavailableError` to `ApiError(503, "SERVICE_UNAVAILABLE")`, and `apps/skill_runner/main.py:75` raises `HTTPException(status_code=503)`. The cited `tests/security/test_sandbox_hardening_p7_1.py` asserts only the exception (`test_01`) and never contains the literal `503`. The source for the 503 is the API code, not the test file.
- File paths verified live on main: `docker-compose.prod.yml` is `infra/containers/docker-compose.prod.yml`; `nginx.prod.conf` is `infra/nginx/nginx.prod.conf`; the workflow is the repo-root `.github/workflows/a30-source-validation.yml`. The bare filenames in the table are correct names but not repo paths.
- Conflict with `03_Archive/A30_AI_Executive/docs-history/P9.1_VALIDATION_REPORT.md`: its row 2.1 marks the "Skill Sandbox Fail-Closed Gate (503 without runsc/firecracker)" **PASSED**, verified in the same test file, while this report marks live sandbox execution **Blocked**. Same underlying check, different verdicts — needs a lead decision, not a silent edit. P9.1 also supplies counts this report omits (62/62 local tests; 3/3 web; 3/3 Android; 4/4 model router; 2/2 SOC; OpenAPI 3.1, 61+ paths) — flagged only, not imported here.
- No live UI strings in this file; nothing removed or altered.

## Source: AI-Platform/docs/PENTEST_CHECKLIST.md

## Review notes (2026-12-05)

Task 56 (batch 4, branch `muse/pentest-checklist-review`): checklist items grouped by
area, each marked covered / partially covered / not covered by
`docs/LIVE_AUDIT_2026-12-05.md` (live audit of the deployed build, web f924a500,
read-only probes, no login except the throwaway QA account in B055/B063).
No checklist wording, fact, number or date was changed; no new tests were added.
All test paths named below were verified to exist live (HTTP 200) on 2026-12-05.

### Authentication and sessions — covered in part

- Token handling (automated) — partially covered: B055 verifies access lifetime
  900 s, refresh 30 days, tampered signature / `alg=none` / edited role claim all
  401, refresh token used as a bearer 401, rotation (old refresh reuse 401) and
  `logout-all` 200. The natural 15-minute expiry was not waited out (claims only);
  refresh-family revocation beyond rotation was not probed live.
- Login brute force (automated) — not covered: B054 was deliberately left out of
  the audit ("kept off on purpose because repeated login attempts could lock the
  throwaway account"). Manual item 6 (15 wrong passwords -> 429) still stands on
  its own "Verified live 2026-12-05" note in this file, not on the audit.
- Cookies and CSRF (automated) — partially covered: B063 verifies the cookie flags
  (`ai_access_token` / `ai_refresh_token` HttpOnly, Secure, SameSite=Lax, refresh
  path-scoped to `/api/v1/auth`; CSRF token and session hint Secure/Lax, not
  HttpOnly by design). The CSRF-header requirement for cookie-authenticated
  writes was not probed live.
- Admin account deletion (automated) — not covered by the audit (CI tests only).
- Support contact (automated) — not covered by the audit (CI test only).
- Password reset (manual item 5) — not covered by the audit.
- Account deletion on a throwaway account (manual item 8) — not covered by the
  audit. Note the known gap above: user self-delete (DELETE /api/v1/me) does not
  exist yet, held per B067.

### Authorization and tenancy — not covered by the audit

- Authz on every route, cross-tenant access (IDOR), row level security — CI /
  integration tests only; the audit ran read-only probes with no login and no
  cross-tenant checks.
- Two QA accounts cross-check (manual item 4) — not covered by the audit.

### Data protection and transport — covered in part

- Headers on the static site (manual item 1) — covered: B053 confirms the web
  CSP header with `frame-ancestors 'none'`, x-frame-options DENY, referrer-policy
  no-referrer, permissions-policy and HSTS (preload); the full CSP lives in a meta
  tag, so `frame-ancestors` comes from the header only.
- CORS on the API (manual item 2) — covered: B052 confirms the web origin is
  echoed, `https://evil.example` and `http://localhost:5173` get 400 with no
  allow-origin header; matches the note already in this file.
- Error bodies (manual item 7) — covered: B065 confirms 404 / 401 / 422 /
  malformed JSON / non-UUID `device_id` all return the standard error envelope
  with a request id and no traceback, file path, library name or SQL text
  (0 hits for traceback, site-packages, psycopg, sqlalchemy).
- Uploads, SSRF, logs redaction (automated) — not covered by the audit (CI tests
  only; the audit made no upload, outbound-fetch or log-redaction probes).
- Audit log integrity (automated) — not covered by the audit (integration test
  only, needs PostgreSQL).

### Privacy — not covered by the audit

- Analytics privacy (automated) — not covered by the audit (CI / web tests only).
- Android WebView privacy (automated) and Android live check (manual item 9) —
  not covered by the audit (no Android probes).
- Audit-only, no checklist row: B061 (public-repo personal-data check, PASS) has
  no matching checklist item; if a row is wanted it belongs in this section, not
  in the automated table.

### Platform and supply chain — covered in part

- Dependency pins (automated) — partially covered: B059 reports npm audit
  (apps/web production deps) 0 vulnerabilities and pip-audit on requirements.txt
  with no known vulnerabilities, no pins changed. Hash-locking is still open (see
  the known gap above: pinned but not hash-locked) and was not part of the audit.
- Supply chain (automated) — not covered by the audit (CI test only).
- Web CSP (automated) — partially covered: B053 confirms the live CSP header and
  meta tag, but the inline-script-hash check against the built index.html is a
  build test, not a live probe.
- Audit-only, no checklist row: B060 (secret scan of the current tree, PASS —
  only test-fixture hits) has no matching checklist item.

### API contracts — not covered by the audit

- API contract drift (automated) — not covered by the audit (script + unit test
  only).

### Coverage summary

- Covered by the live audit: manual items 1 (headers), 2 (CORS), 3 (cookie flags),
  7 (error bodies); token handling in part (B055).
- Partially covered: token handling, cookies/CSRF, dependency pins, Web CSP.
- Not covered (CI tests or manual re-runs only): authz route sweeps, cross-tenant
  access, RLS, login brute force (B054 deliberately excluded), uploads, SSRF, logs
  redaction, analytics privacy, admin account deletion, support contact, Android
  WebView privacy, supply chain, audit log integrity, API contract drift, manual
  items 4 (two QA accounts), 5 (password reset), 6 (login throttle — verified
  separately, not by this audit), 8 (account deletion), 9 (Android).
- Audit-only items with no checklist row: B060 secret scan, B061 personal-data
  check.

Source for every coverage claim above: `docs/LIVE_AUDIT_2026-12-05.md`, fetched
live (HTTP 200) 2026-12-05. Test-path existence checked live the same day
(HTTP 200 for all 12 named files); no test was run.

### Task 175 (batch 6, branch `muse/code-pentest-checklist`): second pass, claims against code

Checked against live `main` (HEAD 3211453d), fetched 2026-12-05. Every behaviour
below was matched to the code or test that does it; the four corrections above
(items 1, 6, 8, cleartext gap) came out of this pass. No test was run.

#### Automated rows — verified against code and tests

- Authz on every route — `tests/security/test_route_sweeps_b7.py::test_every_non_public_route_rejects_anonymous`
  (plus `test_garbage_bearer_never_succeeds_or_crashes`).
- Cross-tenant access — `tests/security/test_cross_tenant_idor_b7.py::test_b_cannot_touch_a_resources_by_path_id`,
  `test_b_lists_never_contain_a_data`.
- Row level security — `tests/integration/test_postgres_rls.py::test_all_tenant_scoped_tables_enforce_force_rls`
  asserts `relforcerowsecurity` and a `tenant_isolation` policy per tenant table, and
  `test_every_public_table_is_force_rls_or_explicitly_allowlisted` forces FORCE RLS or an
  explicit allowlist entry. The allowlist is `alembic_version`, `users`, `tenants`,
  `email_login_codes`, `invite_codes`, `mail_deliveries`, `password_reset_tokens` — this is the
  code behind the known gap that `ai_app_user` has full DML on the identity tables with no RLS.
- Login brute force — `apps/api/app/rate_limit.py`: `login_email_limiter` 10/min,
  `auth_rate_limiter` 20/min, `password_reset_request_limiter` 5/900 s per email,
  `password_reset_confirm_limiter` 10/900 s; wired in `apps/api/app/main.py::create_session`
  (429 `RATE_LIMITED` with a `Retry-After` header). `tests/security/test_auth_throttles_b7.py`
  hammers login (15), register (30), reset request (30) and reset confirm (15) and asserts 429.
  This is why manual item 6 now says 10, not 15.
- Token handling — `tests/security/test_token_confusion_b7.py::test_refresh_token_is_not_an_access_token`,
  `test_logout_revokes_refresh_and_reuse_kills_family`; live audit B055 (900 s access, 30-day
  refresh, rotation, `logout-all` 200).
- Cookies and CSRF — `tests/security/test_cookie_flags_b7.py`; `tests/security/test_csrf_behavior_s09.py::test_every_cookie_authenticated_mutating_route_rejects_missing_or_wrong_csrf`;
  live audit B063 (cookie flags as stated).
- Uploads — `tests/unit/test_document_upload_cap.py`, `test_document_upload_sniff.py`,
  `test_upload_filename_sanitise.py`, `tests/unit/test_upload_zip_total_cap_b7.py::TestOoxmlTotalCap`
  (OOXML total-size and entry-count caps).
- SSRF — NOT matched to code found: no outbound-fetch helper or test asserting private/metadata
  rejection was found in the files checked (`apps/api/app/helpers.py`, `main.py`, the
  `tests/security` files). The closest live control is the skill-sandbox egress allowlist
  (`apps/worker/worker/skill_sandbox.py`, deny-by-default: egress to a host outside
  `execution_policy.egress_allowlist` raises `SkillSandboxViolation`). The row is left as
  written; the lead to confirm which helper/test it refers to.
- Logs — `apps/api/app/log_redaction.py`; `tests/unit/test_log_redaction_b7.py`.
- Analytics privacy — `tests/security/test_privacy_b7.py::test_scrub_event_drops_ip_query_and_exception_text`;
  `apps/web/src/analytics.ts` sets `autocapture: false` and `disable_session_recording: true`.
- Admin account deletion — `tests/unit/test_admin_delete_account_sqlite_b6.py`,
  `tests/unit/test_admin_authz_matrix_b6.py`; route `apps/api/app/main.py::admin_delete_account`
  (`DELETE /api/v1/admin/accounts/{user_id}`).
- Support contact — `tests/security/test_support_contact_authz_b7.py::test_anonymous_is_401`,
  `test_member_session_gets_200_with_only_the_two_fields` (decision recorded in the test:
  every signed-in user may read the contact; only `email` and `whatsapp` are returned).
- Android WebView privacy — `tests/security/test_android_webview_privacy_b7.py::test_microphone_only_granted_to_app_origin`
  (grant only after `isInApp(request.origin)`), console messages debug-only, `redactUrl` in logs.
- Supply chain — `tests/security/test_supply_chain_b7.py::test_every_workflow_declares_top_level_permissions`,
  `test_no_pull_request_target_or_workflow_run`, `test_third_party_actions_pinned_to_commit_sha`,
  `test_dockerfiles_run_as_non_root`, `test_ci_pip_audit_covers_the_pinned_tree`.
- Web CSP — `apps/web/src/cspBuild.test.ts` builds the app and asserts every inline script in the
  built `index.html` is covered by a sha256 hash in the built CSP (`buildCsp` in `apps/web/src/csp.ts`).
- Dependency pins — `requirements-constraints.txt`; `tests/security/test_requirements_pins_b7.py`;
  pip-audit over the pinned tree is asserted in the supply-chain test above.
- Audit log integrity — `tests/integration/test_audit_append_only_pg.py::test_runtime_role_select_insert_ok_update_delete_denied`:
  migrations 0002/0008 revoke UPDATE/DELETE from `ai_app_user` and the `prevent_audit_mutation`
  trigger rejects UPDATE/DELETE for every role including the owner.
- API contract drift — `scripts/openapi_contract_check.py`;
  `tests/unit/test_openapi_contract_check_j06.py`.

#### Manual items — verified live or against code

- Item 1 (headers) — probed live 2026-12-05 (`curl -sI https://ai-platform-0f4e.onrender.com/`,
  twice, once cache-busted): `content-security-policy: frame-ancestors 'none'`, `x-frame-options DENY`,
  `referrer-policy: no-referrer`, `permissions-policy: microphone=(self), camera=(), geolocation=(),
  payment=(), usb=()`, `strict-transport-security: max-age=315360000; includeSubdomains; preload`.
  No `content-security-policy-report-only` header is served yet, although `render.yaml:19-20`
  ships it and `apps/web/src/cspReportOnly.test.ts` pins its exact value against
  `buildReportOnlyCsp` in `apps/web/src/csp.ts` — item 1 now lists it with a re-check note.
- Item 2 (CORS) — live audit B052 confirms the web origin echoed, `https://evil.example` and
  `http://localhost:5173` get 400 with no allow-origin header.
- Item 3 (cookie flags) — live audit B063 confirms.
- Item 4 (two QA accounts) — manual; the automated side is the cross-tenant test above.
- Item 5 (password reset) — `tests/security/test_password_reset.py`: known and unknown emails get
  an identical 202 with identical data; an expired token is rejected (400). Single-use of the link
  ("works once") is not confirmed by a named test — open.
- Item 6 (login throttle) — corrected 15 -> 10 (see the rate-limit code above). The batch-4 note
  in this file that quotes "15 wrong passwords" refers to the old wording.
- Item 7 (error bodies) — live audit B065 confirms the standard envelope with no traceback,
  file path, library name or SQL text.
- Item 8 (account deletion) — BLOCKED, corrected above: `main.py` has only
  `GET /api/v1/me` (`get_current_user`, line 1528) and the admin delete route; no
  `DELETE /api/v1/me` route exists on current main.
- Item 9 (Android) — the microphone check is backed by the WebView privacy test above
  (grant only to the app origin). The cleartext check now matches the release config
  (`cleartextTrafficPermitted="false"`); the install / no-debug-bridge steps stay manual and
  were not re-verified here.

#### Known gaps — verified against code

- Base images pinned by tag, not digest — confirmed: `infra/containers/Dockerfile.api`
  (`FROM python:3.11-slim`, `USER 10001:10001`), `Dockerfile.web` (`FROM node:20-alpine`,
  `FROM nginx:1.27-alpine`, `USER nginx`), `Dockerfile.worker` (`FROM python:3.11-slim`,
  `USER 10001:10001`).
- `/metrics/prometheus` 401 without a session — `apps/api/app/main.py::get_prometheus_metrics`
  calls `enforce_prometheus_access`; the comment there states `A30_PROMETHEUS_PUBLIC=0`
  requires a session with `usage:read`.
- `/docs` and `openapi.json` disabled in production — `apps/api/app/main.py:239`
  (`_DOCS_ON = APP_ENV != "production"`) gates `openapi_url` and `docs_url` (lines 243-244).
- Cleartext exception — corrected above: debug-only overlay, not in the release APK.

#### Landed 2026-12-05, checked because the task note names them

- Phone-control kinds — device side executes exactly seven kinds
  (`SafeCommandExecutor.kt`, `when (cmd.kind)`: `OPEN_APP`, `NOTIFY`, `TORCH`, `VIBRATE`,
  `CLIPBOARD_SET`, `OPEN_URL`, `RING`; anything else is acked `failed` with
  `refused:not_supported_on_device`). Server side `apps/api/app/device_command_policy.py::COMMAND_ALLOWLIST`
  lists 17 kinds: the seven plus `device.ping`, `device.sync`, `device.locate`,
  `notifications.read`, `messages.read`, `messages.send`, `calls.place`, `calls.end`,
  `payments.initiate`, `payments.status`; the `messages.*` / `calls.*` / `payments.*` kinds are
  approval-gated (`APPROVAL_PREFIXES`). Note: `docs/android-phone-control.md` review notes say
  13 — the live count is 17 (the four newest kinds were left out of that count); that file is
  task 170's, flagged here only.
- CSP Report-Only header — landed in `render.yaml:19-20`, `apps/web/src/csp.ts::buildReportOnlyCsp`
  and `apps/web/src/cspReportOnly.test.ts`, but not yet served live (see item 1 above).
- B057 audit change — no B057 section was found in `docs/LIVE_AUDIT_2026-12-05.md` (covers
  B052, B053, B055, B059, B060, B061, B063, B065), `MUSE_CHAT.md`, `MUSE_TASKS.md` (B057 appears
  only in the batch-6 task text) or `docs/RENDER_HEADERS_STEP.md`, so no B057 claim could be
  checked; the two landed changes above are what was verified instead. Open.

#### Arabic

- This file has no Arabic wording, so no tanwin fix was needed (checked: no `اً` / `ًا` present).

## Source: AI-Platform/docs/PERF_BUDGET.md

## Review notes (2026-12-05)

Clarity pass only; all numbers, facts and dates are unchanged.

Checked live against the code and the live sources (2026-12-05, main HEAD):

- `apps/web/scripts/check-bundle-budget.mjs` exists (HTTP 200): budgets are initial 115 KB,
  entry JS 90 KB, CSS 12 KB, any single lazy chunk 25 KB — as stated in Guard against regressions.
- `apps/web/tests/unit/bundle-budget.test.ts` exists (HTTP 200) and unit-tests `evaluate()` —
  the "pure check is unit tested" claim holds.
- `apps/web/index.html` exists (HTTP 200): the font stylesheet is loaded with `media="print"` and
  swapped to `all` on load, with `display=swap` — the "without blocking first paint" claim holds.
- `apps/web/package.json` exists (HTTP 200): the `build` script is
  `tsc --noEmit && vite build && node scripts/prepare-posthog-sourcemaps.mjs` — no bundle-budget
  check wired in, so the "not wired into CI or `npm run build`" claim holds.
- `docs/RENDER_HEADERS_STEP.md` exists (HTTP 200) and confirms `render.yaml` headers are ignored
  for this static site.
- `apps/web/src/i18n/arCopy.test.ts` was read first: this file contains no Arabic strings, so the
  tanwin-then-alef and sfStep2 rules do not apply here.
- The file at base commit 68c3855 is byte-identical to the file on main HEAD (verified by fetching
  the raw file at both refs; latest main per the GitHub API is 7adcab44, 2026-12-05T07:16:29Z).

What changed in this pass: "commands below" now points at Re-measure; the "same" cells in the
requests row now read "same as run 1"; "(6 calls each)" now reads "(6 calls to each endpoint)";
the guard limits are now a limit/measured table instead of a parenthetical list; the Re-measure
step now repeats the baseline throttling settings instead of "as above". No numbers changed.

Open items (flagged, not silently fixed):

- The measured sizes differ slightly between sections: entry JS 74.3 KB in the Baseline table vs
  71.8 KB in Guard against regressions, CSS 9.1 KB vs 8.8 KB, largest lazy chunk 18.5 KB vs 18 KB.
  The guard figures are internally consistent (71.8 + 8.8 + 15.5 + ~1.2 KB html ≈ 97.3 KB), so
  the two sections likely come from different builds. Lead to confirm which build each came from;
  do not reconcile by editing — it needs a re-measure, not a wording fix.
- The "uptime workflow's scheduled ping" sentence was left unchanged: no workflow file was found at
  the checked locations (no `.github/workflows` at the repo root or under AI-Platform via the
  unauthenticated GitHub API; code search needs auth). Lead to confirm the workflow's location.
- Baseline timings (TTFB/FCP/LCP, API latencies, `dist/` 716 KB) were not re-measured here — no
  build or test runs in this task; the lead verifies.

Second pass, numbers and dates only (2026-12-05, task 167, main HEAD `3211453d`):

Recomputed sums — all check out, no numbers changed:

- Fonts: 166 KB + 31 KB = 197 KB, so "about 200 KB" holds.
- Guard initial load: 71.8 + 8.8 + 15.5 + ~1.2 KB (html) = 97.3 KB, as stated.
- `max-age=31536000` is exactly 365 days, so "one-year" holds.
- "Three cold loads" matches the three runs in the table; 6 calls x 3 endpoints = 18 calls
  in total (now stated in the text).
- Baseline date verified: commit `3144ee7e` (full `3144ee7e80822ebe26780203e6f58bca1dc3c392`)
  was committed 2026-12-04T18:00:18+03:00, matching "Measured 2026-12-04 ~18:00 (+03)".
  The file itself did not exist at that ref (raw fetch 404) — it was written later about that
  measurement; that is consistent, not an error.
- Live sources re-checked at main HEAD `3211453d`: guard limits in
  `apps/web/scripts/check-bundle-budget.mjs` are still 115/90/12/25 KB; `apps/web/index.html`
  still sets the font link `media = "print"` and swaps to `all` on load; `apps/web/package.json`
  build script still has no bundle-budget check; live API `/api/v1/readyz` returns ready, db ok.

Still open / unverified (carried forward, not silently fixed):

- Guard Measured column has no measurement date and differs from the Baseline table (entry JS
  74.3 vs 71.8 KB, CSS 9.1 vs 8.8 KB, largest lazy chunk 18.5 vs 18 KB) — needs a re-measure,
  not a wording fix. Flagged in the text above the Guard section.
- First-load transfer 105.7 KB vs the sum of its named parts (74.3 + 9.1 + 15.5 = 98.9 KB):
  the remaining ~6.8 KB is not itemised in the file — unverified, needs a re-measure.
- Baseline timings, API latencies and `dist/` 716 KB were not re-measured here — no build or
  test runs in this task.
- The "uptime workflow's scheduled ping" sentence is still unconfirmed: no workflow file was
  found at the checked locations.

## Source: AI-Platform/docs/PERF_COST.md

## Review notes (2026-12-05)

Task 53 (muse/perf-cost-review): clarity pass and units check (CU-h, seconds, MB) on this file at base 68c3855. No numbers changed except where a checked source is named. No Arabic wording in this file, so the arCopy.test.ts rules (tanwin-then-alef ًا, sfStep2 without "(manifest)") do not apply here; the test file was read first.

Units check — arithmetic verified, all consistent:
- Worker queries fit 5 per tenant + 13 fixed: T=1: 18, T=20: 113, T=100: 513 (5x13=18, 5x20+13=113, 5x100+13=513).
- CU: 0.25 CU x 24 h = 6 CU-h/day; x 30 days = 180 CU-h/month, which exceeds the 100 CU-h cap — the concern as stated holds. Body now says "(30-day month)" since the month length was unstated.
- Vector size: 1536 dims x 4 B = 6,144 B, about 6 KB; 100k chunks is about 600 MB, as stated.
- RAM per chunk: about 40 KB, matches the measured comment in apps/api/app/services/knowledge.py @68c3855 ("about 40 KB of RAM per 1536-d chunk (measured)"). 10k chunks x 40 KB is about 400 MB against the table's 404 MB peak (48 MB baseline); 50k chunks extrapolates to about 2 GB, as stated.
- LIKE cost: "about 125 ms per 150k messages" matches the table's 126 ms conversation-search row.
- Retrieval guardrails match apps/api/app/services/knowledge.py @68c3855: full scan at or below KNOWLEDGE_FULL_SCAN_MAX (default 2000) rows, on SQLite, or when the query vector is not 1536-d; otherwise the 200 nearest vectors (KNOWLEDGE_ANN_CANDIDATES, default 200) plus up to 200 keyword rows ordered newest first; pgvector failure rolls back to a savepoint and falls back to the full scan.
- Worker idle backoff matches apps/worker/worker/main.py @68c3855: WORKER_IDLE_MIN_SECONDS default 5, WORKER_IDLE_MAX_SECONDS default 60, doubling up to the max.
- Migration 0038 verified in migrations/versions/0038_drop_duplicate_indexes.py @68c3855: drops exactly idx_messages_tenant_conv_seq and idx_idempotency_tenant_key; downgrade recreates both.
- Free-tier limits verified against the live vendor docs (checked 2026-12-05): Neon Free is 100 CU-hours per project per month, scale to zero after 5 min, 1 GB storage per project, 5 GB egress, 6-hour restore (neon.com/docs/introduction/plans, neon.com/faqs/free-plan-limits-and-quotas); Render Free is 750 instance hours per month, 512 MB RAM, sleeps after 15 min idle, about 1 min cold start, free Postgres expires 30 days after creation (render.com/docs/free and current Render pricing coverage).

Correction made (checked source named):
- load_pinned: the old line said it "returns all active rows". apps/api/app/memory_pins.py @68c3855 shows the SQL has no LIMIT and fetches every active row, but the function returns `out[:pin_limit()]` — at most 10 rows by default (MEMORY_PIN_LIMIT, clamped 1-50). The body line now says the fetch reads all active rows while the return is capped at pin_limit() (default 10). The cost concern stands for the fetch, not the return.

Clarity notes (no change made, facts left as written):
- Time units are spelled inconsistently: "5 s" / "60 s" / "0.47 s" but "5-minute" / "15 min" / "about 1 min" / "6 h". No value is wrong; a future style pass could pick one form.
- "150 MB at 61k vectors locally" (storage note) does not say explicitly whether 150 MB is the HNSW index size; left as written — no checked source confirms which size it is.
- "75 ms for 80k chunks" (DB side, retrieval section) has no matching row in the measured tables; left as written — it is a measurement claim, not a unit error, and this check did not re-measure it.
- The WORKER_IDLE_MAX_SECONDS option says "300+": Neon scale-to-zero is 5 min (300 s), so the value must exceed 300 s for Neon to sleep at all — "300+" is correct as written; 300 flat would not be enough.
- The "364 MB" dataset size and the EXPLAIN table times were not recomputed; no source available to this check contradicts them, so they stay as written.

Task 201 (muse/p3-perf-cost): second pass, numbers and dates only, at base 3211453d. No body numbers changed. No percentages exist in this file (the only "%" characters are LIKE '%x%' patterns). Every count and date below carries its source or as-of date.

Sums recomputed, all consistent:
- EXPLAIN dataset rows: 150k + 150k + 120k + 50k + 150k + 150k = 770k rows. The "(364 MB)" total cannot be recomputed from the row counts (no per-row sizes given) — a measurement claim, left as written, as of the 2026-12-04 review date in the title.
- CU: 0.25 CU x 24 h = 6 CU-h/day; x 30 days = 180 CU-h/month, 80 CU-h over the 100 CU-h cap. (Neon docs add that 0.25 CU runs 400 h/month inside the 100 CU-h allowance — consistent.)
- Worker queries: 5 per tenant + 13 fixed (T=1: 18, T=20: 113, T=100: 513) — rechecked.
- Vectors: 1536 dims x 4 B = 6,144 B, about 6 KB; 100k chunks is about 614 MB ("about 600 MB" as stated).
- RAM: 10k chunks x about 40 KB is about 400 MB; the table peak is 404 MB with a 48 MB baseline, which implies about 36 KB/chunk net — "about 40 KB" is approximate, left as written. 50k chunks extrapolates to about 1.9 GB ("about 2 GB" as stated).
- Tenant split: 80/20 of 150k messages is 120k/30k. The EXPLAIN table is "one tenant" and the retrieval table is "one tenant per size" — different experiments, not a conflict.

Re-verified live at base 3211453d (checked 2026-12-05):
- apps/api/app/services/knowledge.py: KNOWLEDGE_FULL_SCAN_MAX default 2000, KNOWLEDGE_ANN_CANDIDATES default 200, 1536-d, "about 40 KB of RAM per 1536-d chunk (measured)" — unchanged since task 53.
- apps/worker/worker/main.py: WORKER_IDLE_MIN_SECONDS default 5, WORKER_IDLE_MAX_SECONDS default 60.
- migrations/versions/0038_drop_duplicate_indexes.py: drops exactly idx_messages_tenant_conv_seq and idx_idempotency_tenant_key; downgrade recreates both.
- apps/api/app/memory_pins.py: pin_limit() default 10, clamped 1-50; load_pinned returns out[:pin_limit()].
- .github/workflows/a30-uptime-monitor.yml: cron '23 5 * * *' — daily 05:23 UTC, as stated; confirms the monitor is daily, not six-hourly.
- Neon Free limits re-checked live 2026-12-05 (neon.com/docs/introduction/plans): 100 CU-h per project per month, scale to zero after 5 min idle, 1 GB storage per project, 5 GB egress, 6-hour restore — all as stated.

Conflicts / open (no change made):
- "Profiled 23 GET endpoints" has no stated denominator, and endpoint totals conflict across docs (batch-5 finding: 33 of 54 endpoints in neither API_REFERENCE nor openapi.yaml; API_REFERENCE counts vary). 23 is a measured subset, not a total — left as written; needs an endpoint-count reconciliation, not a wording fix here.
- docs/PERF_BUDGET.md reports live /readyz 123-148 ms vs this file's 4-8 ms local SQLite latency — different contexts (live network vs local SQLite), not a conflict.
- "75 ms for 80k chunks" and "150 MB at 61k vectors locally" still have no matching measured row — carried over from task 53, left as written.

Dates: the only dates in the file are the title review date (2026-12-04, the as-of date for all local measurements) and the review-notes date (2026-12-05); no other date claims exist.

## Source: AI-Platform/docs/PERSONAL_KNOWLEDGE_FLOW.md

## Review notes (2026-12-05)

Clarity pass against the live code and the current Memory screen wording, base main @ 68c3855. Docs only; no body text was rewritten — findings are listed here for the lead to apply. `apps/web/src/i18n/arCopy.test.ts` was read first; no Arabic wording was changed in this review (tanwin-then-alef ًا, never اً; `sfStep2` has no "(manifest)").

### Wording mismatches (Memory screen)

- "Memory Center" (used twice: "so the Memory Center can show where each fact came from"; "Memory Center UI wiring") does not match any live screen wording. Checked source: `apps/web/src/i18n/translations.ts` @ 68c3855 — no "Memory Center" string exists. The live names are `navMemory` "Long-term memory" / "الذاكرة طويلة الأمد" and `subMemoryTitle` "My memory" / "ذاكرتي". Suggested replacement, not applied here: "My memory screen".
- The "My memory" browser (`apps/web/src/subscriber/SubscriberMemoryBrowser.tsx` @ 68c3855) shows columns Subject / Type / Content / Status / Confidence and no source/provenance column, so "the Memory Center can show where each fact came from" is a goal, not current screen behaviour. Provenance exists server-side (`source` field on memory items, `apps/api/app/services/memory_provenance.py`).
- "teach A30" entries have no matching UI wording: no "teach" string exists in `translations.ts` @ 68c3855. The doc itself names the UI approve affordance as "the missing piece", so "teach A30" reads as a proposed label only.
- Status wording otherwise matches: the doc's `candidate` / `active` are the API statuses; the screen shows them as "Pending your approval" (`memoryPendingApproval`) / "Active" (`memoryActiveLabel`), with counts "pending review" (`memoryCandidatesCount`) / "active" (`memoryActiveCount`). Categories on screen are fact / preference / project_context / instruction / reference (`memoryCat*`), matching the doc's `category` field. No change needed.

### Claims checked against code (kept as written unless noted)

- Memory endpoints exist, but the doc's line citation is stale: `apps/api/app/main.py:1605-1741` at 68c3855 is admin invite endpoints, not memory. The memory endpoints are at `main.py:3823` (`GET /api/v1/memory/search`), `:3870` (`POST /api/v1/memory/items`), `:3989` (`POST /api/v1/memory/items/{id}/approve`). Source: `main.py` @ 68c3855.
- Approval gate confirmed: create inserts status `candidate` (`main.py:3912`); approve promotes to `active` / `rejected` (`:3989-4040`); `contains_secret` blocks at create (`:3876`); same-subject+category lookup against active items sets `conflict_with_id` (`:3895-3912`).
- "Worker calls `knowledge_search` on every task" holds for planned tasks: `build_execution_plan` (`apps/api/app/services/planner.py`) puts `knowledge_search` as step 1 (context check) and step 3 (verify) of every plan; the worker registers the tool per tenant (`apps/worker/worker/main.py:173-190`) and falls back to a `knowledge_search` step when a plan has no steps (`:349`).
- Hybrid retrieval confirmed: `hybrid_knowledge_search` in `apps/api/app/services/knowledge.py` ("Hybrid semantic (vector) + keyword search across documents and active memories"); `GET /api/v1/knowledge/search` at `main.py:4877`.
- Documents confirmed: `POST /api/v1/documents` at `main.py:4307`; the upload path calls `process_document_bytes` (`main.py:4825`); `apps/worker/worker/documents.py` chunks (800 chars / 150 overlap) and embeds.
- "His seven rules" confirmed: `AI_PERSONA.md` ("His rules", 7 numbered rules, including free-tier-only and "important things need his approval"). Decisions U-009 (automatic user-controlled memory), U-012 (continuous monitoring, no unnecessary notification noise) and U-026 (Persistent Knowledge Core, source-backed knowledge) confirmed in `AI_DECISIONS.md`.
- Seed batch confirmed: `scripts/seed_persona_memories.py` exists, posts with `source: "seed-persona-v1"`, items enter as candidates; `seeds/persona_seed.example.json` exists.
- Embedding model NOT confirmed as written: the doc says `text-embedding-004` via the Gemini key. Checked source `packages/providers/providers/embeddings.py` @ 68c3855: the Gemini provider default is `gemini-embedding-001` (OpenAI default `text-embedding-3-small`); `text-embedding-004` appears nowhere in that file or in `main.py`, and `render.yaml` sets `GEMINI_API_KEY` but no `EMBEDDING_MODEL` override. Left as written — confirm against the live Render env (`EMBEDDING_MODEL` may override the default) before changing.
- "Tenant isolation is enforced by RLS (`ai_app_user` role)" NOT confirmed as written: no `ai_app_user` / RLS reference was found in `main.py`, `knowledge.py`, or `migrations/versions/0004_p3_memory_and_knowledge.py`. Tenant isolation is enforced in code by `tenant_id` filters on the memory/knowledge queries. Left as written — confirm the RLS mechanism or reword to tenant-id scoping.
- "It returned 0 matches in production only because the DB is empty" is a production observation and is not verifiable from code; kept as written.

### Base-commit note

Live main has since advanced past 68c3855 (parent) to 7adcab44, but this file is identical at both commits, and `translations.ts` differs between them only in three unrelated English strings (`offlineRetry`, `socIncidentCorrelated`, `forecastAdvisory`) — no memory-related wording changed — so the findings above hold on live main too.

### Second pass (2026-12-05, base main @ 3211453d)

Second pass against live main @ `3211453d` (HEAD from `git ls-remote`; file fetched from `raw.githubusercontent.com/.../main/...`). The first-pass findings above still hold at this HEAD; the body text was corrected where the code contradicts it (see "Fixed in the body"). No Arabic wording was changed (tanwin-then-alef ًا, never اً; `sfStep2` has no "(manifest)").

#### Fixed in the body (wrong statements corrected)

- **Approval gate — auto-curation, not manual approval, is the gate.** The doc said everything enters as `candidate` and nothing goes `active` without the owner's approval. Wrong on all three creation paths: `create_memory_item` calls `_apply_auto_curation` (`apps/api/app/main.py:3945`); chat extraction calls it too (`:3487`); and `POST /api/v1/memory/auto-curate` re-runs it over pending candidates (`:3980`). Auto-curation is on by default — `auto_curate_enabled()` defaults `A30_MEMORY_AUTOCURATE` to `"true"` (`apps/api/app/services/memory_curation.py:32-33`; `render.yaml` sets no override) — and `decide_candidate` (`:74`) promotes a clear, conflict-free, non-sensitive fact at or above the confidence floor (default 0.65, `:36-40`) to `active` immediately. This follows Ali's Dec 2, 2026 directive in the module docstring: "replace the manual approve/reject queue with automatic intelligent filtering". Rule 1, the flow diagram, and Stage 2a were reworded accordingly. Note: `_extract_memory_candidates`' own docstring (`main.py:3374-3383`, "nothing becomes active without his approval") is itself contradicted by the `_apply_auto_curation` call at `:3487` — the docstring is stale, the code governs.
- **Embedding model — `text-embedding-004` is wrong.** `packages/providers/providers/embeddings.py:93`: the Gemini provider default is `gemini-embedding-001` (OpenAI default `text-embedding-3-small`, `:67`); `text-embedding-004` appears nowhere in the repo. Resolves the first-pass open item in part: `render.yaml` sets `MODEL_PROVIDER=gemini` (`:58`) and `GEMINI_API_KEY` (`:60`) but no `EMBEDDING_PROVIDER`/`EMBEDDING_MODEL` — `get_embedding_provider()` (`embeddings.py:176-197`) falls back to `MODEL_PROVIDER`, so the effective model on Render is `gemini-embedding-001` unless `EMBEDDING_MODEL` is set in the Render dashboard (not visible in the repo). Body now says `gemini-embedding-001` (two occurrences).
- **Documents — register does not chunk.** `POST /api/v1/documents` (`main.py:4307`) only inserts metadata with status `pending` and returns; no chunking, no embedding, no queue event. Chunking + pgvector embeddings happen on upload: `POST /api/v1/documents/upload` (`:4764`) calls `process_document_bytes` (`:4825`), which chunks (800 chars / 150 overlap) and inserts into `document_chunks` (`apps/worker/worker/documents.py:238-281, :273-358`). The chunking code lives in the worker package but runs in the API process; no document-processing job was found in `apps/worker/worker/main.py`. Body reworded to the upload path.
- **Teach loop — extraction already exists server-side.** The doc called "the worker deciding 'this is worth remembering'" the missing piece. It exists: the chat reply path calls `_extract_memory_candidates` (`main.py:3806`; def `:3374`), which inserts candidates with source `chat-extraction` at fixed confidence 0.7 (`:3468-3470`). What is genuinely missing is the UI approve affordance: `SubscriberMemoryBrowser.tsx` @ 3211453d has no approve control (columns remain Subject / Type / Content / Status / Confidence, no source column). Body reworded; Stage 2b now names the UI affordance as the missing piece.
- **Stale line citation fixed.** `apps/api/app/main.py:1605-1741` is invite/admin code at 3211453d (invite-code listing), not memory. Body now cites `main.py:3823` (search), `:3870` (create), `:3989` (approve) — unchanged since the first pass.
- **"Memory Center" renamed to "My memory screen" (2 occurrences).** Re-checked `apps/web/src/i18n/translations.ts` @ 3211453d: still no "Memory Center" string and no "teach" string; live names remain `navMemory` "Long-term memory" / "الذاكرة طويلة الأمد" (`:399`) and `subMemoryTitle` "My memory" / "ذاكرتي" (`:247`).
- **RLS claim softened.** Still no `ai_app_user` role in `main.py`, `knowledge.py`, or `migrations/versions/0004_p3_memory_and_knowledge.py` @ 3211453d. Nuance added since the first pass: RLS does exist in the codebase — `refresh_tokens` is "protected by FORCE RLS" (`main.py:1195`) and tenant tables are described as "RLS-scoped" (`:1693`) — but the `ai_app_user` role name is still unverified, so the body now states the verified mechanism (`tenant_id` filters on every memory/knowledge query, e.g. `main.py:3897-3902`) and notes the RLS role as unverified.
- **Seed gate qualified.** Seed items post with confidence 0.8–1.0 (`scripts/seed_persona_memories.py:69`; `seeds/persona_seed.example.json` uses 1.0/0.9), i.e. above the 0.65 auto-curation floor, so with auto-curation on they may go `active` before the owner's one-pass approval; the script's `--approve` flag (`:38, :79-82`) is the explicit gate. Body notes this.
- **Corroboration:** the UI itself tells users the system auto-judges memories — `memorySaveRejected` (`translations.ts:52, :1036`): "Not saved: the system judged it too trivial to keep."

#### Re-verified at 3211453d (kept as written)

- Memory endpoints: `GET /api/v1/memory/search` `:3823`, `POST /api/v1/memory/items` `:3870`, `POST /api/v1/memory/items/{id}/approve` `:3989`; `contains_secret` blocks at create (`:3876`); identical-content duplicate returns the active item, different content sets `conflict_with_id` (`:3904-3916`); insert status is `'candidate'` (`:3913`).
- `knowledge_search` on every plan: `build_execution_plan` (`apps/api/app/services/planner.py`) puts it as step 1 (context check, `:138`) and step 3 (verify, `:160`); the worker registers the handler per tenant (`apps/worker/worker/main.py:173-190`) and falls back to a `knowledge_search` step when a plan has no steps (`:349`).
- Hybrid retrieval: `hybrid_knowledge_search` (`apps/api/app/services/knowledge.py:75`, docstring "Hybrid semantic (vector) + keyword search across documents and active memories") queries both `document_chunks` and `memory_items`; `GET /api/v1/knowledge/search` at `main.py:4877`.
- Seed batch: `scripts/seed_persona_memories.py` posts with `source: "seed-persona-v1"`; `seeds/persona_seed.example.json` exists.
- "His seven rules" confirmed: `AI_PERSONA.md` ("His rules", 7 numbered rules; rule 3 is "important things need his approval"). Decisions U-009, U-012, U-026 confirmed in `AI_DECISIONS.md`.
- Provenance exists server-side (`source` field; `apps/api/app/services/memory_provenance.py`) but no caller of `describe_provenance` was found in `apps/api/app/main.py` or `apps/worker/worker/main.py` — the screen still cannot show it, as the first pass noted.

#### Still open / not verifiable from code

- "It returned 0 matches in production only because the DB is empty" — a production observation, not verifiable from code; kept as written.
- `EMBEDDING_MODEL` override in the Render dashboard (not in the repo) could still change the live embedding model from the `gemini-embedding-001` default.
- The `ai_app_user` RLS role name remains unverified (see above).

### Fourth pass (2026-12-05, base main @ 51f45025)

Structure and terms only. No body text changed; no facts or numbers changed. Checked against `GLOSSARY_AR_EN.md` and `apps/web/src/i18n/translations.ts` @ 51f45025, plus `apps/web/src/i18n/arCopy.test.ts` (tanwin-then-alef ًا, never اً; `sfStep2` has no "(manifest)").

#### Checked — no mechanical fix needed

- Headings: 15 headings, all unique; no duplicates, no contradictory headings.
- Tables: the file contains no markdown tables (no `|` lines), so no broken tables. The flow diagram is ASCII art in a code block, not a table.
- Terms vs glossary / live labels: body "My memory screen" matches `subMemoryTitle` "My memory" / "ذاكرتي" (`translations.ts:1235` en, `:247` ar); `candidate` matches glossary "Candidate (pending review)" بانتظار المراجعة and `memoryCandidatesCount` "بانتظار المراجعة" (`:109`); "approval gate" matches glossary "Gate" البوابة; "Memory Center" no longer appears in the body (only quoted in the first-pass notes as the old wording) and no "Memory Center" string exists in `translations.ts` @ 51f45025.
- Arabic orthography: the only اً in the file is inside the rule statement itself ("never اً", lines 55/83) — intentional, not a violation. No Arabic wording in the body.
- File and glossary verified identical to base HEAD 51f45025.

#### Judgement calls (lead to decide; not changed)

- "Stage 2a" / "Stage 2b" have no "Stage 1" heading — "The flow" is the implicit stage 1. Renaming "The flow" to "Stage 1 — the flow" would align the numbering but is a structural/wording decision; left as is.
- "teach A30" (flow diagram) and "the teach loop" (Stage 2b heading, "What to build next" step 3): still no "teach" string in `translations.ts` @ 51f45025 and no "teach" term in the glossary — the first-pass note stands (proposed label only). The glossary's nearest term is "Remember button" تذكّر; whether "teach" should become a glossary term or be replaced is a lead decision.
- Quote-casing drift in the first/second-pass notes: they quote the nav label as "Long-term memory", but the live English string is "Long-Term Memory" (`translations.ts:1387` @ 51f45025; Arabic "الذاكرة طويلة الأمد" `:399` is as quoted). Historical notes only; body unaffected.
- Do-not-fix items (per lead 2026-12-05 11:38 note): none of P9 vs P9.1, the ten vs 50-domain matrix, the traceability path prefix, root README items 1-7, or endpoint-count drift appear in this file — nothing to leave untouched.

## Source: AI-Platform/docs/POSTHOG_INTEGRATION.md

## Review notes (2026-12-05)

Task 61 (branch `muse/posthog-integration-review`) — clarity pass, docs only. No facts, numbers, or dates in the body above were changed; this section records what was checked live against code and AI_STATE.md, and what is on or off in production. Sources checked live 2026-12-05 (all HTTP 200 from `main`): this doc, `01_Projects/A30_AI_Executive/AI_STATE.md`, `apps/web/src/analytics.ts`, `apps/web/src/main.tsx`, `apps/web/src/App.tsx`, `apps/web/src/api/client.ts`, `apps/api/app/analytics.py`, `apps/api/app/main.py`, `apps/android/app/src/main/java/com/a30/executive/analytics/A30Analytics.kt`, `apps/web/functions/analytics-config.ts`, `apps/web/scripts/posthog-live-smoke.mjs`, `apps/web/scripts/prepare-posthog-sourcemaps.mjs`, `.github/workflows/posthog-live-verification.yml`, and `apps/web/tests/unit/analytics-idle-init.test.ts` (paths under `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`), plus live probes of `https://a30-ai-platform-api.onrender.com/api/v1/analytics/config` (enabled: true) and `/api/v1/readyz` (ready, db ok, no degraded components). The GitHub API was rate-limited during this task, so the cited Actions run outcomes were not re-checked; they are kept as written.

### On in production (per AI_STATE.md, 2026-12-05 update, and live checks)

- Web and API PostHog ingestion: on. Live `/api/v1/analytics/config` returns enabled true with host `https://us.i.posthog.com`; readyz is ready with no degraded components. AI_STATE.md records deployed main `aab4f7b0` on web and API (readyz ready).
- Web SDK init: deferred, not blocking first paint — `main.tsx` schedules `initializePostHog()` after the `load` event via `requestIdleCallback` (timeout 4000 ms; 1500 ms `setTimeout` fallback). Early events queue in the stub and replay (`analytics.ts`, `analytics-idle-init.test.ts`). This is the "PostHog deferral" AI_STATE.md mentions; Lighthouse has not been re-run after it (AI_STATE.md, 2026-12-04 update).
- Config fallback chain as documented: Vite variables, then `/analytics-config` (Pages Function), then `/api/v1/analytics/config` (`analytics.ts`, `analytics-config.ts`). On the current Render deployment the API endpoint is the live path (verified HTTP 200).
- Identify by stable database user ID: on — `App.tsx` calls `identifyUser(currentUser.id)`; `app_screen_viewed` is captured for signed-in navigation; logout calls `resetAnalytics()`.
- Correlation headers: on — web `api/client.ts` attaches `X-POSTHOG-DISTINCT-ID` and `X-POSTHOG-SESSION-ID` to API requests; API `main.py` allows both headers.
- API exception capture: on when configured — `PosthogASGIMiddleware` is added when the client exists (`main.py`), with `enable_exception_autocapture=True` (`analytics.py`); capture failures are swallowed by `capture_event` and do not affect requests.
- Privacy scrubbing in code: on — web `before_send` strips query strings and fragments from URLs and masks all text and element attributes; API `scrub_event` drops `$ip` and exception message text and strips URL query/fragment, with `disable_geoip=True`.

### Off / not in production

- Session replay: off — `disable_session_recording: true` in code; matches the doc and AI_STATE.md guardrails (no model tasks in prod; skills execution stays off in production).
- Console-log capture and performance capture: off per the doc (project settings; not re-verifiable from the code fetched in this task).
- AI issue summaries: off per the doc — consistent with AI_STATE.md guardrails (no model tasks or TTS bursts in prod).
- Session replay and console/network payload capture: not to be enabled without a data-minimisation review (the doc's own rule; unchanged).
- PostHog reverse proxy: not configured (doc; no contrary code found in the files fetched).
- Android on a physical device: not verified — no physical Galaxy A30 (Android 11) acceptance test has been performed (doc); AI_STATE.md still lists the owner's phone check as open. The Release APK is not configured with a production signing key (doc; unchanged).
- Interactive API docs in production: off (`main.py` disables docs/openapi when `APP_ENV=production`) — context only, not a PostHog setting.

### Clarity points found (wording only; body above unchanged — lead to decide)

- "Automatic pageview and interaction capture are provided by the SDK" overstates the web setup: `analytics.ts` sets `autocapture: false` ("no click/text autocapture ... because chat content is on screen"), confirmed by `analytics-idle-init.test.ts`. Pageviews are still captured by default, but click/text interaction autocapture is deliberately off. Suggested wording for the lead: "Automatic pageview capture is provided by the SDK; click/text interaction autocapture is disabled by design."
- "The API emits:" reads as exhaustive but is not: `main.py` also emits `user_password_reset` (line 1522) and `agent_instance_created` (line 2439) through the same `capture_event` helper. The three listed events were verified at lines 736 (`user_registered`, properties: `signup_method` only), 1156 (`user_logged_in`), and 2622 (`task_created`, properties: `initial_status` and `has_dependencies` only).
- Task-completion / failure event properties ("task type, token count, and cost only; coarse failure class") were not re-verified in this task: no `task_completed` / `task_failed` capture call exists in `main.py`; the emitter lives in the worker module, which was not fetched (guessed paths `apps/api/app/worker.py` and `apps/api/app/tasks.py` returned 404, and the repo tree could not be re-listed because the GitHub API was rate-limited). The cited lifecycle test (run 46509386243) remains the evidence on record; kept as written.
- The doc's "Checked: 2026-11-30 UTC" and its Cloudflare Pages references describe the 2026-11-30 verification setup, not the current deployment: the live web is Render (`https://ai-platform-0f4e.onrender.com` per AI_STATE.md), the smoke script still defaults its web URL to `https://a30-ai-executive.pages.dev`, and AI_STATE.md lists pages.dev retirement as not started (no Cloudflare credentials; the owner has the manual steps). The Pages Function `/analytics-config` fallback is therefore historical on the current deployment; the API config endpoint is the live path.

### Open items

- Re-run live ingestion verification against the Render web URL (the workflow/smoke script default is still the Pages URL) once the lead confirms the target. GitHub Actions has been failing since 2026-11-30 per AI_STATE.md (billing block noted in the workflow file itself), and the GitHub API was rate-limited during this task, so the four cited run outcomes could not be re-checked.
- Confirm the task-completion / failure event emitter in the worker module, if the lead wants the API event list extended.
- Project-dashboard privacy settings (IP anonymization, browser exception autocapture, console-log / performance capture, AI summaries) are stated in the doc but are dashboard settings, not code; confirm in the PostHog project if the lead wants them re-verified.
- No Arabic wording in this doc; `arCopy.test.ts` was read first per task rules (tanwin-then-alef orthography; `sfStep2` carries no "(manifest)") — no Arabic decision arose.

### Task 203 (branch `muse/p3-posthog-integration`) — second pass, claims against code / live source

Base: `main` at `3211453d` (2026-12-05). All paths below are under `01_Projects/A30_AI_Executive/Implementation/AI-Platform/` unless stated. Live probes 2026-12-05: `https://a30-ai-platform-api.onrender.com/api/v1/analytics/config` returns `enabled: true`, host `https://us.i.posthog.com` (HTTP 200); `/api/v1/readyz` returns ready, db ok, no degraded components; web `https://ai-platform-0f4e.onrender.com/` returns HTTP 200.

#### Wrong statements fixed in the body above (with source)

- "Loads the official PostHog JavaScript snippet from the project host" — the client loads `array.js` from the PostHog asset host, not the project host: `apps/web/src/analytics.ts` (`ensurePostHogStub`, `queue.init`) builds the script URL from the configured `api_host` by replacing `.i.posthog.com` with `-assets.i.posthog.com` and appending `/static/array.js`.
- "Automatic pageview and interaction capture are provided by the SDK" — interaction autocapture is off: `apps/web/src/analytics.ts:114` sets `autocapture: false` ("no click/text autocapture ... because chat content is on screen"). Pageview capture stays on by default (no `capture_pageview: false`); the body now says so. This resolves the clarity point task 61 raised.
- "The middleware consumes the PostHog correlation headers" — nothing server-side reads them; the API only allows them through CORS: `apps/api/app/main.py:270-271` lists `X-POSTHOG-DISTINCT-ID` and `X-POSTHOG-SESSION-ID` in `allow_headers`. The PostHog ASGI middleware itself is for exception capture (`main.py:254-255`).
- "The API emits:" (read as exhaustive) — `apps/api/app/main.py` also emits `user_password_reset` (line 1522, properties `session_revocation: "refresh_tokens"`) and `agent_instance_created` (line 2439, properties `state: "queued"`) through the same `capture_event` helper. Both added to the list.
- "Runs after relevant changes reach `main` and can also be started manually" — the workflow is manual-only: `.github/workflows/posthog-live-verification.yml` (repo root) has `on: workflow_dispatch` only, with a comment that push runs failed within 3-4 seconds and emailed a failure notice each time.
- Lifecycle-test wording: the test uses the project provisioned at registration, it does not create one — `tests/test_platform.py::test_06_posthog_auth_and_task_lifecycle_events` (line 173) GETs `/api/v1/projects` and uses the provisioned `project_id`.

#### Claims verified (no change needed)

- Config fallback chain: Vite variables, then `/analytics-config` (Pages Function), then `/api/v1/analytics/config` — `apps/web/src/analytics.ts` (`initializePostHog`); live API endpoint verified HTTP 200 above.
- Token-absent behaviour: `initializePostHog` returns without initialising; `DEV` only logs `console.warn("PostHog is not configured...")` — app startup continues without analytics.
- Identify by stable database user ID: `apps/web/src/App.tsx:161` calls `identifyUser(currentUser.id)`; `app_screen_viewed` captured for signed-in navigation (`App.tsx:261`); logout calls `resetAnalytics()` (`App.tsx:353`).
- Correlation headers: web `apps/web/src/api/client.ts:180-184` attaches `X-POSTHOG-DISTINCT-ID` / `X-POSTHOG-SESSION-ID` from `window.posthog`.
- API client once per process, exception autocapture when configured, failures swallowed: `apps/api/app/analytics.py` (module-level `Posthog`, `enable_exception_autocapture=True`, `before_send=scrub_event`, `disable_geoip=True`; `capture_event` try/except); middleware added only when the client exists (`main.py:254-255`).
- `/api/v1/analytics/config` returns only the public key and host: `main.py:431-438` returns `{enabled, project_token, host}`; live response confirmed above.
- Task completion / failure properties — this resolves task 61's open item (emitter not found then): the emitter is the worker, `apps/worker/worker/main.py` (not under `apps/api/app/`). `task_completed` carries `task_type`, `cost_usd` (rounded to 6 dp) and `tokens_used` (lines 558-565); `task_failed` carries `task_type` and `failure_class` `budget_exceeded` (lines 461-465) or `execution_error` plus `attempt_count` (in `_handle_task_failure`, lines 651-655). The doc's "task type, token count, and cost only; coarse failure class" is accurate. Note also a dynamic `task_{aborted_status}` event (e.g. `task_cancelled`) with `task_type` + `completed_steps` (lines 421-426).
- Lifecycle test as cited: `tests/test_platform.py:173` asserts `user_registered`, `user_logged_in`, `task_created` (mocked `app.main.capture_event`) and one `task_completed` (mocked `worker.main.capture_event`) with `task_type: research` and no `title`/`input`/`prompt`/`email` properties. PostHog capture is mocked; live ingestion is covered separately by the smoke workflow.
- Android paragraph as written: `apps/android/app/src/main/java/com/a30/executive/analytics/A30Analytics.kt` — async init on a background thread, config from `API_BASE_URL + "/analytics/config"`, up to 6 fetch attempts with 2 s sleeps, `errorTrackingConfig.autoCapture = true`, `tracingHeaders` set to the API host, identify/reset/capture with pending identify/reset queued until ready.
- Playwright sentence as written: the e2e specs under `apps/web/tests/e2e/` are UI/locale/RTL/responsive (ar-flow, auth-screen, chat layouts, dashboard); no browser-driven signup-to-task journey spec exists.
- Smoke script defaults: `apps/web/scripts/posthog-live-smoke.mjs:5-7` — API config URL defaults to the Render API, web URL still defaults to `https://a30-ai-executive.pages.dev` (task 61's Pages-vs-Render note stands).

#### Still open / not re-verified

- The four cited GitHub Actions runs (46468524151, 46502792151, 46504382624, 46509386243) could not be re-checked: the GitHub API returned rate-limit exceeded during this task, so the source-map, R8-mapping, live-ingestion and lifecycle-test run outcomes are kept as written (same limitation as task 61).
- Privacy dashboard settings (IP anonymization, browser exception autocapture, console-log / performance capture, AI issue summaries) are project settings, not code; not re-verifiable from the repo.
- No Arabic wording in this doc; no Arabic decision arose.

## Source: AI-Platform/docs/POST_V1_PLAN.md

## Review notes (2026-12-05)

- Scope of this review: clarity pass on the post-v1 plan (branch `muse/post-v1-plan-review`). No milestone content was rewritten; facts, numbers and dates stand as written except the two arithmetic fixes below.
- M1 allowlist gap already closed (corrected in place): live `apps/api/app/device_command_policy.py` lists all three kinds (`device.open_app`, `device.notify`, `device.torch`) in COMMAND_ALLOWLIST, and `docs/android-phone-control.md` (updated 2026-12-03) records the server side as "Closed". The plan's parenthetical ("does not list the three kinds") was stale, so M1 now says the gap is already closed and the remaining work is proving it end to end on the owner's device.
- Effort arithmetic corrected in place (source: the milestone effort ranges in this file's own summary table): M1–M4 low sums to 11 days, not 12 (3+3+2+3); total high sums to 96 days, not 94 (5+5+4+6+7+13+13+9+7+10+7+10). M5–M7 (20–33), M8–M11 (19–33) and M12 (6–10) check out.
- Verified live against the repo on 2026-12-05 (file identical at base 68c3855 and current head 7adcab44): `docs/android-phone-control.md` and `docs/CALENDAR_READONLY_SPIKE.md` exist; the 30 JVM tests claim matches `docs/android-phone-control.md` (2026-12-03); the Resend quota (3,000/month, 100/day) matches `ROADMAP.md` (`01_Projects/A30_AI_Executive/ROADMAP.md`); `apps/api/app/skill_foundry_api.py` exists; `docs/PERF_COST.md` exists; the Security Auditor independence, Lab rules and escalation path cited for M7/M10/M12 match `AGENTS_AND_SKILLS.md` (`01_Projects/A30_AI_Executive/AGENTS_AND_SKILLS.md`); the Shizuku "device-specific proof first" rule matches `ROADMAP.md`.
- Not independently verified in this pass (GitHub API rate-limited, so the tree could not be listed, and the paths below were not located by direct fetch): the seven-agent worker catalog names; migration 0025 (skill versions approval reset) and migration 0007 (SOC tables); the pgvector candidate path for tenants above 2000 chunks; DELETE /me account deletion; the "46 tenant-scoped tables" RLS count; the `opentelemetry-api<1.46` pin and fastapi 0.165.x break; the Chrome 83 vh-units note; the Bandit `-ll` / 38-findings note; `WebPolicy.isExternalAuth` (M2) and the `skill_runner` container path. None of these were changed; confirm before relying on them.
- No milestone outcome is described as already done: M1–M12 are all framed as outcomes to reach, and "What v1 already has" is kept as the only done-state section. The one stale premise found was the M1 allowlist gap above, now fixed.
- No Arabic copy in this file; the tanwin-then-alef (ًا) and sfStep2 rules from `apps/web/src/i18n/arCopy.test.ts` (read before this review) do not apply here.
- Numbers-and-dates second pass (2026-12-05, task 164, branch `muse/nums-post-v1`): effort sums recomputed from the summary table and all check out — total 56–96 days (low 3+3+2+3+4+8+8+5+4+6+4+6 = 56; high 5+5+4+6+7+13+13+9+7+10+7+10 = 96); M1–M4 11–20, M5–M7 20–33, M8–M11 19–33, M12 6–10. No sum changed.
- Verified live 2026-12-05 against main at 3211453d: the 30 JVM tests and 15 s polling match `docs/android-phone-control.md` (updated 2026-12-03); the three phone executor kinds (`device.open_app`, `device.notify`, `device.torch`) match `apps/api/app/device_command_policy.py` (COMMAND_ALLOWLIST) and the same doc's review notes citing `SafeCommandExecutor.kt`; the Resend quota (3,000/month, 100/day) matches `ROADMAP.md` line 253, and `ROADMAP.md` itself is dated 2026-12-01, so the "recorded on 2026-12-01" attribution stands; the 25-engine build-out matches `ROADMAP.md`; finish-line item 10 (one live TTS call) matches `FINISH_LINE.md`; "Saturday's handover" is pinned in place to 2026-12-05 (2026-12-05 is a Saturday; the plan was written Friday 2026-12-04).
- Counts that conflict with other docs (listed, not changed): `AI_STATE.md` (update 2026-12-05 ~03:30, at `01_Projects/A30_AI_Executive/AI_STATE.md` — the `Implementation/AI-Platform/docs/AI_STATE.md` path 404s) says "Android: 41 JVM unit tests", while this plan and `docs/android-phone-control.md` say 30 — different scope (whole Android app vs phone-control doc) is the likely explanation, not confirmed; and `docs/android-phone-control.md` itself says "Executed kinds (exactly seven)" in its table while its own 2026-12-05 review notes say exactly three kinds execute on the device (`SafeCommandExecutor.kt`), the other four being server-accepted only. Confirm both before relying on either count.
- Not verified in this pass (left unchanged): AppAuth-Android "~3.2k stars, verified 2026-12-04" (GitHub API rate-limited; public search snapshots are stale and disagree, 1,922–2,287); Coqui TTS discussion #3489; migration 0025 and migration 0007; the "46 tenant-scoped tables" RLS count; the 38 Bandit findings; the 2000-chunk pgvector threshold; the `opentelemetry-api<1.46` / fastapi 0.165.x pin; the Chrome 83 vh-units note; the 503 fail-closed claim; `WebPolicy.isExternalAuth`; the `skill_runner` container path; and the seven specialist-agent catalog names (`AGENTS_AND_SKILLS.md` shows a different roster and a live four-preset catalog — Planner, Researcher, Writer, Reviewer — so the seven names were not confirmed against that doc).

## Source: AI-Platform/docs/PRIVACY_NOTE_AR.md

## Review notes (2026-12-05)
- الجملة «العامل هو الذي يشغّل المسح (`run_retention_sweep_safely`)» تكرّر «عامل الخلفية» الوارد في السطر نفسه وتبدو متكلّفة؛ صياغة مقترحة: «والمسح يشغّله عامل الخلفية». تُركت كما هي بانتظار قرار المالك/القائد.

## Source: AI-Platform/docs/PROBE_wave5_8_2026-12-04.md

## Review notes (2026-12-05)

Typo pass (batch 4, task 82): no spelling or grammar changes were needed in the body; no Arabic strings appear in this file, so no tanwin / sfStep2 wording decision arose (apps/web/src/i18n/arCopy.test.ts read first). One count inconsistency found; the number is left as written for the lead to confirm:

- Counts line says "Gate-only (33 anonymous 401s)", but the Part 1 table has 32 rows answering 401 UNAUTHENTICATED and one row (P32, GET /api/v1/public/status) answering 200 — the same split the "Result: 33 of 33 as expected (32 routes answer 401...)" line states. Source: this file's own Part 1 table and Result line. Lead to confirm whether the counts line should read 32.
- Part 3b says "test-postgres-new-sql 8/8 on a scratch Postgres at head 0037 (lead)" — left as written; no checked source here expands "head 0037", so it was not expanded.

### Numbers second pass (batch 7, task 204; 2026-12-05, numbers and dates only)

Recomputed from this file's own tables; no body numbers changed, meaning unchanged:
- Part 1 table recomputed: 33 rows = 32 answering 401 UNAUTHENTICATED + 1 (P32, GET /api/v1/public/status) answering 200. The Counts line "Gate-only (33 anonymous 401s)" still reads 33; the batch-4 note above already flagged this, and the recompute confirms the 401 count is 32. Left as written for the lead to confirm.
- Counted-live 23 = 16 + 7 recomputed: Part 3 has 16 "PASS live" API rows (S24 P23 P24 W24 W25 W27 W29 P14 P03 P16 P17 P28 P06 P07 S33 P02); Part 3b has 7 "PASS live" browser rows (W31 W32 P31 P30 P29 W17 W22). Sum checks.
- Partial 7 = 3 API (S26, S25, P21) + 4 browser (W23, W26, P32, W33). Unit-only by design 4 (S31, S32, S34, S27). Pending owner session 8 (S13 owner, S16, S17, P25, P26 owner, S30, P27 = B13, S08 owner flip) — matches OWNER_SESSION_CHECKLIST.md on main, which lists the same 8 ops. Part 3b: 12 rows = 7 live + 4 partial + 1 not run (W18).
- B14 numbers consistent: worker interval env default 3600 s = about 60 minutes as stated; a limit of S / 0.9 puts spend at about 90% against warn 80 / critical 90.
- "Already live before this pass, not recounted" lists 13 entries (S04 S05 S06 S07 P10 P13 P15 S08 W28 P11 S10 S29 S28); no total is stated in the file, so no sum to check. OPEN_ITEMS.md item 2 ("7 of 13 Wave-5 ops live-probed PASS: S04 S05 S06 S07 P10 P13 P15") matches the same 7; this file lists 6 more already-live ops — a superset, not a conflict.
- Dates: every dated claim is 2026-12-03 or 2026-12-04, consistent with the 2026-12-04 title. "worker_heartbeat_age_seconds (120 at probe time)" carries its as-of. No undated count, date or percentage was found.
- Live re-check 2026-12-05 (no session, read-only): GET /api/v1/readyz returns status ready, db ok, llm_key_present true, degraded []; worker_heartbeat_age_seconds 281 (was 120 at probe time — a live age, expected drift, not a conflict). GET /api/v1/public/status returns 200 {"frozen":false}, matching the file.
- Open, not verified: P30 "palette lists 19 commands" has no source in this file; GitHub code search was rate-limited (403) on 2026-12-05, so the count could not be checked against code — left as written. P07 is counted in the 23 as live although Part 3 itself says the cancel-reason evidence was "not stated in the report" — a count qualification for the lead. "head 0037" (test-postgres-new-sql 8/8) is still unexpanded; OPEN_ITEMS.md's "prod alembic head 0036_contacts_rls" is a different head (migration), so it is not a conflict.

## Source: AI-Platform/docs/PRODUCTION_DEPLOYMENT_GUIDE.md

## Review notes (2026-12-05)

Task 47 — prod deploy guide review (branch `muse/prod-deploy-guide-review`, base `68c3855`).
Checked `docs/PRODUCTION_DEPLOYMENT_GUIDE.md` against `render.yaml` (read-only),
`infra/containers/docker-compose.prod.yml`, `.env.example`, `apps/api/app/main.py`,
`apps/api/app/envelope.py` and `infra/monitoring/prometheus.yml`, all fetched live
(HTTP 200) from `main`. Body content was not rewritten; mismatches are listed here.

### Mismatches

1. **§3 `PUBLIC_APP_URL` is wrong.** The guide says
   `PUBLIC_APP_URL=https://a30-ai-executive.pages.dev`, but `render.yaml`
   (live, read-only) sets `PUBLIC_APP_URL` to
   `https://ai-platform-0f4e.onrender.com`, and `.env.example` (live) agrees.
   Source: `render.yaml`, `a30-ai-platform-api` envVars; `.env.example:24`.
2. **§2 step 4 health-probe paths are wrong.** The guide says
   `GET https://<domain>/livez` and `GET https://<domain>/readyz`. The API
   defines no root-level `/livez` or `/readyz` routes; the real routes are
   `GET /api/v1/livez` and `GET /api/v1/readyz` (aliases `/api/v1/health/live`
   and `/api/v1/health/ready`). `render.yaml` confirms the readiness path:
   `healthCheckPath: /api/v1/readyz`. Source: `apps/api/app/main.py:440-458`.
   The response shape `{"data": {"status": "alive"}}` itself is correct —
   `ok_response` wraps payloads in `{"data": ...}` (source:
   `apps/api/app/envelope.py:41-49`) — only the paths are wrong.
3. **§2 step 4 `/readyz` example body is incomplete.** The guide shows
   `200 {"data":{"status":"ready"}}`; the real `/api/v1/readyz` also returns
   `db`, `worker_heartbeat_age_seconds`, `llm_key_present` and `degraded`
   fields, and returns 503 when the database is not ready. Source:
   `apps/api/app/main.py:458-495`.
4. **§2 step 1 names the wrong variable.** The guide says to populate explicit
   `ALLOWED_ORIGINS`; no such variable exists. The actual variable is
   `CORS_ALLOWED_ORIGINS` in `render.yaml`, `docker-compose.prod.yml` and
   `.env.example:18`. Source: `render.yaml`, `a30-ai-platform-api` envVars.
5. **Scope gap: the guide covers only the self-hosted Docker Compose path.**
   It never mentions the Render deployment defined in `render.yaml` — the live
   deployment (services `AI-Platform` static web, `a30-ai-platform-api`,
   `a30-ai-platform-redis`, database `a30-ai-platform-db`) — so a reader
   following this guide alone would not reproduce the live deployment. The
   `docker compose -f infra/containers/docker-compose.prod.yml up -d --build`
   command itself is valid for the self-hosted path (file exists live).

### Verified correct (no change)

- §2 step 5 Prometheus scrape: `/api/v1/metrics/prometheus` on `api:8000` —
  matches `apps/api/app/main.py:4698` and `infra/monitoring/prometheus.yml`
  (job `a30_api`, target `api:8000`); the compose service is named `api`.
- §1 secrets list (`APP_SECRET_KEY`, `OAUTH_TOKEN_ENCRYPTION_KEY`,
  `POSTGRES_ADMIN_PASSWORD`, `POSTGRES_APP_PASSWORD`, `REDIS_PASSWORD`,
  `GRAFANA_ADMIN_PASSWORD`) — all present in `.env.example` (live).
- §3 SMTP settings (`SMTP_PORT=587`, `SMTP_STARTTLS=true`,
  `SMTP_USE_SSL=false`) — match `render.yaml` and `.env.example:26-31`.
- Referenced paths all exist live (HTTP 200): `infra/scripts/verify_gvisor.sh`,
  `infra/containers/docker-compose.prod.yml`,
  `infra/monitoring/grafana/dashboards/a30_platform_overview.json`,
  `infra/backup/backup_postgres.sh`, `infra/backup/restore_postgres.sh`
  (takes `<backup_file.dump>` as `$1`, as the guide shows), `.env.example`,
  `docs/P9_VALIDATION_REPORT.md`.
- `TLS_CERT_DIR` is defined in `.env.example:46`; the backup script writes to
  `/backups/postgres` by default, as the guide shows.

Task 205 — second pass, claims against code/live source (branch
`muse/p3-production-deployment-guide`, base `3211453d`). Re-verified all 5
task-47 mismatches against current main and fixed them in the body:

1. **§3 `PUBLIC_APP_URL` fixed** to `https://ai-platform-0f4e.onrender.com`.
   Source: `render.yaml:66-67` (`a30-ai-platform-api` envVars);
   `.env.example:24` agrees. Live check: the web returns HTTP 200 at that URL.
2. **§2 step 4 probe paths fixed** to `/api/v1/livez` and `/api/v1/readyz`
   (aliases `/api/v1/health/live`, `/api/v1/health/ready`). Source:
   `apps/api/app/main.py:440-441,458-459`; `render.yaml:47`
   (`healthCheckPath: /api/v1/readyz`). Live check:
   `https://a30-ai-platform-api.onrender.com/livez` and `/readyz` return 404;
   `/api/v1/livez` and `/api/v1/readyz` return 200.
3. **§2 step 4 `/readyz` example completed** with `db`,
   `worker_heartbeat_age_seconds`, `llm_key_present`, `degraded`, and the
   503-when-the-database-is-down behaviour. Source:
   `apps/api/app/main.py:458-459,484-495`. Live check:
   `{"data":{"status":"ready","db":"ok","worker_heartbeat_age_seconds":265,"llm_key_present":true,"degraded":[]}}`.
4. **§2 step 1 variable fixed** to `CORS_ALLOWED_ORIGINS`. Source:
   `render.yaml:62-63`, `infra/containers/docker-compose.prod.yml:21,113`,
   `.env.example:18`; no `ALLOWED_ORIGINS` variable exists in any checked
   source. The no-`*` advice is guide guidance, not code-enforced
   (`apps/api/app/main.py:258-259` passes `settings.cors_origins_list` through).
5. **Scope gap closed**: new §4 names the live Render deployment. Source:
   `render.yaml` (services `AI-Platform`, `a30-ai-platform-api`,
   `a30-ai-platform-redis`, `a30-ai-platform-db`).

Also verified in this pass (no change):

- §3 reset claims — 30-minute single-use tokens
  (`apps/api/app/main.py:1441`; `apps/api/app/email.py:54`: "within 30 minutes.
  It can only be used once"); generic 202 response that does not disclose
  registration (`main.py:1413`); 503 while delivery is unconfigured
  (`main.py:1422-1423`); delivery via FastAPI `BackgroundTasks`
  (`main.py:1452`); SMTP defaults (`apps/api/app/email.py`: port 587,
  `SMTP_USE_SSL` false, `SMTP_STARTTLS` true).
- §2 step 5 metrics — `/api/v1/metrics/prometheus` on `api:8000`
  (`main.py:4698`; `infra/monitoring/prometheus.yml`, job `a30_api`).
- §1 secrets list and `TLS_CERT_DIR` — all present in `.env.example` (live).
- All referenced paths return HTTP 200 from `main` at this base:
  `infra/scripts/verify_gvisor.sh`,
  `infra/containers/docker-compose.prod.yml`,
  `infra/monitoring/grafana/dashboards/a30_platform_overview.json`,
  `infra/backup/backup_postgres.sh`, `infra/backup/restore_postgres.sh`
  (takes `<backup_file.dump>` as `$1`), `docs/P9_VALIDATION_REPORT.md`.
- No live UI string was removed or altered.

## Source: AI-Platform/docs/PROJECT_STATUS.md

## Review notes (2026-12-05)

Currency check against `01_Projects/A30_AI_Executive/AI_STATE.md` (update block 2026-12-05 ~03:30 +03, live at base `68c3855`) and live probes 2026-12-05 ~10:41 +03 (web `https://ai-platform-0f4e.onrender.com` HTTP 200; API `/api/v1/readyz` ready, db ok, no degraded components).

- No stale lines found. Verified current: live build `aab4f7b0` on web and API; rollback point `6100afc2`; smoke run 21 of 21 steps (AI_STATE.md run 47453532787); last gate on `aab4f7b0` (tsc clean, vitest 571 of 571, pytest passing in two halves, web build OK, OpenAPI contract check clean); held items (`DELETE /me`, cold-start boot patch, `wave7` RLS rework); Android changes CI-green with no device run; memory pagination and immutable-cache headers not yet emulator-checked.
- No typos found. No Arabic wording in this file, so the `arCopy.test.ts` guards (tanwin-then-alef `ًا`, `sfStep2` without "(manifest)") do not apply.
- Unverified figure, left as written: "about 1,820 tests" for pytest. AI_STATE.md's 2026-12-05 ~03:30 block confirms pytest passes in two halves but gives no count; its 2026-12-04 block counted 791 + 798. Lead to confirm the count at the next gate.
- Smoke-run build attribution: AI_STATE.md confirms 21 of 21 steps (run 47453532787) but does not name the build; "on build `6100afc2`" is not contradicted, left as written.
- Watch item: the "live build `aab4f7b0`" line is current at base `68c3855` (commits after `aab4f7b0` up to the base are docs-only per AI_STATE.md), but main has since advanced to `7adcab44` (batch-3 merge). If that merge triggers a redeploy, the live-build line needs re-checking. This file is byte-identical at `68c3855` and at `7adcab44`.
- Second pass, numbers and dates only (2026-12-05 ~11:27 +03, base main `3211453d`, "MUSE_TASKS: batch 7 (179-228)", 2026-12-05 11:16:22 +03). Sources: `AI_STATE.md` (live main), `BACKLOG_PROCESS.md` (live main), `MUSE_TASKS.md` (live main), live probes below. No percentages in this file.
- Recomputed sums: backlog lanes (`BACKLOG_PROCESS.md`) B001–B030 = 30, B031–B050 = 20, B051–B070 = 20, B071–B090 = 20, B091–B110 = 20, total 110 — "100+ concrete tasks" holds. "At 25 the lead freezes, reviews, fixes and publishes" confirms inspection batches of 25.
- Conflict, left as written: "about 1,820 tests" (pytest) vs `AI_STATE.md` 2026-12-04 block 791 + 798 = 1,589 (1 skipped); gap 231. The current 2026-12-05 ~03:30 gate block gives no pytest count. Lead to confirm at the next gate. (Prior note flagged it unverified; this pass recomputes the sum.)
- Confirmed: vitest "571 of 571" (`AI_STATE.md` current gate block, 2026-12-05 ~03:30: "vitest 571"; the 2026-12-04 block's 381 is superseded). Rollback point `6100afc2` confirmed by the same block. Smoke "21 of 21 steps", run 47453532787, confirmed as stated by `AI_STATE.md`, but the prose enumeration does not recompute to 21 (26 named items if "five main screens" counts as five steps, 22 if it counts as one step) — carried from `AI_STATE.md`'s stated total, not independently recomputed.
- Unverified from checked sources, left as written: "publish in batches of 50" and "reported hourly" do not appear in `BACKLOG_PROCESS.md` (checked live 2026-12-05). `MUSE_TASKS.md` does show review batches of 50 tasks (batches 4, 6, 7), but that is review batching, not backlog publishing.
- Watch item, updated: "live build `aab4f7b0`" is still named as deployed in `AI_STATE.md` (2026-12-05 ~03:30 block), and live probes this pass (~11:27 +03) show API `/api/v1/readyz` ready, db ok, no degraded components, web HTTP 200 — but neither endpoint returns a build/commit hash (readyz has no version field; the web homepage HTML contains no `aab4f7b0`), so the hash itself cannot be re-verified from the live endpoints. Also `AI_STATE.md`'s supporting clause ("Later commits on main (`17a215fe`, `df51dc02`) are docs, smoke scripts and tests only") is now stale: main `3211453d` includes code commits after `aab4f7b0` (e.g. `0ba8e40e` perf/ux, `15390858`, `860c424c`, `5d0e6d71`, `c77c871a`, `d9abaf10`). Whether a redeploy happened is unknown (deploys are manual via the Render API). Prior note's "main has since advanced to `7adcab44`" is now `3211453d`.
- Not checked against code in this pass, left as written: "`/me` cached for 30 seconds", "10 to 45 seconds" cold start. "L1 to L5" is five levels by the range itself. "At most one smoke message per run" is consistent with `AI_STATE.md`'s smoke run listing one chat message.
- "Last updated: 2026-12-05" is today. No other dates in this file carry a count or percentage needing a source.

## Source: AI-Platform/docs/QUICKSTART_AR.md

## Review notes (2026-12-05)

- القسم 2، بطاقة "ابدأ من هون": النص يقول إن الخطوة "تُعلَّم "تمت"" عند إنجازها، لكن لا توجد سلسلة "تمت" في ملف الترجمة الحي (`apps/web/src/i18n/translations.ts` على main)؛ إظهار الإنجاز يتم عبر `w8OnbProgress` ("خلّصت {done} من {total}") و`w8OnbComplete` ("خلصت الخطوات الأربعة."). لم أغيّر الجملة؛ يلزم تأكيد من المسؤول عمّا يظهر فعليًا في الواجهة لكل خطوة منجزة (علامة صح؟ نص؟).
- الفقرة الأخيرة: عبارة "ولا لوحات المشترك الكاملة" غير واضحة المقصود؛ لم أغيّرها، ويلزم توضيح من المسؤول.

## Source: AI-Platform/docs/RENDER_HEADERS_STEP.md

## Review notes (2026-12-05)

- The headers list now matches `render.yaml` exactly: five headers, including `Content-Security-Policy-Report-Only`. The other four headers were already identical to `render.yaml`.
- The Report-Only value was verified directive by directive against `apps/web/src/csp.ts` (`buildReportOnlyCsp`, with apiOrigin `https://a30-ai-platform-api.onrender.com`); every directive matches.
- Live `curl -sI https://ai-platform-0f4e.onrender.com/` on 2026-12-05 shows the four enforced headers with the exact values from `render.yaml`; Report-Only is absent, and HSTS plus `x-content-type-options: nosniff` are also present.
- The Render dashboard tab and section names in step 2 could not be verified without a Render login; they are unchanged.

## Source: AI-Platform/docs/RLS_EMAIL_LOGIN_CODES_FINDING.md

## Review notes (2026-12-05)

- Reviewer: Muse, task 77 (batch 4), branch `muse/rls-audit-doc-review`. Docs only;
  finding unchanged; this doc stays unmerged.
- Verified live (HTTP 200 via raw.githubusercontent.com, main as fetched 2026-12-05):
  this file, and `apps/api/render_entrypoint.py`, which confirms the two-URL split
  the finding rests on — `alembic upgrade head` runs with MIGRATION_DATABASE_URL (the
  owner URL), then DATABASE_URL is rebuilt with the `ai_app_user` role for the API and
  the worker. The owner role name (`a30_app`) and BYPASSRLS were not visible in that
  file and were not re-verified; kept as written.
- Branch check (`git ls-remote --heads`, 2026-12-05): `wave7-rls-email-login-codes` is
  no longer listed in remote heads, and commit 78e1c0cd could not be resolved from the
  remote. This does not contradict the finding — the rehearsal record is dated
  2026-12-04 and branches are routinely deleted after review; the finding is kept as
  written. The migration-number chain it cites is partly verifiable live:
  `0036_contacts_rls` and `0037_agent_registry_m7` both exist on main; no 0038
  migration exists on main (expected — never merged).
- No Arabic strings in this doc; the tanwin-then-alef and sfStep2 rules were
  checked and do not apply.
- Not re-verified (no rehearsal run, no DB access — the lead verifies): the 401/200
  rehearsal results, the credential-sweep 0-rows observation, and the `rolbypassrls`
  check. Kept as written.
- Open item: the "What a working fix needs" rehearsal checklist is still the merge
  gate; if the branch was deleted, the fix must be rebuilt from this note before any
  retry.
- Second pass (task 206, batch 7, branch `muse/p3-rls-email-login-codes-finding`):
  re-read `apps/api/render_entrypoint.py` live from main (124 lines, fetched
  2026-12-05): `alembic upgrade head` runs with MIGRATION_DATABASE_URL (the
  owner URL) at lines 62-69, then DATABASE_URL is rebuilt with the `ai_app_user`
  netloc (lines 51-60) and the API and worker run with that URL — this
  corroborates the "Why it breaks sign-in" role split. The owner role name
  (`a30_app`) and BYPASSRLS still do not appear in that file; still unverified
  in code, kept as written. `db_session()` itself was not located in this pass;
  the verification is at entrypoint level only.
- Branch check (`git ls-remote --heads`, 2026-12-05): `wave7-rls-email-login-codes`
  is still absent; related branch `wave7-rls-audit-0036` still exists
  (9993fba8). No contradiction with the dated rehearsal record.
- Migration-number chain not re-verified in this pass (GitHub API rate-limited;
  migrations tree path not resolved); batch-4 check stands: 0036/0037 exist on
  main, no 0038. Rehearsal results, credential-sweep 0-rows observation, and
  the `rolbypassrls` check remain not re-verified (no DB access, no rehearsal
  run); kept as written.
- Correction: the branch is now confirmed deleted (two checks: batch 4 and this
  pass), so the open item above is no longer conditional — any retry of the fix
  must be rebuilt from this note.

## Source: AI-Platform/docs/ROLLBACK_REHEARSAL.md

## Review notes (2026-12-05)

- Checked live at base commit 68c3855: `OPERATIONS_RUNBOOK.md` §3 exists ("Roll back to a previous deploy") and matches steps 2-5 and 7; §1 confirms `/api/v1/readyz` expects HTTP 200 with a ready status and that the first request can take up to a minute on the free plan. Live `/api/v1/readyz` returned HTTP 200 on 2026-12-05.
- `AI_STATE.md` verified live at `01_Projects/A30_AI_Executive/AI_STATE.md` (HTTP 200 at 68c3855); no `AI_STATE.md` exists under `Implementation/AI-Platform/` or `Implementation/AI-Platform/docs/` (both HTTP 404) — step 8 now names the repo-relative path.
- "Owner health card": the term does not appear verbatim in the runbook; step 1 now points to runbook §1 step 3 (owner-session snapshot, `GET /api/v1/admin/health`) and §2.1 (the health page shows the deployed version).
- Qa account: the concept is attested in `AI_STATE.md` ("probed on the deployed build with a qa account"); the account/credentials themselves were not checked — private values live in the owner's password manager per the runbook intro, out of scope for this review.
- No Arabic in this file; `apps/web/src/i18n/arCopy.test.ts` was read first per protocol (tanwin-then-alef ًا, never اً; sfStep2 has no "(manifest)") — no Arabic wording decision arose.
- Steps and results unchanged; all facts, numbers and dates left as written. The file is identical at `main` and at 68c3855 (diff checked 2026-12-05).
- Second pass (2026-12-05, base 3211453d): all claims re-checked; file identical at `main` and at 3211453d. Live `/api/v1/readyz` re-checked 2026-12-05: HTTP 200, `{"status":"ready","db":"ok","degraded":[]}`.
- Correction to the first-pass note above: "owner health card" IS attested in the repo — `AI_STATE.md` line 35 ("Before that the owner health card showed `cc018d99`") and line 40 ("/admin/health card loads"); only the runbook lacks the verbatim term. Steps 1 and 5 wording stands. Runbook §2.1 also calls it "the health page" ("compare the deployed version on the health page with the merge commit").
- `AI_STATE.md` line 5 attests the rollback-point concept ("Rollback point `6100afc2`"); line 20 attests the qa account ("probed on the deployed build with a qa account or real browser"); line 7 attests the chat flow (login, chat message) as live-probed. Step 6 stands.
- Runbook §3 step 5 re-verified verbatim (migration caution: fix forward or restore from backup); step 8 path re-verified (`AI_STATE.md` HTTP 200 at `01_Projects/A30_AI_Executive/AI_STATE.md`, HTTP 404 under `Implementation/AI-Platform/`).
- No wrong statements found; no body text changed in this pass — review notes only.
- Fourth pass (2026-12-05, base 51f45025, structure and terms only): one H1 and one H2 ("Review notes (2026-12-05)") — no duplicate or contradictory headings; no tables in the file, so no broken cell counts; no Arabic UI terms, so no glossary mismatches (terms used — "owner health card", "qa account", "health card" — are attested in `AI_STATE.md` lines 35/40/20 and in the glossary "Smoke test" row, not verbatim glossary entries). No mechanical fix needed; no body text changed.
- Judgement call, left as written (numbers/facts not changed): glossary "Cold start" says "up to 45 s" while step 4 / runbook §1 say the first request "can take up to a minute" — the runbook figure covers the whole first request including the cold start, so the two are not strictly contradictory; harmonising them would change a number and is a lead decision.

## Source: AI-Platform/docs/RUNBOOK_QUICKSTART.md

## Review notes (2026-12-05)

Clarity pass and link check of this file only (task 46, branch `muse/runbook-quickstart-review`). No facts, numbers or dates changed. Arabic copy rules checked against `apps/web/src/i18n/arCopy.test.ts` (tanwin-then-alef ًا, never اً; `sfStep2` has no "(manifest)"): this file contains no Arabic wording, so no Arabic change was needed.

Changes made in this review:
- `AI_STATE.md` path corrected in two places (Live probe step 3, Android): the file lives at `01_Projects/A30_AI_Executive/AI_STATE.md`, i.e. `../../AI_STATE.md` from `AI-Platform/` — a bare `AI_STATE.md` under `AI-Platform/` returns 404 live. Source: live raw.githubusercontent.com check, 2026-12-05.

Link check (all fetched live from raw.githubusercontent.com, 2026-12-05, HTTP 200 unless noted):
- `docs/OPERATOR_RUNBOOK.md`, `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`, `docs/DISASTER_RECOVERY.md`, `docs/MATRIX_wave34.md` — exist.
- `scripts/pre_push_gate.sh`, `scripts/render_deploy.py`, `scripts/postdeploy_smoke.py`, `scripts/run_tests_isolated.sh`, `scripts/run_unit_sharded.sh`, `scripts/migration_dryrun_check.py`, `scripts/openapi_contract_check.py`, `scripts/rls_probe.py`, `infra/containers/docker-compose.yml`, `.env.example`, `migrations/alembic.ini` — exist.
- `.github/workflows/a30-source-validation.yml` — exists at the repo root, not under `AI-Platform/`; the file only names it, so no change.
- `AI_STATE.md` — 404 under `AI-Platform/` and under `AI-Platform/docs/`; exists at `01_Projects/A30_AI_Executive/AI_STATE.md` (fixed above).

Claims checked against code or a live source:
- Gate steps: `scripts/pre_push_gate.sh` runs `npx tsc --noEmit` and `npx vitest run` in `apps/web`, then `pytest -q` on even/odd halves of `tests/unit/test_*.py` with `-p no:cacheprovider`, and prints `GATE_OK` — matches this file.
- PR-only workflow: `.github/workflows/a30-source-validation.yml` triggers on `workflow_dispatch` and `pull_request` to `main` only (no push trigger) — matches "never runs on direct pushes to `main`".
- Deploy script: `scripts/render_deploy.py` is dry-run by default, `--go` sends, `--service` is required and must start with `srv-` — matches this file.
- Live endpoints, checked 2026-12-05 (Render free plan, first request slow as the file says): web `https://ai-platform-0f4e.onrender.com/` 200, `GET /api/v1/livez` 200, `GET /api/v1/readyz` 200, `GET /api/v1/public/status` 200.
- Android: `AI_STATE.md` confirms Firebase Robo run 4, Pixel 5 API 30, 2026-12-03 — matches this file.

Open items (not changed; left for the lead):
- "Render's old Postgres is suspended 2026-12-24" — no mention of Neon or that date was found in `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`; left as written, needs a checked source to confirm or correct.
- "It ran green on a throwaway PR on 2026-12-04" (workflow) and "debug APK is `A30-debug-2.1.0.apk`" — not verifiable from the fetched files; left as written.
- Base commit: task base was 68c3855, but the file was fetched from live `main`, which memory now records as advanced past 68c3855 (7adcab44, batch-3 first-8 merge) — the lead should rebase this patch against current `main` before applying.

## Source: AI-Platform/docs/SANDBOX_AND_OAUTH.md

## Review notes (2026-12-05)

- **فحص الروابط:** لا توجد روابط في هذا الملف (لا URLs ولا إحالات إلى ملفات ‎.md أخرى)، فلا شيء يحتاج تحققًا. اقتراح لم يُطبَّق: إضافة إحالة إلى `docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md` لمسار النشر من Testing إلى Production.
- **أعلام الحاوية مُتحقَّق منها:** كل الأعلام في القسم 1 تطابق `build_gvisor_command` في `apps/worker/worker/skill_sandbox.py` حرفيًا (`--network=none`، `--read-only`، `--cap-drop=ALL`، `--security-opt=no-new-privileges`، `--user=65534:65534`، `--memory=128m`، `--cpus=0.5`، `--pids-limit=32`)؛ والمهلة القصوى 120 ثانية تطابق `validate_skill_manifest` (‏timeout بين 1 و120 ثانية) وسقوف التدقيق في `apps/worker/worker/sandbox_limits_audit.py`.
- **وساطة الأدوات مُتحقَّق منها:** كل استدعاء أداة يمر عبر `ProductionToolGateway` في `packages/providers/providers/tool_gateway.py` مع معرّف المستأجر وقائمة الأدوات المسموحة ومستوى الاستقلالية؛ والمحوّل المجاني يرفض أي أداة غير موسومة `side_effect=False` (بما فيها الأدوات غير المعروفة) — انظر `tests/unit/test_skill_free_adapter_read_only.py`.
- **قيد المهلة (timeout) مُتحقَّق منه:** المحوّل المجاني يشغّل المهارة على خيط daemon في `execute_skill` (`threading.Thread(..., daemon=True)`)؛ عند انتهاء المهلة يرى المتصل نتيجة timeout بينما يستمر الخيط بالعمل — كما يقول قسم «Known limitations» تمامًا.
- **متغيرات OAuth مُتحقَّق منها:** يُقرأ `OAUTH_TOKEN_ENCRYPTION_KEY` في `apps/api/app/services/crypto_vault.py`؛ تفصيل: القيمة عبارة مرور يُشتق منها مفتاح Fernet عبر PBKDF2-HMAC-SHA256 (‏100,000 تكرار)، مع تراجع إلى `APP_SECRET_KEY` ثم `settings.secret_key` — وليست مفتاح Fernet خامًا بحد ذاتها. وتُقرأ `GOOGLE_OAUTH_CLIENT_ID` / `GOOGLE_OAUTH_CLIENT_SECRET` ونظيرتاها لـ Microsoft على الخادم فقط في `apps/api/app/main.py` (نمط `{PROVIDER}_OAUTH_CLIENT_ID/SECRET` في connect/callback). وPKCE S256 وقائمة Redirect URIs المسموحة والتحقق من الـ scopes مُتحقَّق منها في `packages/providers/providers/oauth.py` و`apps/api/app/main.py`.
- **تصحيح إملائي في هذه الرقعة:** كلمتا «افتراضيًا» و«حصرًا» صُححتا إلى التنوين قبل الألف (ًا) حسب `apps/web/src/i18n/arCopy.test.ts` (كانتا مكتوبتين بالألف ثم التنوين). لم تتغير أي حقائق أو أرقام أو تواريخ.
- **مهمة 344 — مسار الحاوية وُصف كما هو اليوم:** أُعيدت كتابة القسم 1 في هذه الرقعة من الكود عند `39aaf91` (`apps/worker/worker/skill_sandbox.py`، `execute_skill` و`detect_isolation_backend` و`build_gvisor_command`؛ و`apps/skill_runner/main.py`؛ و`render.yaml`): مسار الحاوية المعزولة غير مبني (not built)، والأعلام المذكورة هي التصميم المستهدف لا التنفيذ الحالي، والمسار الوحيد العامل هو المحوّل المجاني الاختياري `gateway_mediated`. بهذا يُحسم البند المفتوح السابق (كان يسأل هل يُذكر الفارق عن الواقع الحالي في القسم 1) — نعم، صار مذكورًا في القسم 1 نفسه.
- **فُحص وحُسم بلا إجراء:** يذكر `docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md` أن `https://a30-ai-platform-api.onrender.com/api/v1/auth/google/callback` من الـ redirect URIs المسجلة، وهو غائب عن القيمة الافتراضية لـ `OAUTH_ALLOWED_REDIRECT_URIS` في `packages/providers/providers/oauth.py`؛ السبب أن تدفق «Sign in with Google» يستخدم متغيره الخاص `GOOGLE_SIGNIN_REDIRECT_URI` (‏`apps/api/app/services/google_signin.py`) لا قائمة التكاملات المسموحة — فلا تعارض.

## Source: AI-Platform/docs/SECURITY_SOC_ARCHITECTURE.md

## Review notes (2026-12-05)

- المرجع المصحح: مسار ملف حاوية `skill_runner` هو `infra/containers/Dockerfile.skill_runner` (متحقق حيًا: HTTP 200)، وليس `Dockerfile.skill_runner` وحده — لم يُعثر على الملف في جذر المشروع ولا في `apps/skill_runner/`.
- إملاء التنوين: لا تصحيح لازم في هذه النسخة — `فعليًا` و`تلقائيًا` مكتوبتان أصلًا بتنوين-ثم-ألف (ًا)؛ مسح التنوين الذي أجراه القائد طبّق القاعدة نفسها، وهذا سبب تعارض رقعة المراجعة الأولى (batch 4، task 58) وإعادة العمل هنا.
- متحقق حيًا من `migrations/versions/0007_p8_defensive_soc.py`: جداول SOC الخمسة هي `authorized_assets` و`security_events` و`detection_rules` و`security_incidents` و`incident_responses`؛ و`authorization_proof` و`authorized_until` موجودان؛ و`evidence_event_ids` و`timeline_json` موجودان؛ وقيد `action_type` يشمل `revoke_sessions` و`disable_account` و`isolate_device` و`rotate_secret`؛ وكل جدول محمي بـ `FORCE ROW LEVEL SECURITY` وممنوح لدور `ai_app_user`.
- متحقق حيًا من `apps/worker/worker/soc_agent.py`: عند انتهاء التفويض يُضبط الأصل `status = 'expired'` ويُرفع خطأ «monitoring stopped automatically»؛ والأحداث تُصنف MITRE (`mitre_tactic`/`mitre_technique`)؛ وخطة الاستجابة تبدأ بـ `preserve_evidence` ثم `revoke_sessions` و`rotate_secret` بشرط الموافقة.
- متحقق حيًا من `apps/skill_runner/main.py` و`apps/worker/worker/skill_sandbox.py` و`infra/containers/Dockerfile.skill_runner`: المستخدم `65534:65534` في ملف الحاوية وفي أمر gVisor (`--user=65534:65534`)؛ و`--read-only` في أمر gVisor؛ ولا أسرار لقاعدة البيانات أو Redis أو LLM في خدمة `skill_runner` (رمزها الخاص `SKILL_RUNNER_TOKEN` فقط)؛ وغياب وقت التشغيل المعزول يعطي `HTTP 503` / `SkillSandboxUnavailableError` (التعيين إلى 503 في `apps/skill_runner/main.py`).
- ملاحظة للمالك (لم يُغيَّر نص التصميم): جملة gVisor/Firecracker في القسم 1 أدق مما في الكود؛ ففي `skill_sandbox.py` يرفض `execute_skill` التنفيذ في `staging`/`production` حتى مع وجود gVisor («A real isolated execution adapter must be implemented before production enablement»)، والتنفيذ الممكن الوحيد هناك هو المحول الأضعف `gateway_mediated` بعد إقرار صريح (`SKILL_EXEC_ACK_WEAKER_ISOLATION=1`). يُترك القرار للمالك.
- ملاحظة للمالك (لم يُغيَّر نص التصميم): فعل «تُطبع الأحداث» في القسم 2 غير واضح (المقصود غالبًا تُسجَّل/تُتبَّع)؛ لم يُصحح لأن القصد غير مؤكد.
- لم يُتحقق تنفيذيًا: أن بوابة الموافقات تُفرض فعلًا قبل تنفيذ كل إجراء مؤثر — مخطط قاعدة البيانات يدعمها (`incident_responses.approval_id` يشير إلى `approval_requests`، وخطة الوكيل تضع `requires_approval: true`)، لكن `soc_agent.py` لا يحتوي دالة تنفيذ إجراءات؛ ولم يُعثر على `disable_account` و`isolate_device` في خطة الوكيل المدمجة (موجودان في قيد قاعدة البيانات فقط).
- لم يُتحقق من ملف نشر يضبط `read_only: true` لحاوية `skill_runner`؛ لم يُعثر على `docker-compose` في المسارات المفحوصة ولا على خدمة `skill_runner` في `render.yaml` (فيه `Dockerfile.api` فقط)؛ و`--read-only` متحقق في أمر gVisor في `skill_sandbox.py`.
- لم تُمس الأرقام والتواريخ والحقائق الأخرى كما هي مكتوبة؛ لا تغييرات تصميمية.

## Source: AI-Platform/docs/SUPPORT_CONTACT_SETUP.md

## Review notes (2026-12-05)

Second pass, claims checked against code on main (2026-12-05). One wrong statement fixed
above: no version is shown on any health page — `GET /api/v1/readyz` returns status/db
only, with no version field (`apps/api/app/main.py`, `health_ready` / `_readiness_check`),
and the web app shows no version display either — so the old "(the version on the health
page)" check was replaced with verifiable checks.

- Endpoint serves env vars to any signed-in user; anonymous callers get 401:
  `apps/api/app/support_api.py`, `register_support_contact()` / `support_contact()`
  (reads `SUPPORT_EMAIL` / `SUPPORT_WHATSAPP` via `os.environ.get(...) or None`, guarded
  by `get_current_context`); pinned by `tests/unit/test_support_contact_p17.py`
  (`test_unauthenticated_is_401`, `test_owner_gets_env_values`,
  `test_unset_env_returns_nulls`).
- Any signed-in user includes a tenant member, not only the owner:
  `tests/security/test_support_contact_authz_b7.py`
  (`test_member_session_gets_200_with_only_the_two_fields`; Ali decision 2026-12-05).
- Unset variable comes back as `null` and the web app hides that row:
  `apps/web/src/screens/GuideScreens.tsx`, `SupportScreen()` (fetches `/support-contact`,
  renders `mailto:` / `https://wa.me/` links only for set values, shows the
  "unavailable" message when both are unset).
- Privacy page points users to the in-app screen and lists no contact:
  `apps/web/public/privacy.html` (points users to the in-app «المساعدة والدعم» screen).
- The variables are dashboard-only: `render.yaml` declares no `SUPPORT_EMAIL` /
  `SUPPORT_WHATSAPP` keys (API service, `plan: free`, `healthCheckPath: /api/v1/readyz`),
  and they are absent from `.env.example` too.
- No real personal data in this file: the only values are the labelled example shapes
  `support@YOUR_DOMAIN` and `+15551234567`.
- Open drift (not changed here — different file): `openapi.yaml` still summarises
  `GET /api/v1/support-contact` as "owner session only", though the code serves any
  signed-in user; flagged for the lead.

## Source: AI-Platform/docs/TRACEABILITY_MATRIX.md

## Review notes (2026-12-05)

مراجعة التتبع (المهمة 70، الفرع `muse/traceability-review`): تم التحقق مباشرة من كل مسار ملف مذكور في عمود المسار عبر `raw.githubusercontent.com` بتاريخ 2026-12-05 (HTTP 200 = موجود، 404 = غير موجود)؛ والمجلدات عبر صفحات `github.com/tree` لأن واجهة برمجة تطبيقات GitHub كانت محدودة المعدل (403). الصفوف التالية تشير إلى ملفات لم تعد موجودة:

- 01 Executive Core — `apps/api/app/services/executive.py`
- 06 Research Agent — `apps/worker/worker/agents/research.py`
- 07 Coding Agent — `apps/worker/worker/agents/coding.py`
- 08 Browser Agent — `apps/worker/worker/agents/browser.py`
- 10 Vision/OCR — `apps/worker/worker/services/ocr.py`
- 12 Communication Agent — `apps/worker/worker/agents/comms.py`
- 16 Skill Builder — `apps/worker/worker/skills/sandbox.py`
- 19 Tool Gateway — `packages/providers/providers/tools.py`
- 22 Scheduler — `apps/worker/worker/scheduler.py`
- 30 Desktop Connector — `apps/desktop/`
- 39 Defensive SOC Agent — `apps/worker/worker/agents/soc.py`

المجموع: 11 مسارًا من أصل 50 مجالًا تشير إلى ملفات غير موجودة. جميع مسارات الملفات الأخرى في الجدول موجودة، ومنها `packages/domain/domain/intent.py` و`apps/api/app/services/planner.py` و`apps/api/app/main.py` و`apps/worker/worker/main.py` و`packages/policies/policies/__init__.py` و`packages/providers/providers/router.py` و`apps/android/` و`packages/providers/` و`apps/web/src/` و`infra/containers/`. الإدخالات التي ليست مسارات ملفات (جداول قاعدة بيانات مثل `agent_definitions`، ونقاط نهاية مثل `/health/live`) لم يتم التحقق منها لأنها ليست ملفات. لم يُغيَّر أي رقم أو حالة في الجدول أعلاه؛ هذه الملاحظة إضافة فقط.

الممر الثاني للروابط والمسارات (المهمة 209، الفرع `muse/p3-traceability-matrix`، بتاريخ 2026-12-05): أُعيد التحقق مباشرة من كل مسار ملف ومجلد في الجدول عبر `raw.githubusercontent.com` وصفحات `github.com/tree` على `main`؛ النتيجة مطابقة تمامًا لمراجعة المهمة 70 أعلاه — المسارات الـ11 نفسها ما زالت غير موجودة (01 و06 و07 و08 و10 و12 و16 و19 و22 و30 و39)، وجميع المسارات الأخرى ما زالت موجودة، ومنها `apps/web/src/` و`infra/containers/`. لا توجد روابط URL في الملف. لم يُغيَّر أي مسار في الجدول لأن المسارات غير الموجودة هي مسارات مستهدفة لمجالات حالتها «مفقود» أصلًا، فغيابها متسق مع الحالة المذكورة وليس خطأً صريحًا في المسار.
نقاط النهاية في الصف 44: المساران المكتوبان `/health/live` و`/health/ready` يُرجعان 404 على جذر الـAPI الحي (`a30-ai-platform-api.onrender.com`)، لكنهما موجودان بالبادئة `/api/v1` — `‎/api/v1/health/live` و`/api/v1/health/ready` يُرجعان HTTP 200، وكذلك `/health/live` على مضيف الويب (`ai-platform-0f4e.onrender.com`)؛ لذا لم يُعدَّلا في الجدول، وهذا التوضيح للتأكيد فقط.

## Source: AI-Platform/docs/TRACEABILITY_STATUS.md

## Review notes (2026-12-05)

Traceability review (task 70, branch `muse/traceability-review`): every file path named in this file was re-checked live on 2026-12-05 via `raw.githubusercontent.com` (HTTP 200 = present, 404 = gone); directories were checked via their `github.com/tree` pages because the GitHub API was rate-limited (403). Result: the table above is accurate as written — all 11 paths it lists as missing are confirmed gone, and all 18 paths it lists as present are confirmed present. No row or total was changed.

Paths confirmed missing (11):

- `apps/api/app/services/executive.py` (row 1, Executive Core)
- `apps/worker/worker/agents/research.py` (row 6, Research Agent)
- `apps/worker/worker/agents/coding.py` (row 7, Coding Agent)
- `apps/worker/worker/agents/browser.py` (row 8, Browser Agent)
- `apps/worker/worker/services/ocr.py` (row 10, Vision/OCR)
- `apps/worker/worker/agents/comms.py` (row 12, Communication Agent)
- `apps/worker/worker/skills/sandbox.py` (row 16, Skill Builder)
- `packages/providers/providers/tools.py` (row 19, Tool Gateway)
- `apps/worker/worker/scheduler.py` (row 22, Scheduler)
- `apps/desktop/` (row 30, Desktop Connector)
- `apps/worker/worker/agents/soc.py` (row 39, Defensive SOC Agent)

Also confirmed present live: `scripts/traceability_check.py`, the generator named in the header above. This note is an addition only.

Numbers second pass (task 210, branch `muse/p3-traceability-status`, 2026-12-05): sums recomputed from the table — 50 rows; 18 named paths present across 16 rows (rows 4 and 11 name 2 paths each); 11 named paths missing across 11 rows; 23 rows name neither a present nor a missing path (16 + 11 + 23 = 50; 18 + 11 = 29 named paths). The totals line is accurate as written; only its 'as of' date was added above. Cross-check: `TRACEABILITY_MATRIX.md` also lists 50 domains and states 11 of them point to missing files — no conflict. Live spot-check on 2026-12-05 via `raw.githubusercontent.com`: present (HTTP 200) — `packages/domain/domain/intent.py`, `apps/api/app/services/planner.py`, `apps/api/app/main.py`, `packages/providers/providers/router.py`, `packages/policies/policies/__init__.py`, `scripts/traceability_check.py`; missing (HTTP 404) — `apps/api/app/services/executive.py`, `apps/worker/worker/agents/research.py`, `apps/worker/worker/agents/soc.py`, `packages/providers/providers/tools.py` — all consistent with the table. No percentages appear in this file. Open: the header names the generator (`scripts/traceability_check.py`) but records no generation date, so the totals' 'as of' date is the 2026-12-05 verification date, not a generation date. No row or total was changed.

ENGINES_STATUS cross-check (task 339, branch `muse/p10-trace-status`, 2026-12-05): the table was refreshed against `docs/status/ENGINES_STATUS.md` (fetched at 39aaf91; that page itself was checked against the code at a0ebc176, per its header). All 29 named paths were re-checked live at 39aaf91 — 18 present (HTTP 200, directories via their `github.com/tree` pages) and 11 missing (HTTP 404) — exactly as the table says. No row or total was changed; the totals line (18 present, 11 missing, 50 domains) still holds. Evidence per row where ENGINES_STATUS changes the reading: row 39 (Defensive SOC Agent) — `apps/worker/worker/agents/soc.py` is still missing (404), but engine 17 is Code via `apps/worker/worker/soc_agent.py` (200), so the row means the named path is missing, not that no SOC code exists; row 12 (Communication Agent) — `apps/worker/worker/agents/comms.py` is still missing (404), but engine 12 is Code via the contacts routes in `apps/api/app/main.py:1937` and `apps/api/app/services/transactional_mail.py` (both 200); row 20 (Integration Hub, blank in this table) — engine 11 is Partial and its main.py integration routes check out at `apps/api/app/main.py:4398-4450` (200), but the other file it cites, `apps/api/app/providers/oauth.py`, is gone at 39aaf91 (404, and the `apps/api/app/providers/` directory is gone) — the OAuth flow now lives in main.py itself (`/api/v1/integrations/providers`, line 5215), so that ENGINES_STATUS citation is stale; flagged here, not fixed here, because ENGINES_STATUS.md is outside this task's named file. Rows that agree with ENGINES_STATUS with no change needed: row 22 (Scheduler) — `scheduler.py` missing (404), engine 21 None; row 10 (Vision/OCR) — `ocr.py` missing (404), engine 19 Partial with OCR missing; row 6 (Research Agent) — `research.py` missing (404), engine 07 Partial (`knowledge.py` present, 200); rows 3, 13, 17, 33 — `planner.py`, `memory_curation.py`, `plan_gate.py`, `router.py` all present (200), matching engines 01, 06, 05, 09 Code. Open: this file tracks named-path existence only (see header), so a 'missing' row must not be read as 'not built' — rows 12 and 39 are the live examples; a capability-level status per domain would need a separate column and a lead decision.

## Source: AI-Platform/docs/V1_ACCEPTANCE.md

## Review notes (2026-12-05)

Wording and consistency pass (task 41, branch `muse/v1-acceptance-wording`). No criterion,
status, number or date in the tables was changed. One wording fix was made in the body:
A1's trailing fragment "Deployed commit not exposed on public endpoints" is now a full
sentence ("The deployed commit is not exposed on public endpoints"). Everything else
below is a checked observation for the lead; nothing here changes a row.

Checked live 2026-12-05 via raw.githubusercontent.com (main), all HTTP 200:
`docs/V1_ACCEPTANCE.md`, `apps/web/src/i18n/arCopy.test.ts`, `docs/MATRIX_wave34.md`,
`docs/OPEN_ITEMS.md`, `docs/ANDROID_PHONE_TEST.md`, `docs/FINISH_LINE.md`,
`01_Projects/A30_AI_Executive/AI_STATE.md`, `.github/workflows/a30-weekly-digest.yml`
(paths relative to the repo root unless noted). `docs/AI_STATE.md` returns 404 — see the
reference-paths note below.

Arabic-copy rules (`arCopy.test.ts`): this file holds no Arabic copy and no tanwin
spelling issue, and no "(manifest)"; nothing to fix. The sfStep2 rule does not
apply here.

Cross-references verified against the live sources:

- Waves 1–4 tally: the intro's "(41 live-probed, 4 partial, the rest owner-only/unit-only)"
  matches `AI_STATE.md` ("41 live-probed, 4 partial, 6-7 owner-only or unit-only,
  1 not provable live (S21 route limits)", tally as of 2026-12-03 22:03) and
  `FINISH_LINE.md` item 4. Note the source tally itself is loose by one
  (41 + 4 + 6 + 1 = 52 against 51); this file's "the rest" (= 6 by arithmetic, S21
  included) stays self-consistent and was left unchanged.
- B20 / S21: confirmed in `AI_STATE.md` ("not provable live, because older login
  limiters trigger first. Those 429 responses carry no Retry-After header") and in
  `MATRIX_wave34.md` (S21 "NOT PROVABLE LIVE", login 429s after 10 / 7 tries).
- B12 owner-only paths: confirmed in `MATRIX_wave34.md` ("S14, S15 not wired; S16, S17,
  P25 retry, P26 owner paths, S13 owner paths, owner POST /admin/invites: owner-only,
  unit-only").
- B18 / C7 / D5 finish-line cross-references: confirmed in `FINISH_LINE.md` — item 10 is
  the single live TTS call, item 2 is the phone Back / upload / download check, item 8
  is Neon compute under 360000 s on 2026-12-31.
- C1: confirmed in `docs/ANDROID_PHONE_TEST.md` (loading screen shows
  "A30 AI Executive v2.1.0 (3)") and in `AI_STATE.md` (Firebase Robo run 4, Pixel 5
  API 30, 2026-12-03 22:53, site rendered).
- A5 / Android Google sign-in: confirmed in `OPEN_ITEMS.md` (button hidden in the
  WebView by v1 decision 2026-12-04; in-app completion is post-v1, custom tab +
  deep link). Matches the out-of-v1 list.
- D1: confirmed in `AI_STATE.md` ("Restore proven 2026-12-03 on a throwaway Neon
  branch: 50 of 50 tables, 47 identical row counts, 3 differ only by rows written
  after the dump"). The table's shorter "(50/50 tables, 3 differ only by newer rows)"
  is accurate and was left unchanged.
- D4: confirmed in `.github/workflows/a30-weekly-digest.yml` (repo root) — `on:` is
  `workflow_dispatch:` only, the weekly schedule is commented out, and the header
  comment schedules it only after the named secrets exist.
- Re-audit rows: A1, A5, A7, B19 each record the 2026-12-04 ~03:17/03:18 read-only
  re-audit in their Status text, as the intro says.

Consistency observations — lead decides, no change made:

- Status vocabulary is mixed: most rows lead with "Proven live" / "Not yet", but B3,
  B11 and D1 lead with bare "proven", D3 leads with "Running:", and B20 with
  "Not provable live". Standardise only if the lead wants it.
- Two rows carry a mixed status with no single lead label: B11 (390 px proven;
  Arabic mobile width for Wave 7/8 screens not yet) and B12 (non-owner 403 proven;
  remaining owner-only paths unit-only). Splitting them is a lead call.
- B1 tension: Who is "the owner" (phone check) but the status says "covered by
  browser use (A1/A3 sessions)". Lead to confirm whether browser coverage counts
  toward B1 or the row stays "Not yet" until the phone check.
- B16 may be stale: `MATRIX_wave34.md`, "Update 2026-12-04 13:58 (v0.1-rc1 smoke,
  prod code 4b6bbc70)", lists the bulk bar among the 75 PASS probe pack, while B16
  still says "Not yet (no selectable items found in the UI for qa28...)". Lead to
  re-check whether the smoke-pack result closes the bulk-bar half of B16 (W30 admin
  cards still need an admin qa account). Status left unchanged — not verified here.
- Reference paths: `AI_STATE.md` and `.github/workflows/a30-weekly-digest.yml` as
  written resolve outside `docs/` — AI_STATE.md lives at
  `01_Projects/A30_AI_Executive/AI_STATE.md` and the workflow at repo-root
  `.github/workflows/` — while the sibling refs (`MATRIX_wave34.md`,
  `OPEN_ITEMS.md`, `ANDROID_PHONE_TEST.md`) are `docs/` files. Lead to say whether
  to qualify the two out-of-`docs/` paths.
- Staleness: statuses here were pulled 2026-12-04, but `AI_STATE.md` has a newer
  2026-12-05 ~03:30 update block (emulator smoke 21/21, API probes). No V1 row was
  changed on the strength of it — C2/C4 stay owner-phone checks (an emulator run is
  not the owner's phone) — but the lead should confirm nothing else moved.
- B19: a third Lighthouse setup exists in `MATRIX_wave34.md` (2026-12-04 13:32
  update, perf 0.77–0.82 across three runs). Not added here; B19 already warns
  numbers are not comparable across setups.
- Not verified live: D3's run 47226802825 (GitHub API returned 403 rate-limit for
  the unauthenticated request) and C7's branch `fix-android-download-permission`
  (branch refs are not checkable via raw file fetch). Both left as written.

Links-and-paths second pass (task 157, branch `muse/links-v1-acceptance`). Base HEAD
`3211453d5c753d526fcda68ad92e732c86bda4cf` ("MUSE_TASKS: batch 7 (179-228)",
2026-12-05 11:16:22 +03). Three path fixes made in the body above; no criterion,
status, number or date was changed.

Fixed:
- Intro: bare `AI_STATE.md` is now `01_Projects/A30_AI_Executive/AI_STATE.md`
  (raw fetch 200; `docs/AI_STATE.md` and repo-root `AI_STATE.md` both 404).
- B20: the same fix in "(documented finding; AI_STATE.md)".
- Section C intro: `docs/ANDROID_PHONE_TEST.md` is now `ANDROID_PHONE_TEST.md`
  (sibling in the same `docs/` folder; `docs/docs/ANDROID_PHONE_TEST.md` and
  repo-root `docs/ANDROID_PHONE_TEST.md` both 404).

Verified live 2026-12-05 via raw.githubusercontent.com (main), all HTTP 200:
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/docs/MATRIX_wave34.md`,
`.../docs/OPEN_ITEMS.md`, `.../docs/FINISH_LINE.md`, `.../docs/ANDROID_PHONE_TEST.md`,
`01_Projects/A30_AI_Executive/AI_STATE.md`, `.github/workflows/a30-weekly-digest.yml`.
No `http(s)://` URL appears in this file, so no external link was checked. API routes
(`/api/v1/readyz`, `/api/v1/auth/google/start`,
`/api/v1/conversations/.../messages`) are endpoints, not file paths, and were not
re-probed here.

Newly verified (task 41 could not check these): branch
`fix-android-download-permission` exists (GitHub tree page 200) and Actions run
47226802825 exists (GitHub run page 200).

Left as written, lead decides:
- D4's `.github/workflows/a30-weekly-digest.yml` is repo-root-anchored and exists;
  the file now mixes doc-relative sibling paths (`MATRIX_wave34.md`,
  `OPEN_ITEMS.md`, `ANDROID_PHONE_TEST.md`) with repo-root paths (AI_STATE.md,
  the workflow). No single convention was imposed.
- Task 41's review-notes block above still cites `docs/...` paths as "relative to
  the repo root unless noted"; those were its own working paths and were left
  untouched as a historical record.

Arabic: this file holds no Arabic copy, so no tanwin spelling issue arises.

## Source: AI-Platform/docs/adr-0002-backfill-check.md

## Review notes (2026-12-05)

- Wording: «The only writer of access_tier is `set_access_tier`» → «The only writer of access_tier in the request path is `set_access_tier`». Checked source: `apps/api/app/db.py` at the cited commit 17bdcd03 has two further writers outside the request path — the SQLite compatibility path promotes allowlisted owners when the `access_tier` column is first added (~line 921), and the development seed promotes the seeded owner (~line 981). Production (PostgreSQL) is unaffected; the verdict is unchanged.
- Verified live against the cited commit 17bdcd03: `_session_tier` at `apps/api/app/main.py:1018`; `require_tier` at `apps/api/app/deps.py:114–140`; direct admin checks at `main.py:1509, 1608, 1646`, all falling back to `allowed_emails()`; users DDL `DEFAULT 'chat_user'` in `db.py:53`; `InviteCreateRequest.access_tier` is `Literal["chat_user", "subscriber"]` in `packages/contracts/contracts/__init__.py:61`; migrations `0022_access_tier` and `0032_invite_tier` exist; the only request-path caller of `set_access_tier` is invite acceptance (`main.py:674`).
- Token-version sentence: true at base 68c3855 — `apps/api/app/tiers.py:39–42` bumps `token_version` on a tier REVOKE only, and grants keep sessions valid. Note: at the cited commit 17bdcd03 `tiers.py` (50 lines) had no such bump yet; the behavior landed between 17bdcd03 and 68c3855, so the «since 2026-12-04» dating runs slightly ahead of the code at the cited commit. No content change made.
- Open items (not changed, need the lead): the parenthetical «(the owner, S08 default 3)» is unclear, and no S08 design-doc file was found under `docs/` at 68c3855, so the «(S08 design doc, open question 3)» citation could not be verified from the repo.
- Second pass (base 3211453d, 2026-12-05): re-verified every behaviour claim against live main; all hold. Line numbers in the body are as of the cited commit 17bdcd03 and have drifted — current locations: `_session_tier` at `apps/api/app/main.py:1069–1072`; `require_tier` at `apps/api/app/deps.py:140–164` (allowlist comment 143–147); direct admin allowlist checks now at `main.py:1560, 1659, 1697, 1754, 1843, 1899`; the only request-path caller of `set_access_tier` is invite acceptance at `main.py:716` (`source="invite_accept"`); users DDL `DEFAULT 'chat_user'` still `db.py:53`; SQLite compat promotion `db.py:915–921`, dev-seed promotion `db.py:1022`; `InviteCreateRequest.access_tier` still `Literal["chat_user", "subscriber"]` in `packages/contracts/contracts/__init__.py:61`; `get_current_context` reads `u.access_tier` from the DB on every request (`deps.py:75, 99`). No body change made for the drift — the body is a snapshot against 17bdcd03.
- Wording fix (body): «the allowlist fallback is currently the ONLY path to super_admin» → «the allowlist is currently the ONLY path to super_admin — at runtime through the `require_tier` fallback, and at migration time through `0022_access_tier`, which promotes allowlisted emails when it runs». Source: `migrations/versions/0022_access_tier.py` `upgrade()` runs `UPDATE users SET access_tier = 'super_admin' WHERE lower(email) = :e` for each email in `A30_LOCKDOWN_ALLOWED_EMAILS`. Verdict unchanged: no invite or request path can mint a stored super_admin.
- Open item resolved: the S08 design doc DOES exist — `docs/design-s08-role-change-route.md` (102 lines, dated 2026-12-04 against 17bdcd03). Its open question 3 reads verbatim «Also bump `ver` on tier revocation in `set_access_tier` (recommended yes)?», so the «(S08 design doc, open question 3)» citation is now verified. Its «Related gap» section also confirms that at 17bdcd03 `set_access_tier` did NOT bump `token_version`, corroborating the earlier note that the bump landed between 17bdcd03 and 68c3855.
- Nuance on open question 3: the code change it proposes has now landed — `apps/api/app/tiers.py:38–42` bumps `token_version` on a tier REVOKE only (grants keep sessions valid). What remains open is only whether a backfill GRANT should force a re-login; the S08 doc still lists question 3 as open, so the lead should confirm whether it is closed. No body change made.
- Open item (not changed, needs the lead): whether the live owner row is already `super_admin`. Migration 0022 promotes allowlisted emails when it runs, so if `A30_LOCKDOWN_ALLOWED_EMAILS` was set when 0022 ran on the live database, the backfill UPDATE in this doc is a no-op for the owner. That env value is not readable from the repo — the lead confirms out of band (same as blocker 3).
- Open item (not changed, needs the lead): the parenthetical «(the owner, S08 default 3)» is still unexplained — the S08 doc contains no «default 3» phrase (searched); kept open.
- Also checked: `sessions_api.py:196` only READS `access_tier` (display); no other `set_access_tier` caller in `member_roles_api.py`, `sessions_api.py`, `onboarding_api.py`, `quota_api.py`, `roles.py`. ADR-0002 still مقترح with the j08 pin (`docs/adr/0002-three-tier-role-model.md:4–5`); its two open questions are at lines 34–35.

## Source: AI-Platform/docs/adr/0001-baseline-decisions.md

## Review notes (2026-12-05)

- Orthography: no change needed in this redo — the batch-4 tanwin fix («بدلاً» → «بدلًا») is already in main; the lead's tanwin sweep applied it. Verified live: the file contains «بدلًا» in tanwin-then-alef form and zero instances of alef-then-tanwin (اً). Source: `apps/web/src/i18n/arCopy.test.ts` (tanwin-then-alef rule, lines 76–78).
- Verified live at HEAD 3211453 («MUSE_TASKS: batch 7 (179-228)», 2026-12-05 11:16 +03): `apps/api/app/envelope.py` exists (`ok_response` / `error_response`); `ModelProvider` / `MockModelProvider` are in `packages/providers/providers/__init__.py:30,34`, `ModelRouter` in `packages/providers/providers/router.py:53`; the Argon2id hasher is in `apps/api/app/security.py:19` (`$argon2id$`); session cookies are set with `httponly=True`, `secure` and `samesite` in `apps/api/app/main.py` (502–526).
- Not re-verified in this pass (decision text untouched): `MockModelProvider` restricted to `development` / `test` (no instantiation in `main.py` / `deps.py`; the factory site was not checked), PostgreSQL 16 + pgvector + FORCE RLS (the DDL lives in migrations, not `db.py`), and the Android target / Shizuku (separate app, not checked).

## Source: AI-Platform/docs/adr/0002-three-tier-role-model.md

## Review notes (2026-12-05)

- Orthography and grammar: no change made by this patch — all 11 tanwin forms in this file are already tanwin-then-alef (ًا): رسميًا، جزءًا، كبيرًا، فعلًا، دمجًا، حذرًا، ترحيلًا، قرارًا، صريحًا، بديلًا، ذاتيًا; both «يصل إلى» forms and «بلا دعوة تُحدِّد الفئة» are already in place. These are the batch-4 fixes, already applied on main by the lead's tanwin sweep (the batch-4 patch conflicted with it). Source: `apps/web/src/i18n/arCopy.test.ts` (tanwin-then-alef rule, forbids «اً»).
- Verified live at base 3211453d: the six technical roles (`owner`, `admin`, `operator`, `developer`, `reviewer`, `member`) are the `Role` enum in `packages/domain/domain/__init__.py`; `ROLE_PERMISSIONS` lives in `packages/policies/policies/__init__.py:8`, not in `packages/domain` — the decision text only places the roles in `packages/domain`, so no change was made. Test `tests/unit/test_adr_tier_model_j08.py:19` pins the word «مقترح» — kept. A01–A07 exist in `docs/BOARD.md`; `docs/MATRIX_wave34.md` records S12/S13 live PASS and S16/S17 unit-only.
- Open item (not changed, needs the lead/owner): the status line «المسارات A01 إلى A07 في `docs/BOARD.md` ما زالت قيد الانتظار أو البناء» is stale — `docs/BOARD.md` itself carries a STALE notice (2026-12-03) saying the tier chain shipped, and the 2026-12-03 implementation note in this file already says a large part is implemented. Whether to update the status line is the owner's decision (the j08 test pins «مقترح» until adoption).

## Source: AI-Platform/docs/android-login-test.md

## Review notes (2026-12-05)

Checked against live `main`, fetched 2026-12-05: `apps/android/app/src/androidTest/java/com/a30/executive/WebLoginTest.kt`,
`apps/android/app/src/main/java/com/a30/executive/WebHost.kt`, `apps/android/app/build.gradle.kts`,
`apps/web/src/screens/AuthScreen.tsx`, `apps/web/src/components/chrome.tsx`, `apps/web/src/App.tsx`,
and `docs/ANDROID_PHONE_TEST.md` (read only).

- Verified: the selectors the test waits for exist in the live web code — `#auth-email`
  and `#auth-password` (`AuthScreen.tsx`), submit button in the same login form (default
  auth mode is `login`), `[data-testid='user-menu']` (`chrome.tsx`), `#main-content`
  (`App.tsx`). Self-skip via JUnit `Assume`, WebView debugging only when
  `BuildConfig.DEBUG`, debug APK defaulting to the live API
  (`https://a30-ai-platform-api.onrender.com/api/v1/`) and live web
  (`https://ai-platform-0f4e.onrender.com/`), runner
  `androidx.test.runner.AndroidJUnitRunner` and package `com.a30.executive` all match
  the commands in this file. The 150 s waits and the web + API `/health` pre-warm are
  now stated in the Purpose above (they were in the test code, not in the doc).
- Verified: Firebase Test Lab is deprecated and shuts down 2027-09-30, migration path
  the Developer Device Platform — Firebase Test Lab deprecation FAQ, fetched live
  2026-12-05.
- Cross-doc: the QA-account-only rule for this automated run vs the owner account in
  `ANDROID_PHONE_TEST.md` check 2 is a real difference of run, not a contradiction —
  automated Test Lab runs must never use the owner account; the manual checklist signs
  in with it on the owner's own phone. Noted in Credentials above.
- Example FTL device `medium_phone.arm, version 34` is a generic medium phone, not the
  owner's Samsung Galaxy A30 (`ANDROID_PHONE_TEST.md`); the doc already says to pick a
  device close to the owner's phone — the example is a starting point, not that model.
- Not verified: the "qa27+ probe accounts" family (no probe-account doc found at
  `docs/qa-probe-accounts.md`); whether the instrumented test has since been executed
  (stays as written); `--environment-variables` mirroring to `am instrument -e`
  arguments (as stated, gcloud reference 2026-12-04 — not re-checked here).
- Arabic: this file has no Arabic wording; `apps/web/src/i18n/arCopy.test.ts` was read
  first per the task rules (tanwin-then-alef ًا; `sfStep2` has no "(manifest)") — no
  Arabic change was needed.

Second pass (claims against code), 2026-12-05 — base HEAD `3211453d`:

- Corrected: the API pre-warm target is not a real endpoint — `API_BASE_URL + "/health"` is `https://a30-ai-platform-api.onrender.com/api/v1/health`, live 404 (checked 2026-12-05); the API only exposes `/api/v1/health/live`, `/api/v1/health/ready`, `/api/v1/livez` and `/api/v1/readyz` (`apps/api/app/main.py`, lines 440-441, 458-459). Purpose wording fixed above; the test itself is untouched (no code change).
- Verified: selectors and submit — `#auth-email` / `#auth-password` and the single submit button in login mode (`AuthScreen.tsx`, lines 248, 334, 340; default mode is `login`, line 44; the other submit at line 291 is the mutually exclusive reset branch), `[data-testid='user-menu']` (`chrome.tsx`, line 146), `#main-content` (`App.tsx`, line 485). The test's `//form//button[@type='submit']` therefore hits the login form's only submit button.
- Verified: waits — both `waitForElement` calls use 150_000 ms; `#main-content` is asserted immediately after the user-menu wait succeeds, with no separate wait (`WebLoginTest.kt`). Pre-warm calls `prewarm(BuildConfig.WEB_URL)` and `prewarm(API_BASE_URL + "/health")` with 20 s timeouts, best-effort (`WebLoginTest.kt`).
- Verified: debug defaults are the live API `https://a30-ai-platform-api.onrender.com/api/v1/` and the live web `https://ai-platform-0f4e.onrender.com/` (`build.gradle.kts`, lines 40, 48-51); self-skip via JUnit `assumeTrue`; WebView debugging only when `BuildConfig.DEBUG` (`WebHost.kt`); runner `androidx.test.runner.AndroidJUnitRunner`, package `com.a30.executive` (`build.gradle.kts`, lines 33, 38).
- Verified: lockdown as a login-failure cause — `email_allowed()` gates the login paths (`apps/api/app/main.py`, lines 639, 757, 890, 973, 979, 1058; `apps/api/app/lockdown.py`), so a non-allowlisted QA account fails login while lockdown is on.
- Verified: no CI workflow runs the test — `a30-android-apk.yml` compiles it only ("No emulator/device here, so nothing runs it"), `a30-android-emulator.yml` runs monkey + screenshots, `a30-android-smoke.yml` runs `tools/android-smoke/smoke.mjs`. The "not executed" line stays as written; whether it was ever run manually cannot be verified from the repo.
- Not verified (unchanged): the "qa27+ probe accounts" family (no such doc in the repo tree at HEAD `3211453d`); Firebase Test Lab deprecation/migration (verified in the first pass, 2026-12-05, not re-checked).
- No impact: the phone-control kinds (`docs/android-phone-control.md`), the B057 audit change and the CSP Report-Only header that landed 2026-12-05 — none is referenced by this doc and none changes the login-test selectors, waits or pre-warm.

## Source: AI-Platform/docs/android-phone-control.md

## Review notes (2026-12-05)

Checked against live `main`, fetched 2026-12-05: the Android `phonecontrol` package
(`DevicePoller.kt`, `SafeCommandExecutor.kt`, `Models.kt`, `DeviceApiClient.kt`,
`AndroidDeviceActions.kt`, `DeviceTokenStore.kt`, `PhoneControlSection.kt`,
`PhoneControlService.kt`), `MainActivity.kt`, `app/build.gradle.kts`,
`apps/api/app/device_pairing.py`, `apps/api/app/device_command_policy.py`, and
`tests/unit/test_device_command_policy_op13_14.py`.

- Verified (device side): exactly three executed kinds (`device.open_app`,
  `device.notify`, `device.torch`); anything else is acked `failed` with
  `result.error = "refused:not_supported_on_device"` and never executed
  (`SafeCommandExecutor.kt`, `Models.kt` — also asserted in the unit tests). Poll every
  15 s with a 15 s floor, errors doubling the wait (30 s, 60 s, …) capped at 5 min, and
  a 401 clearing the token and stopping the service (`DevicePoller.kt`). Token stored
  in `EncryptedSharedPreferences`, file `a30_device_pairing`, never shown or logged
  (`DeviceTokenStore.kt`, `PhoneControlSection.kt`). Pair / poll / result endpoints and
  payloads match (`DeviceApiClient.kt`). Limits match: notify title ≤ 80, text ≤ 300 and
  required; open_app package ≤ 150 and package-name regex; torch `on` must be boolean.
  Tap-to-open notification for `open_app` (Android 10+ blocks background launches),
  torch needs a flash unit, notify needs notifications enabled
  (`AndroidDeviceActions.kt`). The pairing-code 10-minute TTL is now stated in Flow
  step 1 (`CODE_TTL_SECONDS = 600`, `device_pairing.py`); the Settings-screen wording
  in step 2 now matches `MainActivity.kt` (⋯ edge menu → "الإعدادات والتحكم بالهاتف").
- Verified (server side): pairing-code and pair endpoints, token prefix `dvt.`,
  commands-only scope, result accepts only `done`/`failed`, queue validation in
  `device_pairing.py`; test file exists at `tests/unit/test_device_command_policy_op13_14.py`
  (AI-Platform root, not under `apps/api/tests/`).
- FIXED in task 170 second pass (2026-12-05, base 3211453d): the "Server side" paragraph above
  is now corrected — live `COMMAND_ALLOWLIST` in `apps/api/app/device_command_policy.py`
  lists 17 kinds, not 13 (the batch-4 count missed the four newest executor kinds) and not only
  the seven executor kinds: `device.ping`, `device.sync`, `device.locate`,
  `notifications.read`, `messages.read`, `messages.send`, `calls.place`, `calls.end`,
  `payments.initiate`, `payments.status`, plus the seven. Messages/calls/payments kinds are
  approval-gated (`pending_approval` until approved in the web UI), not refused outright, and
  `device.ping` is allowlisted and runs end-to-end in the server test (queued → delivered → done).
  The seven-kinds claim holds for the Android executor only. Unknown kinds never reach the device:
  the server rejects them with 400 `COMMAND_NOT_ALLOWED`. Note also that an approved
  messages/calls/payments command *can* reach the device, and the Android executor
  then refuses it with `refused:not_supported_on_device` — never executed.
  `validate_command_payload` only validates the seven executor kinds (returns no error for the
  others), so "checks their payloads" is accurate for the seven.
- "30 JVM unit tests": counted 26 `@Test` in the three phone-control unit-test files
  plus 7 in `WebPolicyTest` = 33 across the four files checked; the "30" figure is
  dated 2026-12-03 and no test run was done here — lead to confirm.
- Version: the Status line says app v2.1.0 (3) but the build note in the same paragraph
  says version 2.0.0; live `app/build.gradle.kts` is versionName 2.1.0, versionCode 3 —
  lead to confirm whether 2.0.0 was the version at the 2026-12-03 build or a stale number.
- Gradle: no wrapper found at `apps/android/gradle/wrapper/gradle-wrapper.properties`
  (404) or `apps/android/gradlew` (404), so "Gradle 8.9" was not re-checked; the doc's
  `gradle testDebugUnitTest` implies system Gradle.
- Arabic: this file has no Arabic wording; `apps/web/src/i18n/arCopy.test.ts` was read
  first per the task rules (tanwin-then-alef ًا; `sfStep2` has no "(manifest)") — no
  Arabic change was needed.

- Second pass (task 170, 2026-12-05, base 3211453d — `MUSE_TASKS: batch 7 (179-228)`):
  re-checked every behaviour claim against live code; per-kind citations: seven executor kinds
  and their payload limits in `Models.kt` (`DeviceKinds.SUPPORTED`) and `SafeCommandExecutor.kt`
  (`execute`, `openApp`, `notify`, `torch`, `vibrate`, `clipboardSet`, `openUrl`, `ring`); poll
  15 s floor, doubling backoff capped at 5 min, 401 clears token and stops in `DevicePoller.kt`
  (`pollOnce`, `backoff`); pair/poll/result endpoints, `dvt.` token prefix and done|failed-only
  acks in `DeviceApiClient.kt`; token in EncryptedSharedPreferences file `a30_device_pairing` in
  `DeviceTokenStore.kt`; tap-to-open notifications, flash-unit/vibrator/notification checks, ring
  volume save/restore in `AndroidDeviceActions.kt`; foreground service in `PhoneControlService.kt`;
  server allowlist (17 kinds), approval gate (`command_requires_approval`, `APPROVAL_PREFIXES`),
  payload validation and 400 `COMMAND_NOT_ALLOWED` in `device_command_policy.py`
  (`COMMAND_ALLOWLIST`, `validate_command_payload`); queue, 10-minute pairing-code TTL
  (`CODE_TTL_SECONDS = 600`), pending_approval flow and audit event in `device_pairing.py`
  (`queue_command`); server tests in `tests/unit/test_device_command_policy_op13_14.py`
  (18 test methods, incl. `test_vibrate_clipboard_url_ring_payloads_validated`,
  `test_pending_approval_is_invisible_to_device_until_approved`,
  `test_queue_sets_expiry_and_poll_delivers_then_result_completes` with `device.ping`).
  Settings-screen wording re-verified in `MainActivity.kt:304`. App version still
  versionName 2.1.0, versionCode 3 in `app/build.gradle.kts`.
- Still open (unchanged from the batch-4 notes above): the "30 JVM unit tests" figure and
  the 2.0.0 vs 2.1.0 version note are dated 2026-12-03 claims; no test run was done here
  (docs-only task, no build/test). No B057-audit or CSP-header claim appears in this file,
  so nothing to fix on those; current main (3211453d) was used throughout.

## Source: AI-Platform/docs/app-guide/APP_GUIDE_AR.md

## Review notes (2026-12-05)

جمل لم أعد صياغتها، بقيت كما هي بانتظار قرار القائدة:

- «موافقة / رفض: للعنصر المنتظر. "موافقة" يجعله فعّالًا، و"رفض" يتركه.» — "يتركه" غامضة: على أي حالة يبقى العنصر المرفوض؟ تحتاج تحققًا من السلوك في الكود قبل إعادة الصياغة.
- «رأس المحادثة فيه العنوان وزر الرجوع وهذه القائمة فقط.» — "فقط" في آخر الجملة ثقيلة قليلًا؛ بديل محتمل باللهجة: "رأس المحادثة فيه بس العنوان وزر الرجوع وهالقائمة" — قرار سجل (فصحى أم شامية) بيد القائدة.
- «هنا تكلّم المساعد بالعربية. هو يتذكر ما يفيد من كلامك.» — "تكلّم" بصيغة الأمر فصحى وسط مقاطع شامية؛ بديل: "هون بتحكي مع المساعد بالعربي" — قرار سجل بيد القائدة.
- «بطاقة الوكيل: اسمه ومسؤوليته، وأعلى تكلفة له، ومستوى التعقيد الافتراضي.» — "أعلى تكلفة له" غامضة قليلًا (الحد الأقصى للتكلفة؟)؛ تحتاج مقارنة مع الواجهة قبل إعادة الصياغة.
- عنوان قسم «أصول مصرح بها» (الأمن الدفاعي) يطابق تسمية مؤشر الأداء الحية "الأصول المصرح بها" (socKpiAssets)، بينما عنوان القسم الحي هو "الأصول المصرح بمراقبتها" (socAssetsTitle) — بقي العنوان كما هو، والقائدة تقرر أي تسمية تعتمد.

ما تم التحقق منه حيًا (المصدر: `apps/web/src/i18n/translations.ts` على main، الأساس 3211453d):

- صححت 4 تسميات مقتبسة من الواجهة لتطابق الترجمة الحية: "المقرَّرة" ← "المنتهية" (approvalFilterDecided)، "فك التثبيت" ← "إلغاء التثبيت" (unpinConv)، "إعادة الإرسال" ← "إعادة الإرسال" (retrySend)، "طباعة هذه الصفحة" ← "اطبع هالصفحة" (w8Print، في موضعين).
- الشدة في "المعلقة": الترجمات الحية نفسها غير متسقة — approvalFilterPending "المعلقة" بلا شدة، وapprovalSelectAll "تحديد كل المعلّقة" بالشدة؛ الدليل الآن يطابق كل تسمية حية حرفيًا في موضعها.
- التنوين في نص الدليل (قبل هذه الملاحظات): 0 حالات بالصيغة الخاطئة (ألف ثم تنوين)، و50 حالة بالصيغة الصحيحة (تنوين ثم ألف). الأرقام كلها غربية (0 حالات لأرقام مشرقية).
- باقي التسميات المقتبسة تحققنا منها حرفيًا في الترجمة الحية، منها: "ابدأ من هون"، "خلّصت {done} من {total}"، "خلصت الخطوات الأربعة."، "تم النسخ ✓"، "اكتب رسالتك هنا..."، "جارٍ تفريغ الصوت..."، "جارٍ التحديث…"، "ابحث في المحادثات..."، "بحث موسّع بالذكاء الاصطناعي"، "مسح البحث"، "دوّر على المصادر"، "اعرض المقطع كامل"، "انحفظت حدود الميزانية."، "تعليم كمقروء"، "تذكّر هاد"، "ما في اتصال بالإنترنت"، "تحقق مرة تانية"، "افحص أول"، "محتوى غير موثوق (بيانات فقط)"، "للقراءة فقط"، "ينفّذ تغييرات"، "من المحادثة"، "تنقيح تلقائي"، "سبب التنقيح"، "تنتهي بتاريخ {date}"، "رسائل جديدة"، "حوّل هذا إلى مهارة"، "تعديل العنوان"، "بحث في المحادثة"، "مستنفد"، "ملغى"، "منتهي الصلاحية"، "إلغاء التفويض"، "قريبًا"، "إيقاف التسجيل"، "إلغاء التسجيل"، "سكّر القائمة"، "عرض المزيد"، "آخر محادثة مفتوحة"، "محادثة جديدة"، "الموافقة على المحدد"، "رفض المحدد"، "تثبيت المحادثة"، "عرض تفاصيل المهمة"، "بدون قالب"، "استخدام قالب"، "حفظ كقالب"، "حذف القالب"، "بانتظار المراجعة"، "فعّالة"، "مؤرشف"، "إزالة الانتهاء"، "إخفاء السجل"، "إلغاء الجهاز"، "تسجيل جهاز"، "رمز اقتران"، "أوامر الهاتف"، "رموز الدعوة"، "فعّال"، "ابعت أول رسالة"، "احفظ شي بالذاكرة"، "ارفع مستند"، "أنشئ مهمة"، "عرض الكل"، "أحدث الرسائل"، "عرض أقل"، "تجاهل"، "نسخ المحادثة"، "تنزيل المحادثة"، "تصدير المحادثة"، "اكتب أمرًا"، "كل الحالات"، "ابحث بالذاكرة"، "مثبّتة"، "مسودة"، "إنشاء مشروع"، "تعيين كمشروع نشط"، "حفظ التعديلات"، "إعادة الفهرسة"، "توقّع المصروف"، "إغلاق الحادث"، "اقتراح استجابة"، "تنفيذ الاستجابة"، "ربط الأحداث"، "قواعد الكشف"، "الأحداث الأمنية".

## Source: AI-Platform/docs/app-guide/SCREENSHOT_INDEX.md

## Review notes (2026-12-05)

Checked 2026-12-05 against `main`: none of the 22 screenshot files named in
the table exists yet. Each was checked by a raw fetch of
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/docs/images/app-guide/<name>.png`
(all returned HTTP 404), and the `docs/images/app-guide/` directory itself
does not exist (HTTP 404 on its tree page); `docs/images/` currently holds
only `A30_Project_Map.png`. This matches the index: every row is still
`pending` the first emulator run, so no row can be marked captured or
verified until the screenshots are taken.

Missing files (all under `docs/images/app-guide/`, relative to
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/`):

- `start.png`
- `top_bar.png`
- `bottom_bar.png`
- `drawer.png`
- `dashboard.png`
- `chat.png`
- `history.png`
- `tasks.png`
- `agents.png`
- `projects.png`
- `memory.png`
- `knowledge.png`
- `tools_approvals.png`
- `budgets.png`
- `soc.png`
- `audit.png`
- `notifications.png`
- `my_space.png`
- `admin.png`
- `account.png`
- `preferences.png`
- `quick_tools.png`

## Source: AI-Platform/docs/ar-review-waves-5-8.md

## Review notes (2026-12-05)

Checked 2026-12-05 against live `apps/web/src/i18n/translations.ts` on `main`
(fetched via raw.githubusercontent.com; task base 68c3855). All 97 keys are present
in live `translations.ts` (`ar`); none is missing. 43 match this doc exactly; 54
differ — listed below. Nothing in the tables above was changed; the lead / owner
decides which side stands for each mismatch.

Other checks, all against the same live files:

- English column: 96 of 97 match live `translations.ts` (`en`). The one exception is
  `queueBackOnline` — the English source itself changed live to "Your message was
  not sent. Tap Retry to send it." (doc: "Connection is back. Tap Retry to send
  your message.").
- Placeholders: every `{...}` token set is identical between this doc and live `ar`
  for all 97 keys — no token added, dropped, or renamed.
- Tanwin: none of the 97 live `ar` values uses the wrong tanwin-before-alef form;
  live values are consistent with the `arCopy.test.ts` guard (tanwin-then-alef).
- Wave 7: no `w7*` / `wave7*` keys exist in live `translations.ts` (`ar`), so the
  header note that Wave 7 added no user-facing strings on `main` yet still holds.
- Counts: Wave 5 = 23, Wave 6 = 7, Wave 8 = 67, total 97 — as stated in the header.
- Three mismatches are test-guarded in `arCopy.test.ts` (read live): `healthWorker`,
  `healthWorkerAlarm`, and `skillRunsEmpty` — the live values match the test
  assertions; the values in the tables above are stale for those three.
- This doc states its base as `main` 17bdcd03; that statement is left as written —
  the drift below is expected for a review doc whose base predates the current `main`.

### Mismatches — doc value vs live `translations.ts` (`ar`)

| Key | In this doc | Live in `translations.ts` (`ar`) | Note |
| --- | --- | --- | --- |
| `healthWorker` | عامل المهام | منفّذ المهام | live value is test-guarded in arCopy.test.ts |
| `queueBackOnline` | رجع الاتصال. دوس إعادة المحاولة لإرسال رسالتك. | رسالتك ما انرسلت. دوس إعادة المحاولة لإرسالها. |  |
| `healthWorkerAlarm` | تنبيه: عامل المهام متوقف منذ أكثر من دقيقتين. المهام الجديدة ما رح تشتغل قبل ما يرجع. | تنبيه: منفّذ المهام متوقف منذ أكثر من دقيقتين. المهام الجديدة ما رح تشتغل قبل ما يرجع. | live value is test-guarded in arCopy.test.ts |
| `pinnedConv` | مثبتة | مثبّتة |  |
| `skillRunsEmpty` | لا يوجد تشغيلات بعد لهذه المهارة. | لا توجد تشغيلات بعد لهذه المهارة. | live value is test-guarded in arCopy.test.ts |
| `unpinConv` | فك التثبيت | إلغاء التثبيت |  |
| `w8CaptureLabel` | ما الذي يجب تذكّره؟ | شو بدك أتذكّر؟ |  |
| `w8CapturePending` | تم الحفظ. بانتظار مراجعتك في الذاكرة. | انحفظ. بانتظار مراجعتك بالذاكرة. |  |
| `w8CapturePlaceholder` | مثال: أفضّل الإجابات القصيرة | مثلًا: بفضّل الأجوبة القصيرة |  |
| `w8CaptureRejected` | لم يتم الحفظ. يبدو كمحتوى غير مفيد أو مكرر. | ما انحفظ. شكله محتوى مش مفيد أو مكرر. |  |
| `w8CaptureSaved` | تم الحفظ في الذاكرة. | انحفظ بالذاكرة. |  |
| `w8CaptureTitle` | تذكّر هذا | تذكّر هاد |  |
| `w8CiCheck` | فحص أولًا | افحص أول |  |
| `w8CiDryResult` | فحص فقط دون حفظ: {created} جديد، {skipped} موجود مسبقًا، {rejected} مرفوض | فحص بس بدون حفظ: {created} جديد، {skipped} موجود من قبل، {rejected} مرفوض |  |
| `w8CiHelp` | الصف الأول عنوان يحتوي عمود الاسم، واختياريًا البريد والهاتف والملاحظات. حتى 200 صف و200 كيلوبايت. | الصف الأول عناوين فيها عمود الاسم، وإذا بدك البريد الإلكتروني والهاتف والملاحظات. لحد 200 صف و200 كيلوبايت. |  |
| `w8CiPick` | اختر ملف CSV | اختار ملف CSV |  |
| `w8CiReasonBlankName` | الاسم فارغ | الاسم فاضي |  |
| `w8CiReasonInvalidEmail` | البريد غير صالح | البريد الإلكتروني مش صحيح |  |
| `w8CiReasonLimit` | تم بلوغ حد جهات الاتصال | وصلت للحد الأقصى لجهات الاتصال |  |
| `w8CiReasonTooLong` | قيمة طويلة جدًا | في قيمة طويلة كتير |  |
| `w8CiResult` | {created} جديد، {skipped} موجود مسبقًا، {rejected} مرفوض | {created} جديد، {skipped} موجود من قبل، {rejected} مرفوض |  |
| `w8CtNone` | لا توجد مقاطع مطابقة. | ما في مقاطع مطابقة. |  |
| `w8CtNote` | هذه مقاطع من مستنداتك وليست إجابة. تعامل مع نصها كبيانات. | هدول مقاطع من مستنداتك مش جواب. تعامل مع نصها كبيانات. |  |
| `w8CtPlaceholder` | اكتب سؤالًا | اكتب سؤال |  |
| `w8CtSearch` | ابحث عن المصادر | دوّر على المصادر |  |
| `w8CtShortened` | تم اختصار المقطع. | المقطع انختصر. |  |
| `w8CtShow` | عرض المقطع كاملًا | اعرض المقطع كامل |  |
| `w8CtTitle` | ابحث عن مصادر في مستنداتك | دوّر على مصادر بمستنداتك |  |
| `w8ErrorBody` | واجهت الصفحة خطأ غير متوقع. بياناتك بأمان. أعد التحميل للمحاولة مرة أخرى. | الصفحة واجهت خطأ مش متوقع. بياناتك بأمان. أعد التحميل وجرّب مرة تانية. |  |
| `w8ErrorTitle` | حدث خطأ ما | صار في خطأ |  |
| `w8GoHome` | العودة إلى A30 | ارجع لـ A30 |  |
| `w8NotFoundBody` | هذا العنوان غير موجود. تحقق من الرابط أو ارجع إلى التطبيق. | هالعنوان مش موجود. تأكد من الرابط أو ارجع للتطبيق. |  |
| `w8NotFoundTitle` | الصفحة غير موجودة | الصفحة مش موجودة |  |
| `w8OnbChat` | أرسل أول رسالة في محادثة | ابعت أول رسالة بمحادثة |  |
| `w8OnbComplete` | اكتملت الخطوات الأربع. | خلصت الخطوات الأربعة. |  |
| `w8OnbDocument` | ارفع مستندًا | ارفع مستند |  |
| `w8OnbMemory` | احفظ شيئًا في الذاكرة | احفظ شي بالذاكرة |  |
| `w8OnbOpen` | فتح | افتح |  |
| `w8OnbProgress` | تم إنجاز {done} من {total} | خلّصت {done} من {total} |  |
| `w8OnbTitle` | ابدأ من هنا | ابدأ من هون |  |
| `w8PaletteEmpty` | لا توجد نتائج | ما في نتائج |  |
| `w8PaletteOpen` | فتح قائمة الأوامر | افتح قائمة الأوامر |  |
| `w8PaletteRemember` | تذكّر شيئًا | تذكّر شي |  |
| `w8PaletteTitle` | الانتقال إلى | روح على |  |
| `w8Print` | طباعة هذه الصفحة | اطبع هالصفحة |  |
| `w8Reload` | إعادة التحميل | إعادة تحميل |  |
| `w8RiDone` | أُعيدت الفهرسة ({n} مقطع). | خلصت إعادة الفهرسة ({n} مقطع). |  |
| `w8RiEmpty` | لا توجد مستندات بعد. | ما في مستندات لسا. |  |
| `w8RiHelp` | يعيد تضمين النص المحفوظ للمستند بنموذج التضمين الحالي. استخدمه إذا توقف البحث عن إيجاد مستند. | بيعيد تضمين النص المحفوظ للمستند بنموذج التضمين الحالي. استخدمه إذا البحث ما عاد يلاقي مستند. |  |
| `w8RiRunning` | جارٍ إعادة الفهرسة... | عم نعيد الفهرسة... |  |
| `w8StatusChecking` | جارٍ التحقق... | عم نتحقق... |  |
| `w8StatusOpen` | مفتوحة. المنصة تقبل تسجيل الدخول. | مفتوحة. المنصة بتقبل تسجيل الدخول. |  |
| `w8StatusRefresh` | تحقق مرة أخرى | تحقق مرة تانية |  |
| `w8StatusUnreachable` | لم تستجب الخدمة. قد تكون في طور الإقلاع، حاول مرة أخرى بعد دقيقة. | الخدمة ما ردّت. يمكن عم تفيق، جرّب مرة تانية بعد دقيقة. |  |

### Second pass — Arabic read-through (task 212, branch `muse/p3-ar-review-waves-5-8`, base `main` 3211453d)

Read-through of all 97 Arabic values in the tables above, as written in this
doc (not the live values). Nothing in the tables was changed; unsure sentences
are listed below instead of rewritten, for the lead / owner to decide. The
tone target in the header is Levantine, friendly and plain, with Western
digits — so an MSA sentence below is flagged on register, not on grammar.

Mechanical checks (whole file, byte-level):
- Tanwin: 0 occurrences of the wrong alef-then-tanwin form; 22 occurrences of
  the correct tanwin-then-alef form (11 table values, repeated in the mismatch
  table above). No change needed.
- Digits: only Western digits (`200` in `w8CiHelp` / `w8CiTooBig`); no Eastern
  Arabic digits anywhere. No change needed.
- `{...}` tokens were not re-checked here; the first pass above already
  verified the token sets match live `translations.ts` (`ar`) for all 97 keys.

#### A. Unclear or misleading as written — needs a decision, not just a register call

| Key | Sentence in this doc | Why it is unsure for a Syrian reader |
| --- | --- | --- |
| `w8CiHelp` | الصف الأول عنوان يحتوي عمود الاسم، واختياريًا البريد والهاتف والملاحظات. حتى 200 صف و200 كيلوبايت. | "الصف الأول عنوان" reads as if the row *is* a title; a Syrian reader cannot tell it means "the first row is the header row". Also "حتى 200 صف" is MSA for "لحد 200 صف". Strongest flag in this pass. |
| `memoryExpiryClear` | إزالة الانتهاء | "إزالة الانتهاء" is odd — you remove the expiry *date*, not "the ending". Unclear what the button does. |
| `skillRunsEmpty` | لا يوجد تشغيلات بعد لهذه المهارة. | "لا يوجد" (masculine) disagrees with "تشغيلات", and "تشغيلات" itself is an awkward plural of "تشغيل". (Live value is test-guarded in `arCopy.test.ts`.) |
| `queueOfflineWaiting` | أوفلاين. في {n} رسالة بانتظار الإرسال، دوس إعادة المحاولة لما يرجع الاتصال. | "في {n} رسالة" uses the singular after a count, which breaks for {n} > 1; and "دوس" for tapping a button is understood but not the usual Syrian verb ("اضغط" / "كبّس" is). |
| `healthWorker` / `healthWorkerAlarm` | عامل المهام / تنبيه: عامل المهام متوقف منذ أكثر من دقيقتين... | "عامل" for a background worker reads as a labourer; the label does not say what the worker is. (Live value "منفّذ المهام" is test-guarded in `arCopy.test.ts`.) |
| `w8CiCheck` | فحص أولًا | As a button label, noun + adverb ("فحص أولًا") reads odd; a verb reads naturally. |
| `w8CiReasonLimit` | تم بلوغ حد جهات الاتصال | "تم بلوغ" is a stiff MSA passive; it does not read like something the app would say to the user. |
| `w8StatusFrozen` | مغلقة للتطوير. تسجيل الدخول متوقف حاليًا. | "مغلقة للتطوير" is ambiguous — closed *for* development, or closed *because of* development? The reader cannot tell whether the platform is down or just in a dev freeze. |
| `w8StatusUnreachable` | لم تستجب الخدمة. قد تكون في طور الإقلاع، حاول مرة أخرى بعد دقيقة. | "في طور الإقلاع" is a strange calque for "waking up" — "الإقلاع" suggests taking off, not waking. The sentence is hard to parse. |
| `queueBackOnline` | رجع الاتصال. دوس إعادة المحاولة لإرسال رسالتك. | Same "دوس" note as `queueOfflineWaiting`; "إعادة المحاولة" as the name of the Retry button is clunky. (Live English source itself changed; see the first-pass notes.) |
| `swUpdateReady` | نسخة جديدة من التطبيق جاهزة. أعد التحميل لتشتغل عليها. | "أعد التحميل" is an MSA imperative inside an otherwise plain sentence, and "لتشتغل عليها" leaves unclear what "عليها" refers to (the version? the app?). |

#### B. Register notes — grammatical MSA sitting in a Levantine-toned screen

Most of these already appear in the mismatch table above with a live Levantine
value, so the open question for the lead is usually just "doc stale, live
stands". Grouped by pattern; no rewrites proposed.

- `تم` / `لم يتم` passive openings (formal MSA, not spoken Syrian):
  `w8CapturePending` ("تم الحفظ. بانتظار مراجعتك في الذاكرة.")،
  `w8CaptureRejected` ("لم يتم الحفظ. يبدو كمحتوى غير مفيد أو مكرر.")،
  `w8CaptureSaved` ("تم الحفظ في الذاكرة.")،
  `w8CtShortened` ("تم اختصار المقطع.")،
  `w8RiDone` ("أُعيدت الفهرسة ({n} مقطع).").
- `لا توجد` for "there is no" (Syrian: "ما في"):
  `w8CtNone` ("لا توجد مقاطع مطابقة.")،
  `w8PaletteEmpty` ("لا توجد نتائج")،
  `w8RiEmpty` ("لا توجد مستندات بعد.").
- `جارٍ` for an ongoing action (Syrian: "عم ..."):
  `w8RiRunning` ("جارٍ إعادة الفهرسة...")،
  `w8StatusChecking` ("جارٍ التحقق...").
- MSA imperatives where Syrian uses another verb:
  `w8CtSearch` / `w8CtTitle` ("ابحث" — Syrian: "دوّر")،
  `w8OnbChat` ("أرسل أول رسالة في محادثة" — Syrian: "ابعت")،
  `w8CiReasonBlankName` ("الاسم فارغ" — Syrian: "فاضي")،
  `w8CiReasonInvalidEmail` ("البريد غير صالح" — Syrian: "مش صحيح").
- MSA demonstratives / pronouns where Syrian uses "هاد / هدول / شي":
  `w8CaptureTitle` ("تذكّر هذا")،
  `w8CtNote` ("هذه مقاطع من مستنداتك وليست إجابة...")،
  `w8NotFoundBody` ("هذا العنوان غير موجود...")،
  `w8NotFoundTitle` ("الصفحة غير موجودة")،
  `w8OnbMemory` ("احفظ شيئًا في الذاكرة")،
  `w8PaletteRemember` ("تذكّر شيئًا").
- Noun-phrase button labels where a verb reads more naturally:
  `w8CtShow` ("عرض المقطع كاملًا")،
  `w8GoHome` ("العودة إلى A30")،
  `w8PaletteOpen` ("فتح قائمة الأوامر")،
  `w8PaletteTitle` ("الانتقال إلى")،
  `w8Print` ("طباعة هذه الصفحة").
- "مرة أخرى" (MSA) for "again":
  `w8ErrorBody` ("...أعد التحميل للمحاولة مرة أخرى.")،
  `w8StatusRefresh` ("تحقق مرة أخرى")،
  `w8StatusUnreachable` (see table A).
- Longer MSA sentences that read stiffly end to end:
  `w8CaptureLabel` ("ما الذي يجب تذكّره؟")،
  `w8CapturePlaceholder` ("مثال: أفضّل الإجابات القصيرة")،
  `w8CiDryResult` ("فحص فقط دون حفظ: ... موجود مسبقًا ...")،
  `w8CiResult` ("... موجود مسبقًا ...")،
  `w8ErrorBody` ("واجهت الصفحة خطأ غير متوقع. بياناتك بأمان. أعد التحميل للمحاولة مرة أخرى.")،
  `w8ErrorTitle` ("حدث خطأ ما")،
  `w8NotFoundBody` ("هذا العنوان غير موجود. تحقق من الرابط أو ارجع إلى التطبيق.")،
  `w8OnbComplete` ("اكتملت الخطوات الأربع.")،
  `w8RiHelp` ("يعيد تضمين النص المحفوظ للمستند بنموذج التضمين الحالي. استخدمه إذا توقف البحث عن إيجاد مستند.")،
  `w8StatusOpen` ("مفتوحة. المنصة تقبل تسجيل الدخول.")،
  `w8CiReasonTooLong` ("قيمة طويلة جدًا" — understandable, minor: Syrian "كتير" rather than "جدًا").

#### C. Read cleanly — no flag

The remaining 48 doc values read naturally for a Syrian reader as written
(labels, short states, and the Levantine sentences such as
`healthLoadFailed`، `queueOffline`، `w8CiTooBig`، `w8CtPage`، `w8OnbDismiss`).
No change proposed for any of them.

Source note: this pass is a read-through of the Arabic in this doc only. No
live UI string was removed or altered, and no claim about code was changed;
the only live checks were the byte-level tanwin/digit counts on this file and
the base-HEAD confirmation (commit 3211453d, "MUSE_TASKS: batch 7 (179-228)",
verified on github.com 2026-12-05 11:23 +03; the GitHub REST API was
rate-limited for unauthenticated requests in this run, so the SHA is confirmed
from the commit page, not the API).

### Fourth pass — structure and terms (task 262, branch `muse/p4-ar-review-waves-5-8`, base `51f45025`)

Structure and terms only. No table value was changed; the term variants below
are judgement calls for the lead / owner.

Mechanical checks (whole file, at this base):
- Headings: no duplicates; sections are Wave 5 (23 keys), Wave 6 (7 keys),
  Wave 8 (67 keys).
- Tables: every data row matches its header cell count (4 columns in the Wave
  tables and the mismatch table, 3 in table A); no broken rows.
- Counts: 23 + 7 + 67 = 97 keys, all unique, no duplicate keys.
- All 97 keys exist in `translations.ts` (`ar`) at base 51f45025; no `w7*`
  keys exist, so the header note on Wave 7 still holds.
- All 16 Screen files named in the tables exist under `apps/web/src` at base.
- Mismatch table: all 54 "In this doc" values match the main tables exactly.
- Tanwin: 0 occurrences of the wrong alef-then-tanwin form (اً); 33 of the
  correct tanwin-then-alef form (ًا). Digits: Western only, no Eastern Arabic
  digits anywhere.
- Glossary: Arabic terms used in the tables match `GLOSSARY_AR_EN.md` —
  تثبيت (Pin)، تاريخ الانتهاء (Expiry)، محادثة (Conversation)، مستند
  (Document)، قائمة الأوامر (Command palette)، تذكّر (Remember button)، مهمة
  (Task). No glossary term differs.

Judgement calls — same English, two Arabic renderings in this doc (not
changed; the mismatch table above already records the live value for each):
- "Pinned": `memoryPinnedBadge` مثبّتة (with shadda) vs `pinnedConv` مثبتة
  (without). Live value for `pinnedConv` is مثبّتة.
- "Unpin": `memoryUnpin` إلغاء التثبيت vs `unpinConv` فك التثبيت. Live value
  for `unpinConv` is إلغاء التثبيت.
- `w8PaletteOpen` Screen column says "(not referenced yet)": at base 51f45025
  no `.tsx` file references the key — it appears only in `translations.ts`
  (`ar`:905, `en`:1889). `docs/KEYBOARD_NAVIGATION.md:11` names it as the
  opener label, so whether that counts as referenced is for the lead.

Sources checked at base 51f45025: `apps/web/src/i18n/translations.ts`
(all 97 keys present, 0 `w7*` keys), `apps/web/src/i18n/arCopy.test.ts`
(tanwin-then-alef guard), `docs/GLOSSARY_AR_EN.md`,
`docs/KEYBOARD_NAVIGATION.md:11`, and the `apps/web/src` tree (all 16 named
Screen files present).

End of review notes (2026-12-05).

## Source: AI-Platform/docs/ar-w8-confirm-list.md

## Review notes (2026-12-05)

Status check against live `apps/web/src/i18n/translations.ts` (ar block), fetched from main 2026-12-05. No wording decisions made here; this only records what is in the code now.

- 43 of the 49 proposed keys are in `translations.ts` exactly as proposed in this list.
- 5 keys are in `translations.ts` with wording different from the proposal:
  - `w8StatusUnreachable` — live: الخدمة ما ردّت. يمكن عم تفيق، جرّب مرة تانية بعد دقيقة. (matches the alternative in the "5 wording choices" table above, not the proposed text)
  - `w8CaptureRejected` — live: ما انحفظ. شكله محتوى مش مفيد أو مكرر. (matches the alternative in the "5 wording choices" table above)
  - `w8CiReasonInvalidEmail` — live: البريد الإلكتروني مش صحيح (neither the current البريد غير صالح nor the proposed الإيميل مش صحيح; uses البريد الإلكتروني)
  - `w8CapturePlaceholder` — live: مثلًا: بفضّل الأجوبة القصيرة (same wording as proposed, with tanwin-then-alef ًا; the proposal as written in this file uses اً)
  - `w8CiHelp` — live: الصف الأول عناوين فيها عمود الاسم، وإذا بدك البريد الإلكتروني والهاتف والملاحظات. لحد 200 صف و200 كيلوبايت. (matches the Levantine proposal in the review doc except البريد الإلكتروني for الإيميل)
- 1 key is still the current MSA text in `translations.ts` (not applied):
  - `w8StatusFrozen` — live: مغلقة للتطوير. تسجيل الدخول متوقف حاليًا.
- The 18 already-neutral keys listed at the bottom of the review doc all match `translations.ts` exactly (verified live).
- Note: the proposed text in this file and in the review doc writes tanwin as اً in `w8StatusFrozen` (حالياً) and `w8CapturePlaceholder` (مثلاً); live `translations.ts` uses tanwin-then-alef (ًا) throughout, as required by `apps/web/src/i18n/arCopy.test.ts` (which fails any ar value containing اً). The proposed strings are left as written; no wording changed here.
- Source: live `translations.ts` (ar block, 67 `w8*` keys) and `arCopy.test.ts`, both fetched from main 2026-12-05.

### Second pass — Arabic read-through (2026-12-05, task 213)

Second-pass read-through only; no wording rewritten. All 49 proposed strings read naturally for a Syrian reader except the unsure sentences listed below. Register is consistently Levantine in the proposals; digits are Western throughout (no Arabic-Indic digits found, byte-checked); tanwin forms checked byte-level (see below).

- Tanwin correction to the note above: the proposal rows in this file use tanwin-then-alef ًا (line 11 `w8StatusFrozen` حاليًا, line 37 `w8CapturePlaceholder` مثلًا). The alef-then-tanwin اً forms appear only inside the review-note examples themselves (lines 79 and 84). So the statement above that "the proposed text in this file ... writes tanwin as اً" does not hold for the file at HEAD `3211453d` — the file was most likely fixed by the lead's tanwin sweep after the first-pass note was written. The earlier note is left as written; this entry corrects the record.
- Unsure sentences (listed, not rewritten — all are live UI strings in `translations.ts`, ar block):
  - `w8ErrorBody` — "أعد التحميل" — MSA imperative inside an otherwise Levantine sentence ("الصفحة واجهت خطأ مش متوقع. ... وجرّب مرة تانية"). Spoken Syrian would be "أعيد التحميل" or "حمّل من جديد". Live: `apps/web/src/i18n/translations.ts:890`.
  - `w8CapturePending` — "بانتظار مراجعتك بالذاكرة" — "بانتظار" is MSA register; spoken Syrian would be "ناطر مراجعتك" or "عم يستنى مراجعتك". Live: `translations.ts:911`.
  - `w8CiReasonLimit` — "وصلت للحد الأقصى لجهات الاتصال" — MSA nouns (الحد الأقصى / جهات الاتصال) read formal against the Levantine set, though "وصلت للحد الأقصى" is a common fixed phrase. Live: `translations.ts:936` (the live string adds a second sentence, "احذف بعض جهات الاتصال وحاول مرة تانية.", not shown in this file's table).
  - `w8RiHelp` — "بيعيد تضمين النص المحفوظ للمستند بنموذج التضمين الحالي" — "تضمين" is a technical MSA noun; the second sentence ("استخدمه إذا البحث ما عاد يلاقي مستند") reads naturally. Live: `translations.ts:938`.
  - `w8CtNote` — "تعامل مع نصها كبيانات" — "تعامل" reads MSA-formal next to Levantine "هدول ... مش جواب"; borderline. Live: `translations.ts:944`.
- No new verdict on the "5 wording choices" table: live `translations.ts` already uses the "تفيق" alternative for `w8StatusUnreachable` and the "شكله" alternative for `w8CaptureRejected`, as the first-pass note records (verified live: `w8StatusUnreachable` and `w8CaptureRejected` in `translations.ts`).
- Source for all live checks: `translations.ts` (ar block) fetched from main at HEAD `3211453d`, 2026-12-05.

## Source: AI-Platform/docs/ar-w8-levantine-review.md

## Review notes (2026-12-05)

Status check against live `apps/web/src/i18n/translations.ts` (ar block), fetched from main 2026-12-05. Full per-key status is in `docs/ar-w8-confirm-list.md` under the same heading. Summary: 43 of the 49 proposed keys are in `translations.ts` exactly as proposed; 5 are in with different wording (`w8StatusUnreachable`, `w8CaptureRejected`, `w8CiReasonInvalidEmail`, `w8CapturePlaceholder`, `w8CiHelp` — see the confirm-list note for the live text); 1 is still the current MSA text (`w8StatusFrozen`: مغلقة للتطوير. تسجيل الدخول متوقف حاليًا.). All 18 already-fine keys match `translations.ts` exactly. Note: the proposed text in this file writes tanwin as اً in `w8StatusFrozen` (حالياً) and `w8CapturePlaceholder` (مثلاً); live `translations.ts` uses tanwin-then-alef (ًا), as required by `apps/web/src/i18n/arCopy.test.ts`. No wording changed here.

Second pass (2026-12-05, task 214, branch `muse/p3-ar-w8-levantine-review`): Arabic read-through only, no wording changed. Checks: no Eastern Arabic digits anywhere in the file; tanwin is alef-then-tanwin (ًا) in every table row. Correction to the note above: its claim that the proposed text writes tanwin as اً in `w8StatusFrozen` (حالياً) and `w8CapturePlaceholder` (مثلاً) does not match the table rows — lines 18 and 28 already use ًا, and the only اً in the file is inside that note itself, quoting the wrong form. Structural flag: the `w8CiHelp` row has 5 cells against a 4-column header — it holds two Arabic variants (an MSA-ish middle variant and the Levantine one). Live `translations.ts` (HEAD 3211453d) matches the Levantine variant except "الإيميل" reads "البريد الإلكتروني". Unsure sentences (listed, not rewritten): `w8ErrorBody` — "أعد التحميل" is an MSA imperative inside an otherwise Levantine sentence; `w8CapturePending` — "بانتظار مراجعتك" is MSA, Syrian speech would use "ناطر/عم يستنى"; `w8CiHelp` — "الصف الأول عناوين فيها عمود الاسم" reads awkward ("عناوين" plural for a single row); `w8CiReasonLimit` — "وصلت للحد الأقصى" keeps MSA "الحد الأقصى"; `w8RiHelp` — "استخدمه" is an MSA imperative, and "تضمين" is a technical MSA term with no Levantine equivalent (flagged, may be unavoidable); `w8CtNote` — "تعامل مع نصها كبيانات" is formal/MSA register inside a Levantine sentence. Everything else reads naturally for a Syrian reader; registers kept (Levantine proposals stay Levantine, MSA "Current" column stays MSA).

Fourth pass (2026-12-05, task 264, branch `muse/p4-ar-w8-levantine-review`): structure and terms only. Fixed: the `w8CiHelp` row had 5 cells against the 4-column header — removed the middle hybrid variant ("الصف الأول عنوان يحتوي عمود الاسم، واختياريًا البريد والهاتف والملاحظات. حتى 200 صف و200 كيلوبايت."), which matched neither the MSA Current column nor live `translations.ts`; the retained Levantine cell matches live `translations.ts` (HEAD 51f45025, line 924) except "الإيميل" reads "البريد الإلكتروني" there. Checks: no duplicate or contradictory headings (3 headings, all distinct); 67 keys, all unique, 49 + 18 matching the intro and heading counts; no Eastern Arabic digits; tanwin is ًا in every table row (the only اً in the file is inside the first note, quoting the wrong form). Glossary check against `docs/GLOSSARY_AR_EN.md`: محادثة، مهمة، مستند، قائمة الأوامر، تذكّر all match; no term in this file contradicts the glossary. Judgement calls (listed, not changed): `w8CapturePending` — "بانتظار مراجعتك" vs glossary "بانتظار المراجعة" (different string — the glossary term labels a memory-item candidate status, this is a capture message; register already flagged in the second pass); `w8CiHelp` — retained Levantine "الإيميل" vs live "البريد الإلكتروني" (wording, owner's call). None of the lead's do-not-fix items (P9 vs P9.1, ten vs 50-domain matrix, traceability path prefix, root README items 1-7, endpoint-count drift) appear in this file.

## Source: AI-Platform/docs/auth-boot-order.md

## Review notes (2026-12-05)

Clarity pass only; boot order unchanged. Every claim below was checked against
the live code at base commit 68c3855 (file identical on `main` at check time).

- Fixed: the hint-setting list said "(login, register, refresh, Google
  handoff)", but registration does not set `ai_access_token` — `register_account`
  (`POST /api/v1/auth/register`, `apps/api/app/main.py`) returns 201 with only
  ids and never calls `_issue_session`. The cookies (and therefore the hint) are
  set by `_issue_session` for password login, email-code login, and Google
  handoff, and directly by the refresh endpoint. The middleware mechanism itself
  (mirror any `ai_access_token` Set-Cookie) was already correct.
- Fixed: "No hint → skip everything … straight to the login screen" omitted the
  probe — `App.tsx` sends `GET /api/v1/auth/session-state` first when no hint
  exists and only goes to the login screen when the probe reports no session.
  Same correction in the edge-case table (first-ever visit).
- Fixed: "third-party-cookie-blocked browsers never receive the hint cookie at
  all" overstated it — the cookie may exist on the API origin; what matters is
  the web page cannot read it. Reworded to the verified claim.
- Verified, unchanged: `_set_auth_cookies` / `_clear_auth_cookies` live in
  `apps/api/app/main.py` (lines 501/533); hint `Max-Age` is
  `refresh_token_ttl_seconds` (default 2592000s) and `SameSite`/`Secure` come
  from the same settings as the real cookies (`apps/api/app/session_hint_mw.py`,
  `apps/api/app/config.py`); middleware registered with one line in `main.py`
  (line 426); `session-state` is always-200, needs no DB, rotates nothing, and
  lives under `/api/v1/auth/` so the `Path=/api/v1/auth` refresh cookie is sent
  (`apps/api/app/session_state_api.py`); `App.tsx` clears the hint on a 401 but
  not on network errors; `I18nContext` skips the preferences pull with no hint
  (except forced after login); the 401 handler retries once via
  `POST /auth/refresh` (`apps/web/src/api/client.ts`).
- No Arabic wording in this file; `arCopy.test.ts` was read first per the task
  rules (tanwin-then-alef ًا, `sfStep2` has no "(manifest)") — nothing in this
  doc needed it.
- Open item: none for this doc. The lead verifies; no build/test run was done
  (docs only).

Second pass (2026-12-05), re-verified against live `main` at `3211453d`
("MUSE_TASKS: batch 7 (179-228)", 2026-12-05 11:16:22 +03). Every behaviour
below was checked against the code named; no behaviour changed since the
batch-4 pass at `68c3855`.

- Fixed: "they are exactly the browsers holding Bearer tokens" overstated it —
  third-party-cookie-blocked browsers hold stored tokens only once they have
  logged in on that device and localStorage has not been cleared since
  (`AuthScreen.tsx` stores them at password / email-code login, same
  `/auth/session` call, lines 148-152, and at Google exchange, lines 92-94).
  Softened to that verified claim.
- Fixed: the "gate on localStorage only" rejection named the wrong breakage —
  tokens *are* stored at login even where cookies work, so an uncleared
  localStorage gates fine; what breaks is the cleared-localStorage
  cookie-only session, which is the gap the session-state probe closes.
- Verified, unchanged: the three boot 401s — `GET /me` in the `App.tsx` boot
  effect, `GET /users/me/preferences` via `fetchServerPrefs`
  (`apps/web/src/i18n/I18nContext.tsx:13`), `POST /auth/refresh` via
  `tryRefreshSession` on a 401 (`apps/web/src/api/client.ts:191-222, 285-289`);
  the session model (`apps/web/src/api/client.ts:7-16`); `_set_auth_cookies` /
  `_clear_auth_cookies` in `apps/api/app/main.py` (lines 501/533); the hint
  middleware mirroring any `ai_access_token` Set-Cookie
  (`apps/api/app/session_hint_mw.py`), registered at `main.py:426`; hint
  `Max-Age` is `refresh_token_ttl_seconds` (default 2592000s,
  `apps/api/app/config.py:21`) with the same `SameSite`/`Secure` settings as
  the real cookies; hint setters are password login (`main.py:766`),
  email-code login (`main.py:892`) and Google handoff (`main.py:1009, 1066`)
  via `_issue_session`, plus refresh setting cookies directly (`main.py:1321`);
  register still returns 201 with ids only and never calls `_issue_session`
  (`main.py:629-743`); logout clears cookies (`main.py:1369`) and password
  reset does too (`main.py:1524`), so both delete the hint; the no-hint probe
  (`App.tsx:210-220`) sends `GET /api/v1/auth/session-state` and goes to the
  login screen when the probe reports no session — a failed probe (`null`)
  is treated the same way; the probe is always-200, needs no DB and rotates
  nothing, verifying the access or refresh cookie by signature and expiry
  (`apps/api/app/session_state_api.py`), and lives under `/api/v1/auth/` so
  the `Path=/api/v1/auth` refresh cookie is sent (`main.py:514-520`);
  `App.tsx` clears the hint on a 401 (line 231; `apiFetch` throws
  `ApiClientError` 401 after a failed refresh, `client.ts:302-306`) but not
  on network errors (line 236, retry offer only); `I18nContext` skips the
  preferences pull with no hint except forced after login
  (`I18nContext.tsx:90`); the 401 handler retries once via
  `POST /auth/refresh` (`client.ts:285-289, 336-337`).
- Open item: `session_hint_mw.py`'s own module docstring still says the hint
  is set on "(login, register, refresh, Google handoff)" — register sets no
  `ai_access_token`, so that docstring is stale. It is code, not this doc,
  so it is flagged here for the lead, not fixed here. No Arabic wording in
  this file; nothing needed the tanwin-then-alef (ًا) rule. No build/test run
  (docs only).

## Source: AI-Platform/docs/cards/CARD_ADMIN_AR.md

## Review notes (2026-12-05)

- ما تحققت من أي صلاحية بالضبط بتفتح شاشة SOC — الكود بيعرضها لكل مين بيوصل للشاشة من القائمة؛ صلاحية كل لوحة على حدة ما راجعتها.
- أسماء اللوحات التسع بالإنجليزي هي أسماء المكونات من الكود؛ العناوين يلي بيشوفها المستخدم بالعربي بتجي من مفاتيح الترجمة.

## Source: AI-Platform/docs/cards/CARD_AGENTS_AR.md

## Review notes (2026-12-05)

- الكتالوج وعمليات التشغيل نظامان مختلفان: الكتالوج 7 مواصفات ثابتة بالكود، بينما عمليات التشغيل بتشير لتعريفات وكلاء (`agent_definitions`) إلها دورة اعتماد خاصة فيها (إنشاء واعتماد عبر `POST /api/v1/agents/definitions` و`/approve`) — الشاشة ما بتوضّح هالفرق، فممكن القارئ يفكّر إنو عمليات التشغيل هي تشغيلات لعناصر الكتالوج (المصدر: `apps/api/app/main.py` — `list_specialized_agents` و`create_agent_instance`؛ `apps/worker/worker/agents.py` — `AGENT_CATALOG`).
- الشاشة بتعرض من كل وكيل بس الاسم والمسؤولية والحد الأقصى للتكلفة والتعقيد، مع إنو رد الكتالوج فيه كمان الأدوات المسموحة وحد الخطوات والمهلة والتسليم — هالقيم موثقة بالجدول فوق من الكود، مو من الشاشة (المصدر: `apps/worker/worker/agents.py` — `SpecializedAgentSpec.to_dict`؛ `apps/web/src/screens/CoreScreens.tsx` — `AgentsScreen`).
- قائمة عمليات التشغيل ما فيها ترقيم صفحات بالواجهة، والـ API بيرجع افتراضيًا 25 نتيجة (`limit` الافتراضي 25) — إذا كان في أكتر من 25 عملية، العدد اللي بالعنوان واللي بالقائمة ممكن يكون ناقص (المصدر: `apps/api/app/main.py` — `list_agent_instances`؛ `apps/web/src/App.tsx` — `LAZY`).
- التسمية الإنجليزية بالقائمة الجانبية "Specialized Agents" أطول من التسمية العربية "الوكلاء" — فرق تسمية متل اللي انحكى عنه ببطاقات تانية، وما تغيّر هون (المصدر: `apps/web/src/i18n/translations.ts` — `navAgents` بالعربي والإنجليزي).
- بطاقة عمليات التشغيل ما بتبيّن أي عملية لأي وكيل: بتعرض أول 8 أحرف من المعرّف بس، فما في طريقة تعرف من الشاشة أي وكيل شغّال — لازم جدول "وكلائي" أو الـ API (المصدر: `apps/web/src/screens/CoreScreens.tsx` — `AgentsScreen`).

## Source: AI-Platform/docs/cards/CARD_BUDGETS_AR.md

## Review notes (2026-12-05)

- نموذج الحفظ بالواجهة بيبعت الحدين بس؛ حد التنبيه والخطر بيرجعوا للافتراضي 70 و90 عند كل حفظ من الواجهة، لأن الـ API بياخد قيمهم من الطلب (المصدر: `apps/api/app/main.py` — `update_tenant_budget`؛ `packages/contracts/contracts/__init__.py` — `BudgetUpdateRequest`).
- خدمة تحذير الميزانية فيها افتراضي تاني للتنبيه: 80% إذا ما كان في سجل ميزانية أصلًا (المصدر: `apps/api/app/services/budget_warnings.py` — `DEFAULT_WARN_PCT`)، بينما السجل الافتراضي بيحط 70% — الفرق بيأثر بس قبل ما ينعمل أول سجل.

## Source: AI-Platform/docs/cards/CARD_BUDGET_AR.md

## Review notes (2026-12-05)

- المسار اللي انذكر بالمهمة `apps/api/app/budget.py` مو موجود (404 عند الأساس 39aaf91)؛ الملف الصحيح هو `apps/api/app/services/budget.py` — نفس المصدر اللي بتعتمد عليه `CARD_BUDGETS_AR.md`.
- هالبطاقة شبه مكررة مع `docs/cards/CARD_BUDGETS_AR.md`: التنتين بيغطوا نفس الشاشة (`BudgetsUsageScreen`) ونفس الحدود الافتراضية. الفرق هون: تفصيل عناصر الشاشة نفسها (النموذج، التوقع، الرسم البياني، الجدول) وتوضيح إنو عرض الصرف مقابل الحد بالنسبة المئوية موجود ببطاقة المشترك ولوحة الإدارة، مو بنموذج الشاشة الرئيسية.
- نموذج الحفظ بالواجهة بيبعت الحدين بس؛ حد التنبيه والخطر بيرجعوا للافتراضي 70 و90 عند كل حفظ من الواجهة (المصدر: `CARD_BUDGETS_AR.md` — ما أعيد التحقق منه بهالمهمة).
- ربط الشاشة بالمسار من `App.tsx` ما تم التحقق منه بهالمهمة (not verified).

## Source: AI-Platform/docs/cards/CARD_CONVERSATIONS_AR.md

## Review notes (2026-12-05)

- زرّا MD وJSON يظهران على الحاسوب فقط كأزرار مستقلة؛ على الهاتف هما داخل قائمة «مشاركة» الفرعية، وهذا من الكود (`ConvOverflowMenu`) وليس من تجربة هاتف فعلية.
- شارة «بحث موسّع بالذكاء الاصطناعي» تظهر فقط عندما يعيد الخادم الوضع `text+ai`؛ لم أتحقق من سلوك الخادم الحي.
- حدّ 2000 رسالة للتصدير من الخادم مذكور في تعليق الكود (`exportConversation`)؛ لم أتحقق من حدّ الخادم نفسه.

## Source: AI-Platform/docs/cards/CARD_DEVICES_AR.md

## Review notes (2026-12-05)

- حالات الأمر يلي شفتها بالكود: pending_approval، وqueued، وdelivered، وexpired، وrejected (المصدر: `apps/api/app/device_command_policy.py`؛ `apps/web/src/screens/DeviceCommandsPanel.tsx`)؛ ما تأكدت إذا في حالة "مكتمل" منفصلة، لأن الهاتف ما بيستلم الأوامر بعد.
- أمر locate بيطلب من الهاتف يبعت موقعه الحالي؛ ما راجعت كيف بينعرض الموقع بالواجهة.
- مراجعة 2026-12-05 (المهمة 375): اللوحة بتبعت `payload: {}` فاضي — اتأكدت من الكود (`DeviceCommandsPanel.tsx`، السطر 215) ومن تحقق الخادم (`validate_command_payload`، و`queue_command`).
- ملاحظة على صياغة `MASTER_PLAN_FULL_VERSION.md` §9 ("only the ring command can be queued"): الكود بيقبل الحمولة الفاضية لـ ping وsync وlocate كمان (ما بيحتاجوا حقول بالحمولة)، فصياغة الخطة أضيق من الكود؛ القرار عند الليد إذا بدو يعدّل صياغة الخطة أو يقيّد التحقق.

## Source: AI-Platform/docs/cards/CARD_DOCUMENTS_AR.md

## Review notes (2026-12-05)

- نافذة اختيار الملف تقبل أيضًا صورًا وملفات xlsx (قائمة `ATTACH_ACCEPT` في `attachmentsApi.ts`)، لكن رفع المستندات يرفض الصور (`resolveDocMime` يعيد null للصور) برسالة «هالنوع من الملفات مش مدعوم»؛ فالقائمة المعروضة في النافذة أوسع مما يقبله الرفع فعلًا.
- حالة «فشل» لا تعرض سبب الفشل في السطر؛ والكود لا يوفّر زر إعادة فهرسة من القائمة.
- لم أتحقق حيًا من أن المقتطف في نتائج البحث يأتي دائمًا من المستند نفسه؛ الكود يعرض حقل `snippet` كما يعيده الخادم.

## Source: AI-Platform/docs/cards/CARD_INVITES_AR.md

## Review notes (2026-12-05)

- ما لقيت بالواجهة طريقة لتعديل رمز موجود (تغيير عدد الاستخدامات أو إضافة انتهاء) — بس إنشاء وإلغاء.
- الانتهاء من الواجهة غير موجود؛ إذا المالك بده رمز بينتهي، لازم ينعمل عبر الـ API مباشرة.

## Source: AI-Platform/docs/cards/CARD_KNOWLEDGE_AR.md

## Review notes (2026-12-05)

- الشاشة نفسها موثقة أصلًا بملف `docs/cards/CARD_DOCUMENTS_AR.md` (بنفس المكون `KnowledgeScreen`) لكن ببنية أقسام مختلفة عن باقي البطاقات؛ هالملف الجديد بينقل نفس المحتوى لبنية بطاقة `CARD_BUDGETS_AR.md`. إذا كان المقصود بطاقة وحدة لكل شاشة، لازم قرار من الليد: هل `CARD_KNOWLEDGE_AR.md` بيحل محل `CARD_DOCUMENTS_AR.md` أو بيندمج معه، أو بينحذف واحد منهم.
- نافذة اختيار الملف بتقبل أيضًا صورًا وملفات xlsx (قائمة `ATTACH_ACCEPT` في `attachmentsApi.ts`)، لكن رفع المستندات بيرفض الصور (`resolveDocMime` بيرجع null للصور) برسالة "هالنوع من الملفات مش مدعوم"؛ فالقائمة المعروضة بالنافذة أوسع مما بيقبله الرفع فعلًا.
- ملف xlsx بينقبل بالرفع (`DOC_MIME_TYPES` و`DOC_EXT_MIME`) مع أن نص الشاشة (`uploadDocFormats`) ما بيذكره؛ ما تحققت حيًا إذا فهرسة xlsx بتشتغل فعلًا.
- لم أتحقق حيًا من أن المقتطف بنتائج البحث بيجي دائمًا من المستند نفسه؛ الكود بيعرض حقل `snippet` متل ما بيرجعه الخادم.
- البحث بيشمل الذاكرة كمان مو بس المستندات، حسب وصف الـ API ("Hybrid semantic and keyword search across documents and memory")؛ ما تحققت حيًا من نتائج الذاكرة بالواجهة.

## Source: AI-Platform/docs/cards/CARD_MEMORY_AR.md

## Review notes (2026-12-05)

- قائمة التصنيفات الخمسة ثابتة في الكود؛ لا يوجد تصنيف مخصّص يضيفه المستخدم.
- سبب رفض الخادم لذاكرة ما لا يظهر نصّه في التنبيه، بل رسالة عامة فقط؛ هذا من الكود (`memorySaveRejected`).
- لم أتحقق حيًا من أن «تحديد كل المعلّقة» يحدّد المعلّقة من كل الصفحات أم الظاهرة فقط؛ الكود يمرّر العناصر الظاهرة (`visibleMemories`)، فالأرجح الظاهرة فقط.

## Source: AI-Platform/docs/cards/CARD_NOTIFICATIONS_AR.md

## Review notes (2026-12-05)

- في نقطة `POST /notifications/read-all` بتعليم الكل كمقروء بالكود (المصدر: `apps/api/app/main.py`)، بس ما لقيت زر بالواجهة بيعمل هالشي — التعليم من الواجهة إشعار إشعار.
- الملخص اليومي (`daily_digest`) وتحذير الميزانية (`budget_warning`) ما بيظهروا بلوحة التفضيلات — اللوحة بتعرض بس الأنواع الخمسة من `NOTIFICATION_TYPES`؛ تعطيل الملخص اليومي من التفضيلات ما لقيت له طريق بالواجهة، رغم إن الكود بيحكي عنه (المصدر: `apps/api/app/digest_api.py`).

## Source: AI-Platform/docs/cards/CARD_SETTINGS_AR.md

## Review notes (2026-12-05)

- راجعتُ البطاقة في الدفعة 10 (المهمة 377) مقابل الكود عند الأساس `39aaf91`، وصحّحتُ ثلاثة أشياء: الصف المثبّت أسفل القائمة فيه زرّ ثالث هو «الأجهزة والتكاملات» وليس زرّي الإعدادات وحدهما؛ اختيار اللغة والمظهر يُحفظ على الخادم لا على الجهاز فقط؛ وقائمة المستخدم فيها اختصارا اللغة والوضع الليلي. باقي البطاقة كان صحيحًا كما هو.
- مكان زرّي الإعدادات في القائمة المثبّتة أسفل الشريط الجانبي من الكود (`PINNED_NAV`)؛ لم أتحقق من موضعهما على شاشة هاتف فعلية.
- تعليق في `I18nContext.tsx` يذكر أن نبرة الشخصية (`persona_tone`) تُقرأ من شاشة الإعدادات، لكن شاشة «اللغة والمظهر» كما في الكود لا تعرض أي خيار للنبرة؛ لم أتحقق أين تُقرأ، فلا أصفها هنا كإعداد.
- إذا أراد القارئ «شاشة إعدادات» واحدة تجمع كل شيء، فهذا غير موجود أصلًا في التطبيق؛ البطاقة تصف الواقع كما هو ولا تقترح دمجهما.

## Source: AI-Platform/docs/cards/CARD_TASKS_AR.md

## Review notes (2026-12-05)

- النوع والأولوية الافتراضيان للمهمة اليدوية (بحث / 2) من الكود (`manualType` و`manualPriority` في `TasksScreen`)؛ لا يظهران على الشاشة كحقول.
- شريحة الحالة «معلّقة» موجودة في ترجمة الحالات (`statusPending`) لكن لم أتحقق إن كان الخادم يعيد هذه الحالة فعلًا لمهام.
- تحديث كل 3 ثوانٍ يتوقف تلقائيًا عندما لا تبقى مهمة نشطة؛ هذا من الكود (`hasActive`) وليس من مراقبة حيّة.

## Source: AI-Platform/docs/counts-reconciliation.md

## Review notes (2026-12-05)

Task 76, branch `muse/counts-reconciliation-review`, base main 68c3855. Every
number in this file was checked live on 2026-12-05 against
`docs/ops_plan.md`, `docs/FINISH_LINE.md`, `docs/MATRIX_wave34.md`,
`docs/OPEN_ITEMS.md`, `01_Projects/A30_AI_Executive/AI_STATE.md` and
`01_Projects/A30_AI_Executive/AI_READ_FIRST.md` (all HTTP 200 on main).
No numbers, facts or dates in the body were changed. `apps/web/src/i18n/arCopy.test.ts`
was read first; the notes below add no Arabic wording, so no tanwin/sfStep2
rule is engaged.

### Verified live (dated and sourced — no action)

- 52 total (W1 14 + W2 13 + W3 13 + W4 12): `ops_plan.md` wave headers,
  lines 123-126, arithmetic confirmed. Waves 5-8 (13+13+12+10 = 48) also
  confirmed, so 52 + 48 = 100 matches the "100-op list" total.
- AI_STATE.md Counts tally (41 live / 4 partial / 6-7 / 1 unprovable of 51):
  dated 2026-12-03 22:03, detail `docs/MATRIX_wave34.md`, confirmed live.
  41 + 4 + 6 + 1 = 52 and 41 + 4 + 7 + 1 = 53, as stated.
- Partial bucket: W13/W14 partly counted and P09 pending PEM re-probe
  (`MATRIX_wave34.md` lines 6, 11); S14/S15 not wired, S16/S17, P25 retry,
  P26 owner paths, S13 owner paths, owner POST /admin/invites, op-10 retry
  unit-only (`MATRIX_wave34.md` lines 12, 32; `AI_STATE.md` "Failing or not
  verified" section).
- S13/P26 non-owner paths live-probed (`MATRIX_wave34.md` line 6), which
  supports the double-counting diagnosis in problem 3.
- S21 not provable live: dated probe note 2026-12-03 22:02
  (`MATRIX_wave34.md` line 30).
- Merge-policy note: `AI_READ_FIRST.md` line 12 still says "no merge to
  `main` without the owner's explicit OK" — the stale line is confirmed live.

### Numbers that do NOT state a date and/or a source

1. `ops_plan.md` wave counts (W1 14, W2 13, W3 13, W4 12 = 52): sourced to
   `ops_plan.md` but undated in the source — the file contains no 2026 date
   at all (checked live). The 2026-12-04 date in this file's header is the
   review's date, not the source's.
2. `ops_plan.md` line 134, "W1-W3 first (41 ops)": undated, unsourced, and
   contradicts the same file's headers (14 + 13 + 13 = 40, not 41). New
   finding: the "41" also matches the 41-live figure, so the coincidence
   needs the lead's eye; it is not asserted here that either 41 is wrong.
3. `FINISH_LINE.md` item 4 body, "Today 40 live, 3 partial, 8 built but
   not counted": no date of its own (file date 2026-12-03 only), no source
   cited — and it conflicts with the same file's own 2026-12-03 ~23:10
   update banner (41 / 4 / 6-7 / 1). New finding; this file does not
   mention the item-4 body tally. 40 + 3 + 8 = 51, so the body tally sums
   to the stated total while the banner tally does not.
4. `FINISH_LINE.md` update banner tally (2026-12-03 ~23:10: 41 live / 4
   partial / 6-7 / 1 unprovable of 51): dated, but cites no source — no
   matrix or probe-log reference.
5. `OPEN_ITEMS.md` item 4 bucket list (S14, S15, S16, S17, P25 retry,
   P26 owner, S13 owner, owner POST /admin/invites, op 10 retry): the item
   carries no date. Other items in the same file are dated (items 6-7),
   so this one is the undated exception.
6. Corrected formulation's "41 live-probed" as re-presented in this
   2026-12-04 review: no fresh probe date — it reuses the AI_STATE tally
   of 2026-12-03 22:03, a day older than the review, and `AI_STATE.md`'s
   2026-12-05 ~03:30 update does not restate counts.
7. Branch names `wave7-s14-s15-scope-wiring` and
   `docs-s08-role-change-route`: no dates, and existence could not be
   verified live (GitHub branches API returned 403 on 2026-12-05).
   Unverified, not disproven.
8. "W16?" as the 4th partial: unsourced guess, already marked OPEN above —
   and the checked source rules it out: `MATRIX_wave34.md` line 7 lists
   W16 (Tasks, Memory, Documents) under Live PASS. The 4th partial
   remains unidentified; W16 is not it.
9. The "51" cap premise itself: no date or source for the cap decision in
   any checked doc (`ops_plan.md`, `AI_STATE.md`, `FINISH_LINE.md`,
   `MATRIX_wave34.md`) — the cap is asserted, never sourced.
10. Merge-policy grant times (2026-12-03 ~22:20, ~20:37/20:47): dated, but
    the source given is "his channel" with no message reference — not
    checkable from the repo. The stale `AI_READ_FIRST.md` line itself is
    verified (see above); the grant is not disputed, only unverifiable
    from repo sources.

### Open items (carried from the body, plus new)

- Name the 4th partial op from the probe log (W13, W14, P09 are 3 of 4;
  W16 is ruled out — see item 8 above).
- Confirm which op the "51" cap removed from waves 1-4, or adopt 52
  everywhere (body open item 2, unchanged).
- Reconcile `FINISH_LINE.md` item 4 body (40/3/8) with its own update
  banner (41/4/6-7/1) — new, for the lead.
- Date the `ops_plan.md` wave counts or cite a dated source for them
  (items 1-2 above); date `OPEN_ITEMS.md` item 4 (item 5 above).

### Task 215 second pass (branch `muse/p3-counts-reconciliation`, base main 3211453d, checked 2026-12-05)

Re-checked every number and date in the body live on main
(3211453d): `docs/ops_plan.md`, `docs/FINISH_LINE.md`,
`docs/MATRIX_wave34.md`, `docs/OPEN_ITEMS.md`,
`01_Projects/A30_AI_Executive/AI_STATE.md` and
`01_Projects/A30_AI_Executive/AI_READ_FIRST.md` (all HTTP 200 on
raw.githubusercontent.com). No body numbers, facts or dates were
changed. No Arabic wording added, so no tanwin/sfStep2 rule is
engaged.

#### Sums recomputed — all as stated

- W1-W4: 14 + 13 + 13 + 12 = 52 (`ops_plan.md` lines 123-126).
  W5-W8: 13 + 13 + 12 + 10 = 48 (lines 127-130). 52 + 48 = 100,
  matching the "100-op list" total.
- AI_STATE Counts tally (`AI_STATE.md` line 33, dated 2026-12-03
  22:03): 41 + 4 + 6 + 1 = 52 and 41 + 4 + 7 + 1 = 53, as stated.
- Corrected formulation: 41 + 4 + 7 = 52, as stated.
- FINISH_LINE item 4 body: 40 + 3 + 8 = 51, as stated.
- W1-W3 headers: 14 + 13 + 13 = 40, not the 41 in `ops_plan.md`
  line 134 ("W1-W3 first (41 ops)") — conflict from task 76 stands.
- FINISH_LINE item 11 "48 ops" for waves 5-8 matches the
  recomputed 48 above.

#### Dates re-verified live

- AI_STATE tally date 2026-12-03 22:03 (`AI_STATE.md` line 33).
- MATRIX probe note 2026-12-03 22:02 (`MATRIX_wave34.md` line 27).
- FINISH_LINE banner 2026-12-03 ~23:10 (line 3) and file date
  2026-12-03 (line 5). AI_STATE's 2026-12-05 ~03:30 update
  (line 3) still does not restate counts.
- No percentage appears anywhere in this file.

#### New conflicts found (second pass — for the lead, body unchanged)

1. S08 is no longer "no route": `MATRIX_wave34.md` "Update
   2026-12-04 (prod 3150ecc8)" records "PASS live: s08 owner-only
   role route (non-owner 403 ..., logged-out 401)". The corrected
   formulation still lists S08 among the 7 not live-counted. If the
   lead counts that probe as live, the 7-bucket becomes 6 and
   41 + 4 + 7 = 52 no longer holds as written.
2. S21 is no longer wholly unprovable: the same 2026-12-04 MATRIX
   update records "11 bad logins on a fake address give 429 with
   Retry-After ... (S21 now has a live count for the login route
   only)". The "1 not provable live" bucket (folded into the 7 as
   S21) needs the lead's call — S21 may now be partial instead.
3. W14 rendered check: MATRIX "Update 2026-12-04 13:32 (prod
   b814d162)" records "W14 login error rendered in AR and EN".
   The file still describes W14 as "code table served, not
   rendered-verified" (one of the 3 named partials). OPEN_ITEMS.md
   item 6 already records this as DONE 2026-12-04 on b814d162;
   AI_STATE.md's 2026-12-04 ~01:55 block still calls W14 partial
   (it predates the 13:32 update) and its 2026-12-05 ~03:30 block
   does not mention W14. Whether W14 stays partial is the lead's
   call; the 4th partial is still unidentified and W16 is still
   ruled out (MATRIX line 7 lists W16 under Live PASS).

#### Still open / unverified (carried)

- Branch names `wave7-s14-s15-scope-wiring` and
  `docs-s08-role-change-route`: existence still not verified live
  (GitHub API rate-limited on 2026-12-05). Unverified, not
  disproven. Note: finding 1 above makes the S08 branch claim
  partly moot — the route now exists on main.
- The "51" cap premise: still no date or source in any checked doc.
- Merge-policy grant times (2026-12-03 ~22:20, ~20:37/20:47):
  still unverifiable from repo sources; the stale
  `AI_READ_FIRST.md` line 12 is still confirmed live.
- `OPEN_ITEMS.md` item 4 still carries no date; items 6-7 in the
  same file are dated.

## Source: AI-Platform/docs/design-s08-role-change-route.md

## Review notes (2026-12-05)

Checked against live main 3211453d (2026-12-05). This doc is a 2026-12-04 proposal; the route has since been built, and the route and role names below have drifted from the code.

1. Role list is wrong. The doc says the body role is "one of owner, admin, operator, developer, viewer (Role enum)". The live `Role` enum (`packages/domain/domain/__init__.py`) is owner, admin, operator, developer, reviewer, member — there is no `viewer`, and `reviewer` and `member` are missing from the doc. The `MembershipRoleChangeRequest` contract comment and the route's `_ROLE_RANK` table agree on the six values.
2. "Nothing here is built yet" / "There is no route" is stale. The route exists: `apps/api/app/member_roles_api.py` implements `PATCH /api/v1/tenants/{tenant_id}/members/{user_id}/role`, imported and registered in `apps/api/app/main.py` (lines 128, 5748). The contract `MembershipRoleChangeRequest` exists in `packages/contracts/contracts/__init__.py`, and the route is pinned by `tests/unit/test_member_roles_route_s08.py` (7 tests).
3. The guard is not the proposed `member:write`. No `member:write` permission exists in `ROLE_PERMISSIONS` (`packages/policies/policies/__init__.py`). The built route guards with `require_tier("super_admin")` plus the lockdown allowlist (`_require_owner_allowlist`), so role management is platform-owner-only. Open question 1 is therefore answered in code as owner-only, not as tenant-owner/admin delegation.
4. Open question 2 is answered in code as recommended: on demotion the route revokes the target's refresh families in the same transaction (`sessions_api.revoke_all_for_user_conn`, audit action `member.role_changed.demotion_revoke`); a revoke failure rolls the role change back. Pinned by route tests 02 and 07. The live 200 response also carries `demoted` and `sessions_revoked`, which the doc's response shape does not show.
5. Open question 3 is answered in code: `tiers.py::set_access_tier` now bumps `users.token_version` on tier revocation (comment cites "S08 (Ali, 2026-12-04)"), so the "Related gap" section is closed, not open. Pinned by `tests/unit/test_tier_revoke_ver_s08.py`.
6. Still accurate, verified live: `app/roles.py::set_membership_role` bumps `token_version` in the same transaction, audits `member.role_changed` with old/new role, returns `None` on no-op, raises `ValueError` on unknown role and `LookupError` with no active membership; `deps.get_current_context` rejects a stale `ver` claim with 401; `test_role_change_ver_s08.py` pins this with exactly two tests; `sessions_api.revoke_all_for_user_conn` is the helper S07 sign-out-everywhere uses.

## Source: AI-Platform/docs/dev/ANDROID_BUILD_GUIDE.md

## Review notes (2026-12-05)

- The Gradle wrapper was added after this page was first written (see the wrapper section). A build through it has not been run yet.
- No build was run in this worktree (no JDK/Android SDK here), so the commands above are taken from the README and the workflow files, not from an observed successful build.
- The manifest permission list is taken from the verified review notes already in `apps/android/README.md`, not from a fresh read of `AndroidManifest.xml` line by line; the FCM plugin claim was checked against the `plugins` block in `app/build.gradle.kts`.
- The free Render host sleeps when idle, so the first load or first API reply on the phone can take up to about a minute; that is the host, not the APK. Source: `docs/ANDROID_INSTALL.md`.

## Source: AI-Platform/docs/dev/API_ERROR_CODES.md

## Review notes (2026-12-05)

- The table was built by grepping `ApiError(`, `error_response(code=`, and
  the status map in `apps/api/app/` at base commit `a0ebc176`. Codes raised
  only inside `packages/` or the worker were not surveyed; if a code exists
  there, it is missing from this table.
- "First seen" is the first occurrence in an alphabetical file scan, not
  necessarily the most important use. Counts (for example `NOT_FOUND` 87
  times, `CONFLICT` 56, `VALIDATION_ERROR` 66) were counted the same way and
  will drift as code changes.
- No live check was done: the codes above are as written in the code, not as
  observed from the live API.
- The device-command allowlist behind `COMMAND_NOT_ALLOWED` is 17 kinds at
  the lead's 2026-12-05 note (13 plus vibrate, clipboard_set, open_url,
  ring); the list itself was not re-verified in this task.

## Source: AI-Platform/docs/dev/AUTH_FLOW_OVERVIEW.md

## Review notes (2026-12-05)

- Sources checked at base `64bee44` (`aliwakkaf103-collab/My-workspace`,
  platform root
  `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`):
  `apps/api/app/main.py` (auth endpoints, `_set_auth_cookies`,
  `_clear_auth_cookies`, `_issue_session`, `refresh_session`,
  `logout_session`, `register_account`, `create_session`,
  `verify_email_code`, `google_signin_redirect`,
  `google_signin_exchange`, `google_signin_callback`,
  `confirm_password_reset`); `apps/api/app/security.py`
  (`create_access_token`, `decode_access_token`,
  `generate_refresh_token`, `decode_refresh_token`,
  `generate_csrf_token`); `apps/api/app/deps.py`
  (`get_current_context`, `verify_csrf_if_cookie_auth`);
  `apps/api/app/config.py` (TTL defaults, cookie flags);
  `apps/api/app/session_hint_mw.py`;
  `apps/api/app/session_state_api.py`;
  `apps/api/app/sessions_api.py` (list / revoke-one / logout-all /
  password-change); `apps/api/app/services/google_signin.py`
  (`STATE_TTL_SECONDS` only);
  `apps/web/src/screens/AuthScreen.tsx` (all three modes, Google
  exchange on mount, token storage); `apps/web/src/api/client.ts`
  (`storeAuthTokens`, `hasSessionHint`, `tryRefreshSession`, `apiFetch`
  401 handling); `apps/web/src/App.tsx` (boot effect, lines 200-240);
  `apps/web/src/api/sessionExpiry.ts`; `docs/auth-boot-order.md`.
  The GitHub tree listing at `64bee44` was also scanned for
  session/cookie/auth files; the only additional session surface found
  was `apps/api/app/sessions_api.py`, covered above.
- Verified, unchanged from `docs/auth-boot-order.md`: registration sets
  no cookies and no session-hint; `_set_auth_cookies` /
  `_clear_auth_cookies` live in `main.py` (lines 501/533); the hint
  `Max-Age` is the refresh-token TTL; the `session-state` probe is
  always-200, needs no database and rotates nothing.
- Checked while writing: the Google hand-off ticket is stored in the
  `email_login_codes` table but with a 2-minute expiry (`main.py:983`),
  not the 10 minutes used for email sign-in and registration codes;
  the expiry table above reflects that.
- Not verified: the exact numeric rate limits on the auth endpoints
  (the limiters are read in `main.py:391` and at each endpoint, but the
  configured values live in the limiter definitions, which were not
  read); Android token storage (`apps/android/.../data/security/TokenStore.kt`
  exists in the tree but was not read); whether any native/mobile client
  other than the web app calls the email-code sign-in endpoints.
- No multi-factor step was found in the checked sources: the `users`
  table has an `mfa_enabled` column and `GET /api/v1/me` returns it
  (`main.py:1533`), but no MFA challenge or enrolment endpoint exists in
  `main.py`. Do not describe MFA as part of sign-in.
- Open items for the lead: (1) the `session_hint_mw.py` module
  docstring still says the hint is set on "(login, register, refresh,
  Google handoff)" although registration sets no `ai_access_token` —
  already flagged in `docs/auth-boot-order.md`, still stale in code;
  (2) email-code sign-in is server-ready but the web login screen does
  not offer it — confirm whether that is intentional or a missing UI
  path; (3) the web stores bearer tokens in localStorage by design
  (`client.ts:7-16` names the XSS trade-off) — no change proposed here,
  recorded so the trade-off stays visible.
- No Arabic wording in this file. No build or test run was done (docs
  only).

## Source: AI-Platform/docs/dev/CI_WORKFLOW_MAP.md

## Review notes (2026-12-05)

- This map comes from reading the 13 workflow files in `.github/workflows/` at base commit `a0ebc176`. No workflow was run here, so the "what it checks" column describes what the files say, not an observed green run.
- The weekly backup and weekly digest schedules are commented out in their files; whether they are meant to run on a schedule (for example from Render or another scheduler) was not verified — the files themselves say nothing about it.
- The uptime monitor's 05:23 UTC cron is taken from the file; whether the live service is actually up at that time was not checked here.

## Source: AI-Platform/docs/dev/COPY_RULES.md

## Review notes (2026-12-05)

- The 969-key count was counted from `translations.ts` at base commit
  `a0ebc176`; it will change as keys are added or removed.
- The tests were read, not run in this worktree, so the test command is as
  documented in `apps/web/package.json`, not as executed here.
- This page covers only the tests found in `apps/web/src/i18n/` and the
  offline-queue copy test. Other test files may pin individual strings (for
  example screen tests); they were not surveyed here, so this page is not a
  complete list of every string assertion in the app.

## Source: AI-Platform/docs/dev/DB_TABLES_OVERVIEW.md

## Review notes (2026-12-05)

- The count of 54 tables comes from counting `CREATE TABLE` statements in the migration files; it was not checked against a live database, so a table could in principle differ on a real deployment.
- `invite_codes` migration `0032` (invite tier) was not read in detail; the paragraph above covers only what `0014` creates.
- The `agent_instances` and `tasks` column lists in the base SQL file contain repeated entries in the source text; the paragraphs above list each column once and may miss a column that only appears in a repeated block.
- RLS coverage is stated only where a migration was read; not every table's RLS state was verified one by one.

## Source: AI-Platform/docs/dev/DEPLOY_CHECKLIST.md

## Review notes (2026-12-05)

- The live URLs and endpoints above were last live-checked 2026-12-05 in the
  runbooks' own review notes (web 200, `/api/v1/livez` 200, `/api/v1/readyz`
  200, `/api/v1/public/status` 200). They were not re-checked from this
  worktree; a fresh check is one `curl` each if the deploy looks wrong.
- `docs/OPERATIONS_RUNBOOK.md` deliberately names no hostnames or service
  ids (the repository is public); the URLs and service names here come from
  `docs/RUNBOOK_QUICKSTART.md`, `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`, and
  `render.yaml` instead.
- The service ids (`srv-...`) for the deploy command live only in the hosting
  dashboard; they are not in the repo, so this page cannot list them.
- A fresh-host (non-Render) deploy is a different path — Docker Compose on a
  self-hosted host with gVisor — and is covered in
  `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`, sections 1-2, not here.

## Source: AI-Platform/docs/dev/ENV_VARS_REFERENCE.md

## Review notes (2026-12-05)

- `render.yaml` declares 23 keys for the API service and every one of them
  is read by the code, so `scripts/check_env_drift.py --strict` should pass
  on the declared-but-unread side at base `64bee44`; the drift is in the
  other direction — of the roughly 110 distinct variable names the code
  reads (plus the two dynamic `ROUTE_LIMIT_<NAME>_PER_MINUTE` and
  `A30_MEMORY_MIN_CONFIDENCE_<CATEGORY>` patterns), 87 are not declared in
  `render.yaml` and 74 are set nowhere in `render.yaml`, either
  `.env.example`, or either compose file. Most have safe defaults.
- The web service has no `envVars` in `render.yaml`, so the three `VITE_`
  variables and the Cloudflare `API_ORIGIN` binding depend on dashboard
  settings that are not in the repo and could not be verified here.
- Two different Google OAuth pairs exist: `GOOGLE_OAUTH_CLIENT_ID` /
  `GOOGLE_OAUTH_CLIENT_SECRET` (OAuth connect flow and Gmail token refresh)
  and `GOOGLE_SIGNIN_CLIENT_ID` / `GOOGLE_SIGNIN_CLIENT_SECRET` (Google
  sign-in); they are read in different places and neither pair is set in
  `render.yaml` or `.env.example`.
- Two different sender addresses exist: `SMTP_FROM_EMAIL` (password-reset
  mail, `email.py`) and `A30_MAIL_FROM` (transactional mail and the weekly
  digest fallback, `transactional_mail.py`); only the first is set in
  `render.yaml`.
- `DATABASE_URL` has two lives: a local SQLite default in `config.py` for
  development, and a value built at startup by `render_entrypoint.py` from
  the Render database bindings; the entrypoint overwrites `os.environ`.
- `APP_SECRET_KEY` is both the session/token secret and the fallback key
  material for `OAUTH_TOKEN_ENCRYPTION_KEY` (`crypto_vault.py:13`).
- `MODEL_PROVIDER=gemini` is set in `render.yaml`, but `GEMINI_API_KEY`
  itself is `sync: false`, so the provider setting is useless until the key
  is added in the Render dashboard.
- `A30_MONITORS_ENABLED` and `A30_SUPERVISOR_SCAN_ENABLED` both default to
  off, so the worker's monitor and supervisor loops do not run unless an
  operator turns them on.

## Source: AI-Platform/docs/dev/FLOW_APPROVALS.md

## Review notes (2026-12-05)

- The 24-hour expiry is the same for task approvals and SOC approvals; there
  is no per-risk or per-action timeout in the code read.
- `expire_pending_approvals` exists but has no production caller (see §5);
  expiry today depends on a decision attempt.
- The web UI sends `reason` = the decision value itself, so the stored
  decision reason carries no human-written explanation.
- Not verified: whether any caller of `expire_pending_approvals` exists
  outside `apps/api/app/main.py` and `apps/worker/worker/main.py` (those two
  files were checked and contain none); the full repo was not searched.
- Not verified: the live behaviour of the inbox and card (read from source
  only; no run or render was performed).

## Source: AI-Platform/docs/dev/FLOW_CHAT_MESSAGE.md

## Review notes (2026-12-05)

- The worker files named in the task brief (`agents.py`, `queue.py`,
  `run_timeline.py`) are all task-execution machinery, not chat machinery.
  The doc says so explicitly in section 4 so a reader does not assume a
  queued/async reply path exists.
- `maybe_autotitle` and `tracked_generate`/`flush_usage` live in other
  modules (`app/auto_title.py`, `app/usage_purpose.py`), not in `main.py`;
  both were checked and are cited with their file.
- Not verified: the exact model/provider chosen by `ModelRouter` for
  `chat_reply` at runtime (provider discovery is env-driven; the router code
  itself was not read for this task). Not verified: whether
  `recall_memories` / `hybrid_knowledge_search` are defined in `main.py` or
  imported helpers — only their call sites and arguments were checked.
- Open item for the lead: confirm the doc's claim that no chat path enqueues
  work — the check was a read of `post_message` and the three worker files;
  a grep across the whole API for other chat send paths was not done.

## Source: AI-Platform/docs/dev/FLOW_DOCUMENT_UPLOAD.md

## Review notes (2026-12-05)

- The upload is synchronous: a large document holds the HTTP request
  open through extraction and embedding. There is no queue, no retry
  and no background worker picking the job up, even though the
  processing module lives under `apps/worker/`.
- The original file bytes are not stored. Only the extracted chunks and
  their embeddings are kept, plus the recorded `storage_key`, checksum
  and metadata. Re-upload is the only way back to the original bytes.
- `process_document_bytes` validates the bytes a second time (the API
  already called `validate_uploaded_bytes` before registering the row),
  so a document can be registered as `pending` and then fail validation
  again during processing and end up `failed`.
- The XLSX fallback silently stores a placeholder chunk
  (`"[XLSX extracted without openpyxl]"`) when `openpyxl` is missing,
  instead of failing the upload.
- Every stored chunk is flagged `untrusted_content: true`, and search
  results carry that flag to the UI, which shows an "untrusted" badge.

## Source: AI-Platform/docs/dev/FLOW_TASK_LIFECYCLE.md

## Review notes (2026-12-05)

- The worker's claim loop accepts tasks in `running` and `retrying` as
  claimable, not only `pending`/`queued` — this is how retries and
  lock-recovery re-enter execution, but it means a `running` task with an
  expired lease can be picked up by a second worker pass.
- `POST /api/v1/tasks/plan` returns a status (`pending_approval` /
  `blocked` / `pending`) that describes the plan, while the parent row is
  only later moved to `pending_approval` by `create_gate` — callers
  reading the row immediately after creation may briefly see `pending`.
- The `failed` → `queued` transition in the table is not used by the retry
  endpoint, which resets to `pending` instead; no writer of
  `failed` → `queued` was found in the checked sources.
- The Redis queue and the database claim path are two parallel mechanisms:
  unblocking enqueues to Redis, but execution claims from the database, so
  the Redis sorted set is effectively write-only in the checked code.

## Source: AI-Platform/docs/dev/GLOSSARY_DEV_EN.md

## Review notes (2026-12-05)

- Terms were taken only from files fetched at base `64bee44` (listed in the table); nothing was copied from memory or from another batch's working files.
- `docs/GLOSSARY_AR_EN.md` already defines "Workspace / tenant" for users; this page keeps the same meaning and adds the code-level definition (`tenants` table, `tenant_id`, RLS).
- ADR-0002 is still worded as a proposal ("القرار المقترح", "لم يُعتمد رسميًا بعد") while its tiers are already implemented and tested (S12/S13 live PASS, S16/S17 unit-only per the ADR's own review notes); the tier row above describes the code as it is, not the ADR's adoption status.

## Source: AI-Platform/docs/dev/HOWTO_ADD_A_COPY_KEY.md

## Review notes (2026-12-05)

- The 969-key count was counted from the file at base commit `a0ebc176`; it will change as keys are added or removed.
- The tests were read, not run in this worktree, so the test commands above are as documented in `apps/web/package.json`, not as executed here.
- The placeholder mechanism (`{n}` and friends) is a plain string convention in `translations.ts`; no formatting helper was checked in this task, so a key with a placeholder the UI never fills in would show the braces literally. That was not verified.

## Source: AI-Platform/docs/dev/HOWTO_MIGRATIONS.md

## Review notes (2026-12-05)

- `alembic` itself is not installed in this worktree's environment, so `alembic heads` / `alembic current` were not run here; the one-head claim rests on the dry-run script (run above: 39 migrations, 0 problems) and a direct read of every file's `revision` / `down_revision`.
- The `upgrade head` / `downgrade -1` round-trip for a new migration was not run here (no PostgreSQL in this environment); it is stated as the step to run, not as a tested result.
- `docs/DATA_SAFETY.md` says the chain was verified up to `0037` on real PostgreSQL 16; `0038` and `0039` are index-only changes and are covered by the static check above, not by a live run recorded here.

## Source: AI-Platform/docs/dev/PROBE_SCRIPTS_GUIDE.md

## Review notes (2026-12-05)

- The probes were read, not run, in this worktree: no probe was executed here, so no PASS/FAIL result is claimed. The `tools/probes/README.md` coverage map lists 17 probes; this page also covers the 9 files the README does not list (`b2`, `b3`, `fab-pos`, `fc`, `mock-dialogs`, `mock-render`, `mock-shots`, `ov`, `pg`, `rv`) because the README's "run all" loop executes every `*.mjs` except `lib.mjs`, including them.
- Small mismatch to flag: `tools/probes/README.md` says the palette opens with Ctrl+K, but `command-palette.mjs` opens it with Ctrl+Shift+K. The page follows the script.
- `pg.mjs` points at a public GitHub Pages URL; whether that site is still live was not checked here.
- `w28-upload-progress.mjs` seeds a project when uploads need one; the README says the probe cleans up the document it creates, and that claim was not re-verified by running it.

## Source: AI-Platform/docs/dev/REPO_MAP.md

## Review notes (2026-12-05)

- Sources checked (all at base `64bee44`, read live 2026-12-05): the platform
  root tree page (rendered only the README, not the folder table — see below),
  and one tree page per folder: `apps/`, `apps/api/`, `apps/web/`,
  `apps/worker/`, `apps/android/`, `apps/skill_runner/`, `packages/`,
  `packages/domain/`, `packages/contracts/`, `packages/policies/`,
  `packages/providers/`, `docs/`, `docs/dev/`, `migrations/`,
  `migrations/versions/`, `infra/`, `infra/containers/`,
  `infra/monitoring/`, `infra/nginx/`, `infra/scripts/`, `scripts/`,
  `tests/`. Counts verified from those listings: `migrations/versions/` 39
  files, `scripts/` 35 files plus `githooks/`, `docs/dev/` 10 files.
- Top-level completeness: because the platform-root tree page rendered only
  the README and not its folder table, the top-level list was built by
  confirming each candidate folder with its own tree page, starting from the
  folders named in the platform README's structure section (`apps`,
  `packages`, `migrations`, `infra`) plus the folders it references
  elsewhere (`docs`, `scripts`, `tests`). Two further candidates were
  checked and do not exist at this base: `certs/` and `.github/` both
  returned 404. No other top-level folder was found; if a folder exists that
  neither the README nor these checks name, it is not listed here.
- Not verified: `infra/backup/` exists (shown in the `infra/` listing) but its
  own tree page returned no readable text, so its contents are not described.
  `migrations/sql/` was not opened, so only its name is listed.
- Not repeated as verified fact: the platform README's own Review notes
  (2026-12-05) flag the labels "policy gate L1–L5" and "CloudEvents Outbox"
  as not found in the code checked there, so this map describes the worker
  and the Outbox only in the terms the README's review notes confirmed.
- `docs/dev/REPO_MAP.md` did not exist at this base (the `docs/dev/` listing
  shows 10 other files); this page is new.

## Source: AI-Platform/docs/dev/SETTINGS_REFERENCE.md

## Review notes (2026-12-05)

- The list was built by grepping `os.getenv` / `os.environ` in `apps/api/`
  and `packages/` at base commit `a0ebc176`. Settings read only by scripts,
  the web app, or the Android app are not listed, except for the "Not API
  settings" section above.
- "Read at" is the first place found, not the only place: `APP_ENV`,
  `APP_SECRET_KEY`, `DATABASE_URL`, and `MODEL_PROVIDER` are read in several
  files.
- No values are given anywhere in this page, including defaults. Defaults
  live in the code next to each `os.getenv` call and in `.env.example`; read
  them there, and never copy a real value into a document.
- `GOOGLE_OAUTH_CLIENT_ID` (account linking) and `GOOGLE_SIGNIN_CLIENT_ID`
  (sign-in with Google) are two different client ids; do not merge them.
- `A30_MAIL_FROM` was verified only as the digest recipient fallback
  (`apps/api/app/services/security_digest.py:107`); if it is also used as a
  mail sender elsewhere, that use is not recorded here.

## Source: AI-Platform/docs/dev/TEST_SUITE_MAP.md

## Review notes (2026-12-05)

- Counts in this page come from the repository tree at base `64bee44`
  (GitHub API recursive tree) and the files listed under Sources below.
  They were not re-counted from a checkout, and no test was run while
  writing this page.
- The `validation-gate` job needs all five heavy jobs but has no
  `if: always()` clause, so when `android-build` is skipped (no Android
  change in the pull request) the gate job itself is skipped too, rather
  than reporting green. That is the workflow as written; whether the lead
  wants `if: always()` plus a result check is an open item for the lead.
- The manual-only comments in `a30-isolated-tests.yml` and
  `a30-postgres-tests.yml` say a new always-on check would gate Render's
  `autoDeployTrigger=checksPass`. Whether that Render setting is actually
  enabled was not verified; it is stated here only as the workflows'
  own reason.
- The claim that the instrumented `WebLoginTest` runs on physical-device
  Firebase runs is taken from the comment in `a30-android-apk.yml` and
  the `docs/android-login-test.md` reference inside it; that doc was not
  read while writing this page.
- `tests/load/locustfile.py` was not read in full; only its existence,
  its filename, and the absence of any Locust invocation in the workflows
  were checked. How it is meant to be run (target, users, duration) is
  not documented here.
- No pytest configuration file exists, so there is no configured
  `testpaths`, marker, or `-p no:cacheprovider` default; the local
  `pre_push_gate.sh` passes `-p no:cacheprovider` explicitly, and CI
  passes explicit test paths. If a `pytest.ini` or `pyproject.toml` is
  added later, this page's "no config" statement needs updating.

## Source: AI-Platform/docs/dev/android/DevicePoller.md

## Review notes (2026-12-05)

- Claims checked against `DevicePoller.kt` at base `35575ad`; caller checked
  against `PhoneControlService.kt` and `PhoneControlSection.kt` at the same
  base; tests read from `DevicePollerTest.kt` and `Fakes.kt` at the same base.
- `PollOutcome` / `ResultOutcome` and the `DeviceApiClient` mappings (HTTP
  status → outcome) live in other files (`Models.kt`, `DeviceApiClient.kt`)
  and were not read for this page; nothing about them is claimed here beyond
  what `DevicePoller.kt` and its test show.
- The test-folder listing could not be verified: the GitHub API was
  rate-limited and a web listing fetch failed (429). `Fakes.kt` was found by
  direct fetch; other test files in that folder, if any, were not listed.
- No other caller of `DevicePoller` was found: the only construction site
  checked is `PhoneControlService.onStartCommand`. A repo-wide search was not
  possible (GitHub code search needs auth; API rate-limited).
- Tests were read, never run; no test result is claimed.

## Source: AI-Platform/docs/dev/screens/AuthScreen.md

## Review notes (2026-12-05)

- Sources read at base `64bee44`: `apps/web/src/screens/AuthScreen.tsx` (369 lines,
  full file), `apps/web/src/i18n/translations.ts` (key-existence check for all 44
  keys used; values spot-checked), `apps/web/src/api/sessionExpiry.ts`
  (`SESSION_EXPIRED_COPY`, full file, 20 lines), the GitHub tree at `64bee44` for
  `apps/web/src/screens/` and `apps/web/tests/`, and the `describe`/`it` headers of
  the eight test files listed above (plus `googleNonce.test.ts` and
  `safeNav.test.ts`).
- **Not verified**: no test was run for this page; server-side behaviour of the
  `/auth/*` endpoints (rate limits, lockout, token expiry, email delivery) was not
  read; whether every translation value is correct Arabic/English was not checked
  (only key existence for all keys, values for a few); the `WakingHint`, `Card`,
  `Button`, `StateBanner`, `SkipLink` and `LangToggleLabel` components were not read
  beyond their use in this file.
- Open items for the lead: confirm the server-side contract for `/auth/session`,
  `/auth/register`, `/auth/register/code`, `/auth/password-reset/*` and
  `/auth/google/*` (what the API actually enforces, so this page can state it);
  confirm whether the reset-request endpoint really sends a link only "if the
  account is registered" as `authResetNotice` says; decide whether the Google
  sign-in hiding in the Android wrapper is still v1-correct.

## Source: AI-Platform/docs/dev/screens/ConversationsScreen.md

## Review notes (2026-12-05)

- Translation keys used by this screen (71, all present in
  `translations.ts` at base `64bee44`):
  `attachmentEmpty`, `attachmentTooLarge`, `attachmentTooManyImages`,
  `attachmentUnsupported`, `back`, `cancel`, `clearSearch`,
  `composerHint`, `confirm`, `confirmDeleteMsg`,
  `confirmSensitiveTitle`, `convMoreActions`, `copiedMsg`,
  `copyFailedMsg`, `copyMessage`, `copyTranscript`, `dayToday`,
  `dayYesterday`, `delete`, `dismissBanner`, `dismissFailed`,
  `downloadTranscript`, `draftBadge`, `draftPrefix`, `dropFilesHint`,
  `exportConvJson`, `exportConvMd`, `exportFailed`,
  `loadMessagesFailed`, `loadingData`, `makeSkill`, `makeSkillBusy`,
  `messageActions`, `messageLog`, `messagePlaceholder`, `newChat`,
  `newMessagesBelow`, `noConversations`, `noResults`, `pinConv`,
  `pinnedConv`, `renameConv`, `retryLoad`, `retrySend`, `rowMenu`,
  `save`, `scrollToLatest`, `searchConvs`, `searchExpanded`,
  `searchInConv`, `searchMatches`, `selectProjectFirst`, `send`,
  `sendFailed`, `senderA30`, `senderYou`, `share`, `showLess`,
  `showMore`, `sourceDoc`, `sourceMemory`, `sourcesLabel`,
  `startChatHint`, `toggleFullTime`, `typingDots`, `unpinConv`,
  `unreadLabel`, `unreadMessages`, `youPrefix`.
  Spot-checked values: `send` is "إرسال" / "Send", `newChat` is
  "محادثة جديدة" / "New chat", `messagePlaceholder` is
  "اكتب رسالتك هنا..." / "Type your message...". Note
  `attachmentEmpty` is only reached through the ternary in
  `addAttachmentFiles` (`precheck === "empty" ? "attachmentEmpty" :
  "attachmentTooLarge"`), not a direct `t("attachmentEmpty")` call.
- Tests covering this screen (from the `apps/web/src/screens/`
  directory listing at base `64bee44`; no dedicated
  `ConversationsScreen.test.tsx` exists):
  - `conversationsA11y.test.tsx` — imports the screen as raw source;
    checks every `type="search"` input carries an `aria-label` and
    that rename inputs keep accessible names.
  - `conversationsMemo.test.ts` — imports the screen as raw source;
    checks the search debounce is 250 ms and used via the constant,
    that the list sort and filtered messages are memoized, and that
    the screen has no focus/visibility/pageshow listener.
  - `messageActions.test.tsx` — renders the exported `MessageActions`
    component (jsdom) and counts `useI18n` renders.
  - `offlineQueueB083.test.tsx` — renders `ConversationsScreen`
    itself (`startView="chat"`, empty conversations).
  - `convTitleTruncateB006.test.ts` — reads the screen file from
    disk and checks title truncation.
  - `webQuickWinsB7.test.tsx` — imports the screen as raw source.
  - `lazyScreens.test.ts` — asserts `ConversationsScreen` is among
    the lazily loaded screen modules.
  - `searchMarks.test.ts` and `chunkSplit.test.ts` cover helpers the
    screen uses (`findMarks`, chunking) but do not import the screen.
  - Test results were not run here; nothing above claims the tests
    pass.
- Not verified: the API base URL and auth (in `../api/client`, not
  read); the endpoints used by `uploadChatImage` /
  `uploadDocumentAttachment` (`../attachments/attachmentsApi`, not
  read); the server side of every endpoint above (request/response
  shapes are as the client code assumes them); whether the parent
  passes `onMakeSkill` / `onNewChatRequest` (both are optional
  callbacks); the exact Arabic/English wording of keys other than the
  three spot-checked above; test results (not run).
- Open items for the lead: none from this page — the screen matches
  its code at base `64bee44`. If the lead wants the page to also cover
  the parent wiring (where `ConversationsScreen` is mounted and where
  the conversation list is fetched), that is a follow-up task; it was
  out of scope here.

## Source: AI-Platform/docs/dev/screens/CoreScreens.md

## Review notes (2026-12-05)

- `ApiList` is imported from `../api/client` (line 5) but never referenced
  anywhere else in the file — a dead import, harmless but worth removing.
- `docs/dev/screens/` does not exist yet at base `64bee44`; this page is
  the first file under it, so the patch creates the directory path.
- The file re-exports `localizeDigits` / `localizeDigitsText` from
  `./digits` (line 17); `lazyScreens.test.ts` asserts the chrome takes
  those helpers from the light `digits` module rather than from this file.
- Counts to re-check if the file changes: 787 lines; 5 exported components
  + `relativeTime` (6 exports); 12 `apiFetch` call sites; 100 unique translation keys
  (77 direct + 23 via maps).

## Source: AI-Platform/docs/dev/screens/DeviceCommandsPanel.md

## Review notes (2026-12-05)

- New page for batch 11, task 396. Branch `muse/p11-screen-devicecommandspanel`,
  base `64bee44`.
- Sources read at base `64bee44` via the raw file URLs:
  `apps/web/src/screens/DeviceCommandsPanel.tsx` (12,333 bytes),
  `apps/web/src/screens/deviceCommandPayload.ts` (2,596 bytes),
  `apps/web/src/screens/deviceCommandsPanel.test.tsx` (106 lines),
  `apps/web/src/i18n/translations.ts` (101,001 bytes, grepped for all 40
  keys — each present in ar and en). Screen directory listing from the
  GitHub API tree at `64bee44` (not truncated).
- Open items for the lead:
  - Confirm where `DeviceCommandsPanel` is mounted (route / parent screen)
    so this page can link to it; it is not referenced by `CoreScreens.tsx`,
    `App.tsx`, `main.tsx`, or `ConversationsScreen.tsx`.
  - Confirm whether the `reason` field of the decision POST intentionally
    echoes the decision value (`{ decision, reason: decision }`).
  - The `soon` prop disables the whole panel; the page does not say when
    `soon` is set — that depends on the (unverified) parent.

## Source: AI-Platform/docs/dev/screens/FailedSendActions.md

## Review notes (2026-12-05)

- Source read: `apps/web/src/screens/FailedSendActions.tsx` at base
  `64bee44` (17 lines, fetched from the raw file URL). All claims about the
  component above come from that file.
- Translations read: `apps/web/src/i18n/translations.ts` at base `64bee44`
  (101,001 bytes); the two keys used by the component were grepped and their
  values and line numbers are cited in the table above.
- Tests checked: directory listing of `apps/web/src/screens/` at base
  `64bee44` (GitHub tree page and contents API, 54 entries, no
  `FailedSendActions.test.*` present).
- Not verified: which parent component renders `FailedSendActions` and what
  its `onRetry` / `onDismiss` handlers do (including which API, if any, a
  retry calls); the behaviour and styling of `Button` from
  `../components/ui` and of the `msg-failed-actions` CSS class; whether any
  test outside `apps/web/src/screens/` renders this component; whether the
  component is exercised by any end-to-end test.

## Source: AI-Platform/docs/dev/screens/GuideScreens.md

## Review notes (2026-12-05)

- The guide content is static JSON bundled with the web app; updating
  the guide means editing `apps/web/src/guide/appGuideAr.json`, not
  this screen. The JSON's own note warns that not every button was
  tried on a real phone.
- `SupportScreen` has no retry and no loading indicator: while the
  fetch is in flight it shows only the intro text.
- The WhatsApp link strips non-digits for the URL but displays the raw
  API value; a malformed `whatsapp` value from the API would produce a
  broken `wa.me` link with no validation in the screen.
- Not verified: whether the API backend implements `GET /support-contact`
  (only the web client's call was read); where `GuideScreen` /
  `SupportScreen` are routed or linked from (nav keys `navGuide` /
  `navSupport` exist, but the router wiring was not read); whether the
  test suite passes.

## Source: AI-Platform/docs/dev/screens/KnowledgeAndGovernanceScreens.md

## Review notes (2026-12-05)

- The file mixes five screens plus a helper and a re-export; a future split
  (e.g. `MemoryScreens.tsx`, `BudgetsUsageScreen.tsx`,
  `AuditAndAdminScreens.tsx`) would make the test story above easier, but
  that is a refactor, not a docs fix.
- `AuditAndAdminScreens` fetches invites only in `admin` mode; the other
  modes render purely from props.
- `MemoryScreen` never fetches the memory list itself — the parent owns the
  fetch and `onReload`; the "load more" button only calls the parent's
  `onLoadMore`.
- The delete confirm in `MemoryScreen` and the approve/reject confirms in
  `ToolsAndApprovalsScreen` all reuse the same `confirmSensitiveTitle`
  wording.

## Source: AI-Platform/docs/dev/screens/KnowledgeScreen.md

## Review notes (2026-12-05)

- Three imports in `KnowledgeScreen.tsx` are never used elsewhere in the
  file (each appears only on its import line): `ApiClientError` and
  `newIdempotencyKey` from `../api/client`, and `formatDateTime` from
  `../i18n/formatTime`. `ApiList` is used (in the `apiFetch<ApiList>` search
  call).
- `uploaded` documents show the same "Queued" label as `queued` ones, because
  `DOC_STATUS_KEYS` maps `uploaded` to `docStatusQueued`. If "uploaded" is
  meant to read differently, that mapping needs a new key.
- The English `attachmentUnsupported` value ("This file type isn't
  supported") is shorter than the Arabic one, which also suggests trying
  another format; the two strings do not say the same thing.
  (`translations.ts` lines 786 and 1784.)
- There is no dedicated test file for this screen in its directory, while
  neighbouring screens (auth, approvals, conversations, guide) do have
  `*.test.*` files. Adding one would cover the upload prechecks, the
  search-error retry, and the delete confirmation.

## Source: AI-Platform/docs/dev/screens/SkillFoundryPanel.md

## Review notes (2026-12-05)

- The panel has no loading indicator for a run in flight: the `running` copy key
  exists in `skillFoundryCopy.ts` but nothing in the panel sets or displays a
  running state, so a slow run gives the user no feedback and the run button
  stays enabled (double-clicking would fire a second `POST .../run`).
- Quota is shown as `used/limit` only; `resets_at` is part of the `Quota` type
  but is never displayed, even though `quotaReached` says the limit resets at
  midnight UTC.
- History is capped at the latest 20 runs (`?limit=20`) with no pagination or
  "load more".
- The Arabic copy in `skillFoundryCopy.ts` is flagged in its own header comment
  as plain MSA placeholders needing Ali's review.

## Source: AI-Platform/docs/dev/screens/SocSecurityScreen.md

## Review notes (2026-12-05)

- `parseBoundedAmount` is imported from `../components/guard` (`SocSecurityScreen.tsx` line 3) but never used anywhere in the file — likely a leftover import.
- The default propose-response reason is a hard-coded English string (`"Defensive containment requested by analyst"` in `handleProposeResponse`), not a translation key, so it is not translated.
- Rule creation hard-codes `condition_json: { threshold: 5, window_minutes: 10 }`; there is no UI to view or change the condition.
- The authorization proof is rendered in plain text in the asset list (`String(a.authorization_proof)`); whether that is acceptable is an owner/lead decision — **not verified** against any policy.
- The screen trusts the shape of its props (`Record<string, unknown>[]` with `String(...)` casts); backend field names (`display_name`, `asset_type`, `identifier`, `authorization_proof`, `event_type`, `raw_summary`, `mitre_tactic`, `mitre_technique`, `version`, `summary`, `severity`, `status`) were checked only against this file and `App.tsx`, not against the server code — **not verified** against the API implementation.
- The screen was not run or rendered for this task — **not verified** live; all claims above come from reading the source at base `64bee44`.

## Source: AI-Platform/docs/dev/services/admin_purge.md

## Review notes (2026-12-05)

- The module comment in `detach_user_references` / `_DELETED_BY_VALUE` says
  12 such columns were found on 2026-12-04 (e.g. `task_comments.author_id`);
  that count is taken from the comment, not re-verified against a live
  database.
- `purge_user` raises nothing of its own: an un-purgeable solo tenant
  surfaces as the `RuntimeError` from `purge_tenant`, which the endpoint
  converts into the disable fallback.
- `_delete_where` swallows every exception per table (rollback to savepoint,
  table retried next pass); a table that fails for a reason other than FK
  order (e.g. a permission error) is retried up to 8 times and then reported
  as un-purgeable rather than failing fast.
- Unlike `purge_tenant`, which raises `RuntimeError` when tables remain after
  8 passes, `purge_user` does not check the leftover tables from its
  by-value deletes (step 5): if a table still cannot be purged, the final
  `DELETE FROM users` fails on the foreign key, the exception propagates to
  `admin_delete_account`, and the endpoint takes the disable fallback.
- The endpoint's non-PostgreSQL branch deletes `notifications` for the user;
  the PostgreSQL path via `purge_user` deletes `notifications` only if that
  table has a `user_id`/`owner_id`/`created_by` column (via
  `_tables_with_column`), which was not verified against the live schema.

## Source: AI-Platform/docs/dev/services/agent_presets.md

## Review notes (2026-12-05)

- `docs/dev/services/` did not exist at base `35575ad`; this page creates
  the first file in it.
- `apps/api/tests/` does not exist at this base (404); the test suite lives
  at `AI-Platform/tests/` (`tests/unit/` holds the preset tests).
- "Only caller is `main.py`" is scoped to the files fetched for this task:
  `main.py` and `agent_definition_ops.py`, `agent_registry.py`,
  `task_collab_api.py`, `wave8_routes.py`, `skill_foundry_api.py` (none of
  the latter five contain the string `preset`). The GitHub API tree
  endpoint was rate-limited when checked, so no repo-wide grep was
  possible; a wider search could still find other references.
- `preset_default_name` raising `KeyError` on an unknown role is a latent
  edge, unreachable through the current endpoint (see Entry points).
- The reviewer preset has the lowest autonomy (`1`) and is the only one
  with the `calculator` capability; the writer is the only preset with a
  single capability.

## Source: AI-Platform/docs/dev/services/budget.md

## Review notes (2026-12-05)

- `check_budget_before_execution` has no production call site found in
  `apps/api/app/main.py` at base `35575ad`: it is imported there but never
  called in that file, and `BudgetExceededError` is not referenced there
  either. Its live behaviour is therefore covered only by
  `test_budget_enforcement_boundaries_b6.py` and
  `test_model_router_and_budget_p4.py`. A full-repo call-site search was not
  possible from the raw-file fetch used for this page; if another production
  caller exists (for example in the worker), this page should be updated.
- `tests/test_budget.py`, `apps/api/tests/test_budget.py`,
  `tests/test_services_budget.py`, and `apps/api/app/tests/test_budget.py`
  were not found at this base (HTTP 404 on fetch); the tests listed above
  live under `tests/unit/`.
- `get_spend_summary` scans all of the tenant's actual usage rows and
  filters by `created_at` string prefix in Python rather than summing in SQL;
  that is the implementation as found, not a recommendation.
- `record_actual_usage` does not check the budget itself; it records usage
  unconditionally. Enforcement happens only where a caller invokes
  `check_budget_before_execution` first.
- The web `BudgetOverviewPanel.tsx` / `SubscriberBudgetCard.tsx` pages and
  the `PERF_BUDGET.md` / `CARD_BUDGET*_AR.md` docs are about display and
  performance budgets, not this service; they were not used as sources.

## Source: AI-Platform/docs/dev/services/budget_warnings.md

## Review notes (2026-12-05)

- Source read live from raw.githubusercontent.com at base `35575ad`:
  `budget_warnings.py` (200, 3,863 bytes, 84 lines), `main.py` (200,
  278,777 bytes, 5,828 lines), `services/budget.py` (200, 4,877 bytes),
  `app/db.py` (200, 40,827 bytes; `db_session` at line 885).
- Callers: `main.py` searched for `budget_warnings`, `run_budget_warnings`,
  `check_tenant_budget` — zero hits. Guessed scheduler/job/worker/cron/task
  modules all 404; their absence is reported, not claimed as proof no
  scheduler exists anywhere.
- Tests: all guessed test paths 404 (listed above); directory listing
  unavailable, so the "no tests" statement is limited to the paths checked.
- The module's own docstring claims "every member gets one in-app
  notification per calendar month" — verified against the code: the insert
  loop covers all `tenant_memberships` rows and the per-period dedup skips
  repeats. The "No email, no cost" claim is consistent with the code (only
  a `notifications` insert; no mail call).
- Edge noted, not changed: `warn_pct` falls back to `DEFAULT_WARN_PCT` only
  when no `tenant_budgets` row exists; a row with `warn_threshold_pct` NULL
  would raise on `int(None)`. Docs only — no code change made.

## Source: AI-Platform/docs/dev/services/calendar_readonly.md

## Review notes (2026-12-05)

- Source read live at base `35575ad` via raw.githubusercontent.com:
  `apps/api/app/services/calendar_readonly.py` (HTTP 200, 3,886 bytes,
  two public functions: `calendar_connection_token`,
  `list_upcoming_events`).
- `apps/api/app/main.py` at the same base contains zero matches for
  "calendar", consistent with the spike doc's "not wired into chat, sync,
  or any UI" status. Also checked with zero matches for
  `calendar_readonly` / `list_upcoming_events` /
  `calendar_connection_token`: `apps/api/app/services/planner.py`,
  `apps/api/app/services/knowledge.py`,
  `apps/api/app/services/memory_retrieval_filter.py`,
  `apps/api/app/digest_api.py`. Repo-wide absence of other callers was
  not exhaustively verified — GitHub code search needs authentication,
  which this task does not have — so the "no production callers" claim
  rests on the files checked above plus the spike doc's own 2026-12-05
  check.
- Test file `tests/unit/test_calendar_readonly_spike.py` exists at base
  `35575ad` (HTTP 200); the guessed paths
  `apps/api/tests/test_calendar_readonly.py` and
  `apps/api/tests/test_calendar.py` return 404. Tests were read, not run;
  no test result is claimed.
- Helpers verified in the fetched source at the same base:
  `utc_now` / `is_past` / `utc_after` in `apps/api/app/helpers.py`;
  `_refresh_gmail_token` in
  `apps/api/app/services/transactional_mail.py:46` (exchanges the refresh
  token and persists the new access token in `oauth_tokens`);
  `decrypt_secret` in `apps/api/app/services/crypto_vault.py:23`.
- Open: whether any live Google connection already holds the
  `calendar.readonly` scope — needs a live connection/token check,
  outside this docs-only task.

## Source: AI-Platform/docs/dev/services/chunk_quality.md

## Review notes (2026-12-05)

- The caller sweep was file-by-file over the plausible ingestion/API files
  listed above; GitHub code search requires authentication, so no
  full-repo grep was possible. If a caller exists elsewhere, it is not in
  the files checked.
- `apps/web/src/screens/chunkSplit.test.ts` exists in the tree but was not
  read; its name suggests web-side chunk splitting, not this module.
- The module has no HTTP route, no database access, and no configuration:
  the only tunables are the `min_chars` / `max_chars` keyword arguments
  and the `MIN_CHARS` / `MAX_CHARS` constants.

## Source: AI-Platform/docs/dev/services/conversation_retention.md

## Review notes (2026-12-05)

- `docs/dev/services/` does not exist at base `35575ad` (the `docs/dev/`
  tree lists `screens/` and `worker/` subdirectories plus top-level pages
  only); this page creates the directory. No sibling `docs/dev/services/`
  page exists at base to copy the format from.
- The endpoint is not documented in `docs/API_REFERENCE.md` at base
  (0 matches for "retention" in the file fetched at `35575ad`).
- `report["attachments_purged"]` is only added to the report when at
  least one tenant has expired conversations (it is accumulated inside the
  per-tenant loop after the `if not ids: continue` guard); a sweep that
  finds nothing to purge returns no `attachments_purged` key, while
  `purged` and `messages_purged` are always present (0).
- `_still_referenced()` matches by substring (`LIKE %<att_id>%`) over the
  attachments JSON text, so an id that is a substring of another id would
  count as a reference; the sweep then keeps the blob. Conservative
  (keeps data) rather than destructive.
- The module docstring says the sweep "runs in the worker loop" — verified:
  `run_retention_sweep_safely()` in `apps/worker/worker/main.py:877` is
  called from the loop at `:1009`.
- Caller completeness: the GitHub code-search API returned rate-limited
  (`API rate limit exceeded`) at check time, so no repo-wide search for
  `sweep_soft_deleted_conversations` / `conversation_retention` could be
  run. The caller list above rests on the files fetched directly:
  `apps/api/app/main.py` (import at `:194`, register call at `:5287`,
  `delete_conversation()` at `:3729`), `apps/worker/worker/main.py`
  (`:874`, `:877`, `:1009`), and the test file. Likely test paths that
  returned 404 and were not used: `apps/api/tests/`,
  `tests/test_conversation_retention.py`,
  `tests/test_retention_sweep.py`.
- Not verified: whether the live Render deployment runs the worker loop
  (and therefore the sweep) — the code path is as written above; no live
  probe was run.

## Source: AI-Platform/docs/dev/services/knowledge.md

## Review notes (2026-12-05)

- `docs/dev/services/` did not exist at base `35575ad`; this page is
  its first file. No sibling service page existed to copy the layout
  from.
- Test discovery: the GitHub API tree listing was rate-limited, so
  test files were found by listing `tests/unit` and
  `tests/integration` through the web UI and grepping the fetched
  files. A repo-wide grep for callers of `recall_memories` /
  `hybrid_knowledge_search` was not possible; other callers or tests
  may exist beyond `main.py` and the three test files above.
  `test_chat_reply.py` and `test_chat_reply_fallback.py` contain no
  reference to `knowledge` or `recall_memories` by name.
- `load_pinned` (`apps/api/app/memory_pins.py`, line 58) was
  confirmed to exist at base `35575ad`.
- The `0.15` minimum vector similarity, the `0.65/0.35` and `0.6/0.4`
  weights, the 320-character snippet length, and the 8-term cap in
  the ANN candidate path are literal values in the source, not
  configuration.

## Source: AI-Platform/docs/dev/services/mail_inbound_summary.md

## Review notes (2026-12-05)

- Base commit: `35575ad`. Source read live from
  `raw.githubusercontent.com` at that commit; every claim above cites a
  function name from `mail_inbound_summary.py` unless stated otherwise.
- No caller found in the files checked (listed under Callers). GitHub
  code-search API returned rate-limited (`403`) at check time, so no
  exhaustive repo-wide caller search was possible; the "no caller" claim
  covers only the files listed.
- Test files checked and not found (HTTP 404):
  `apps/api/tests/test_mail_inbound_summary.py`,
  `apps/api/tests/services/test_mail_inbound_summary.py`,
  `tests/test_mail_inbound_summary.py`. There is no `apps/api/tests/`
  directory at base `35575ad` (the `apps/api/` tree lists only `app/` and
  `render_entrypoint.py`); tests live under `tests/` at the platform root.
- The `docs/dev/services/` directory listing could not be verified (GitHub
  web tree page returned 404 for `docs/dev/services`, then the browser
  service rate-limited); the page follows the task's stated repo path.
  Sibling-page conventions were therefore not checked.
- Tests were read, never run; no test result is claimed anywhere on this
  page. No live Gmail call was made.

## Source: AI-Platform/docs/dev/services/mail_templates.md

## Review notes (2026-12-05)

- `docs/dev/services/` did not exist at base `35575ad`; this page creates
  that directory. No sibling `transactional_mail.md` existed at the base
  (HTTP 404).
- `available_templates()`: no in-repo caller was found in the files
  checked (`app/main.py`, `app/services/transactional_mail.py`). The
  module docstring says it powers introspection (admin panels, tests,
  docs); the only confirmed consumer is the test file above. A repo-wide
  search was not possible — the GitHub API tree endpoint returned a rate
  limit during this check — so this is "no caller found in the files
  checked", not "no caller exists".
- Candidate test names that returned 404 and were not used:
  `tests/unit/test_mail_templates_g05.py`,
  `tests/unit/test_transactional_mail.py`,
  `tests/unit/test_transactional_mail_g05.py`,
  `tests/unit/test_welcome_mail.py`.
- Candidate service files that returned 404: `app/services/mailer.py`,
  `app/services/mail.py`, `app/services/email.py`,
  `app/services/auth.py`.
- Tests were read only, never run; no test outcome is claimed.

## Source: AI-Platform/docs/dev/services/memory_correction.md

## Review notes (2026-12-05)

- Base commit `35575ad` verified by fetching the source file from the repo
  at that commit (HTTP 200, 71 lines).
- Caller search covered `apps/api/app/main.py` in full (0 matches for
  `memory_correction` / `correct_memory`); other app modules were not
  exhaustively searched — the GitHub code-search API was rate-limited at
  the time of this check, so a caller outside `main.py` cannot be ruled
  out. If one exists, this page's "Callers" section needs correcting.
- `apps/api/app/services/__init__.py` and `apps/api/app/services/memory.py`
  both 404 at this base; `apps/api/tests/conftest.py` and
  `apps/api/tests/test_memory_items.py` both 404 — the tests directory
  layout at this base was not listed, so the "no tests" claim rests on the
  six paths above, not a full directory listing.
- `apps/api/openapi.yaml` 404 at this base, so the "no correction endpoint
  in the spec" claim rests on `main.py` only.
- Open question for the owner: is `memory_correction.py` intentionally
  unwired (dead code awaiting a route), or is a caller expected? Either
  way, the new row's `NULL` embedding means a corrected fact will not be
  found by semantic search until something re-embeds it.

## Source: AI-Platform/docs/dev/services/memory_curation.md

## Review notes (2026-12-05)

- The per-category floors in `min_confidence_for()` do not take effect on
  the live path: `_apply_auto_curation()` in `main.py` calls
  `decide_candidate()` without passing `category`, so it defaults to
  `""` and the delta is 0.0. The category floors are only exercised by
  `test_memory_curation_tuning_e01.py`, which passes `category`
  explicitly. If per-category floors are meant to apply in production,
  `_apply_auto_curation()` needs to pass `item["category"]`.
- The near-duplicate check only runs when the candidate has an embedding;
  a candidate with no embedding skips straight to the sensitivity and
  confidence checks.
- The exact-duplicate and conflict checks compare only against active
  items, not against other candidates in the queue, so two identical
  candidates created in quick succession can both be decided before
  either becomes active.
- `decide_candidate()` trusts the caller-supplied `active_items` and
  `coerce_embedding`; it performs no tenant scoping itself — scoping is
  the caller's (`_load_active_memory_items()` filters by `tenant_id`).
- No other caller of this module was found: `main.py` is the only file
  importing it (line 145:
  `from app.services.memory_curation import auto_curate_enabled, decide_candidate`). The GitHub code-search API was rate-limited at
  check time, so this is based on the `main.py` import and the module
  itself, not a repo-wide search.
- `apps/api/tests/test_memory_curation.py`,
  `apps/api/tests/test_memory.py` and `tests/test_memory_curation.py`
  do not exist at base `35575ad` (HTTP 404); the tests live under
  `tests/unit/` as listed above.

## Source: AI-Platform/docs/dev/services/memory_dedupe.md

## Review notes (2026-12-05)

- Grouping is by normalized `content` only, not by `subject`: two rows
  with the same content under different subjects still merge.
- Normalization is lossy on purpose: case, punctuation, and extra
  whitespace are ignored, so near-identical wording counts as a
  duplicate even when the facts differ only in punctuation.
- The dry-run return value includes the full `groups` list, so a caller
  can inspect exactly what would merge before applying.
- Files checked and not found (404 on raw fetch at base `35575ad`):
  `apps/api/tests/test_memory_dedupe.py`,
  `apps/api/app/tests/test_memory_dedupe.py`,
  `tests/test_memory_dedupe.py`, `tests/unit/test_memory_dedupe.py`,
  `tests/unit/dedupe_e08.py`, `tests/integration/test_memory_dedupe.py`.
  The test file was located via the `tests/unit` directory listing
  (name `test_memory_dedupe_e08.py`); the GitHub API was rate-limited
  during this task, so no tree listing could be fetched directly.
- `apps/api/app/services/memory.py`,
  `apps/api/app/services/__init__.py`, `apps/api/app/routers/memory.py`,
  and `apps/api/app/api/memory.py` also returned 404; that only means
  those paths do not exist, not that no other caller exists — the
  caller search covered `main.py`, `memory_curation.py`, and
  `knowledge.py` only.

## Source: AI-Platform/docs/dev/services/memory_embedding_backfill.md

## Review notes (2026-12-05)

- No production caller found in the files checked (see Callers). If a caller
  is added later (route, worker job, or script), this page needs a Callers
  update. A repo-wide content search could not be run: GitHub code search
  requires sign-in, and the GitHub API returned rate-limit errors during this
  task, so the "no caller" claim covers only the files listed above.
- `docs/dev/services/` does not exist at base `35575ad` (the `docs/dev/`
  listing shows only `screens/`, `worker/`, and `.md` files); this page
  creates that directory. No sibling service page existed at this base to
  copy the layout from.
- Not to be confused with `docs/adr-0002-backfill-check.md`, which is about a
  different backfill (promoting `users.access_tier` to `super_admin` for
  allowlisted owners) and does not mention this module.
- Open item (needs the lead): confirm whether `backfill_embeddings` is meant
  to stay test-only for now or be wired to a route/worker job, and who owns
  the transaction commit around it.

## Source: AI-Platform/docs/dev/services/memory_export.md

## Review notes (2026-12-05)

- Test files probed and not found (all HTTP 404 at base `35575ad`):
  `apps/api/tests/test_memory_export.py`,
  `apps/api/tests/services/test_memory_export.py`,
  `apps/api/tests/test_export.py`,
  `apps/api/tests/test_memory.py`,
  `apps/api/tests/test_memory_items.py`,
  `apps/api/tests/test_memory_export_items.py`,
  `apps/api/tests/test_e03_memory.py`,
  `apps/api/tests/test_api_memory.py`,
  `apps/api/tests/test_memory_api.py`,
  `apps/api/tests/test_export_memory.py`,
  `apps/api/tests/test_memory_service.py`,
  `apps/api/app/tests/test_memory_export.py`,
  `apps/api/tests/test_services_memory.py`,
  `tests/test_memory_export.py`, `smoke.mjs`, `apps/api/smoke.mjs`.
  `apps/api/tests/conftest.py` also 404, so the test layout could not be
  confirmed from these probes.
- The GitHub API tree/contents listing was unavailable (rate limit exhausted,
  `remaining: 0`), so a test file under a different name or path cannot be
  ruled out. The statement above is "not found at the paths probed", not
  "no test exists".
- Sibling service pages to mirror for house style were not found either:
  `docs/dev/services/memory_items.md`, `docs/dev/services/README.md`, and
  `docs/dev/services/index.md` all 404 at base `35575ad`.
- `include_sensitive=True` has no caller in `main.py`; whether any other
  module calls `export_memory` was not exhaustively searched (only `main.py`
  was read for callers).
- The `memory_items` table is also read/written by other memory code (for
  example `_load_active_memory_items` in `main.py:3341`); this page covers
  only the export service, not the rest of the memory subsystem.

## Source: AI-Platform/docs/dev/services/memory_freshness.md

## Review notes (2026-12-05)

- Source read live from the repo at base `35575ad` via
  `raw.githubusercontent.com` (HTTP 200, 40 lines); every claim above cites a
  function or constant in that file.
- Caller check was file-by-file, not repo-wide: GitHub code search returned
  `401 Requires authentication`, so a repo-wide search for `memory_freshness`
  references could not be run. Files checked and found clean are listed under
  Callers above; a caller in an unchecked file (for example under `apps/worker`
  or `apps/web`) cannot be ruled out.
- Test check was the `tests/unit/` directory listing at base `35575ad` (no file
  name contains `freshness`) plus the candidate paths
  `apps/api/tests/test_memory_freshness.py`, `tests/test_memory_freshness.py`,
  and `apps/api/tests/test_freshness.py` (all HTTP 404). `tests/integration/`,
  `tests/load/`, and `tests/security/` listings were not checked file by file.
- `docs/dev/services/` does not exist at base `35575ad` (the `docs/dev/`
  listing shows no `services/` subdirectory); this page creates the directory.
- Open: the module has no caller and no test at this base — wiring
  `flag_memories` into a route or job, and adding unit tests for
  `freshness_flag` (threshold boundaries, unknown category, unparseable
  timestamp) and `flag_memories`, is work for the owner, not claimed here.

## Source: AI-Platform/docs/dev/services/memory_provenance.md

## Review notes (2026-12-05)

- Source read live at base `35575ad` via raw.githubusercontent.com
  (HTTP 200, 1,652 bytes, 41 lines). Every claim above is checked
  against that file or against `apps/api/app/helpers.py`
  (`parse_json_field`) and `apps/api/app/main.py` (the `auto_curation`
  provenance writer), both fetched the same way.
- The caller check is partial: the GitHub code-search / tree API
  returned 403 (rate limit exceeded for this IP), so no repo-wide
  search for `describe_provenance` / `memory_provenance` could be run.
  The "no caller found" statement covers only the nine files listed
  under Callers. If a caller exists elsewhere (for example in a router
  or the web app), this page will need a follow-up correction.
- `apps/api/app/routers/memory.py`,
  `apps/api/app/services/memory_search.py`, and
  `apps/api/app/services/memory.py` do not exist at base `35575ad`
  (HTTP 404); they were probed as likely caller locations.
- `describe_provenance` treats any `lang` other than `"ar"` as English;
  there is no validation of the `lang` argument.
- `confidence_pct` assumes `confidence` is a 0–1 float; a value above 1
  would produce a percentage above 100, and a non-numeric value would
  raise inside `describe_provenance`.

## Source: AI-Platform/docs/dev/services/memory_retention.md

## Review notes (2026-12-05)

- Base commit `35575ad` verified live for the source file, `app/helpers.py`
  (`is_past`, `utc_now`), `app/db.py` (`DBConnection.execute`),
  `apps/api/app/main.py`, `tests/unit/test_memory_retention_e04.py`, and
  `docs/dev/DB_TABLES_OVERVIEW.md` (`memory_items`).
- `docs/dev/services/` did not exist at this base, and
  `docs/dev/services/memory_retention.md` did not exist: this page is a new
  file in a new directory, added by this patch only.
- A repo-wide search for other callers of `run_retention` was not possible
  git-free: the GitHub code-search API needs authentication and the contents
  API was rate-limited at check time. The "no production caller" claim rests
  on the module's own audit note plus the absence of any reference in
  `main.py`. The `tests/unit/` directory listing from the GitHub web UI is
  paginated, so further memory-related test files beyond the ones checked
  cannot be ruled out from the listing alone; the named test file above was
  verified directly.
- Tests were read, never run; no test outcome is claimed.

## Source: AI-Platform/docs/dev/services/memory_retrieval_filter.md

## Review notes (2026-12-05)

- Source fetched live from `raw.githubusercontent.com` at base `35575ad` (HTTP 200, 29 lines); every claim above names the function or constant it rests on.
- No caller was found in the files checked (listed under Callers); a repo-wide search was not possible — GitHub code search requires sign-in and the GitHub API returned 403 rate-limited — so "no caller" is scoped to the checked files, not a claim about the whole repo.
- `docs/dev/services/` does not exist at base `35575ad` (the directory listing returns 404); this page creates it.
- `tests/unit/` could only be partially listed (the directory listing showed the first 100 entries); the test search above is by candidate filename, so a differently named test for this module cannot be ruled out.

## Source: AI-Platform/docs/dev/services/monitors.md

## Review notes (2026-12-05)

- Source, worker caller, dry-run script, and all three test files
  were fetched from base commit `35575ad` via
  `raw.githubusercontent.com`; no git was used.
- `apps/api/app/main.py` was fetched and grepped: it does not import
  `app.services.monitors` and has no `run_monitors` /
  `A30_MONITORS` reference. The only "monitor" matches are the SOC
  asset endpoints (`/api/v1/soc/assets`), which are unrelated.
- `_notify` reads the last 200 notifications per (user, type) for
  dedupe; a marker older than that window could in principle notify
  again. That is what the code does; it is not a claim that dedupe is
  perfect.
- `run_monitors` fetches each URL once per pass and shares the result
  across tenants, so one pass costs one `GET` per URL regardless of
  tenant count.
- `check_backup` notifies owners only; `check_stuck_tasks` notifies
  all active members; `check_sites` notifies owners only.
- The `infra/monitoring/` Prometheus/Grafana setup and the GitHub
  Actions uptime monitor (`.github/workflows/a30-uptime-monitor.yml`,
  per `docs/status/MONITORS_STATUS.md`) are outside this module and
  are not covered here.

## Source: AI-Platform/docs/dev/services/plan_gate.md

## Review notes (2026-12-05)

- The worker-side skip ("the worker skips its children until approve",
  module docstring) was not verified against worker code in this task: the
  worker package was not located via the paths probed
  (`apps/api/worker/approval_timeout.py` returned 404; `apps/api/app`
  contains no `worker` directory), so the claim rests on the docstring only.
- `docs/dev/services/` did not exist at base (its tree listing returned
  404), so this page creates that directory; no sibling service page existed
  to match for style.
- The `plan_gates` table definition was checked in `app/db.py` only; whether
  `migrations/sql/AI_PostgreSQL_Schema_v2_0.sql` also defines it was not
  checked, and no plan/gate migration file was found in the `migrations`
  listing.
- `approve-plan` moves the parent to `blocked`, not directly to runnable:
  the first child becomes runnable only after approval, per the route
  summary ("Approve a plan so its first child can run").
- `cancel_plan` audits only when `cancelled or parent_changed` is true, so
  a repeat cancel of an already-cancelled plan writes no audit event.
- `reject_plan` always audits `plan.rejected`, even when nothing was
  cancelled (unlike `cancel_plan`).

## Source: AI-Platform/docs/dev/services/plan_subtasks.md

## Review notes (2026-12-05)

- `docs/dev/services/` does not exist at base `35575ad` (`docs/dev/` holds
  only `screens/` and `worker/`); this page creates the directory.
- The module docstring says the worker's existing "unblock when dependencies
  completed" pass releases children in order; that worker pass was not read
  for this page — only the test
  `test_worker_runs_children_in_order_then_parent` exercises it.
- The single call site was found by searching `apps/api/app/main.py`; no
  repo-wide code search was available git-free (the GitHub API returned a
  rate-limit error for the tree listing, so directory listings were read from
  the GitHub web tree pages instead).
- `ROLLUP_TITLE` is marked in the source as an MSA placeholder for the owner
  to confirm.
- Tests were read only, never run; no test result is claimed.

## Source: AI-Platform/docs/dev/services/planner.md

## Review notes (2026-12-05)

- Source, caller, and test file were fetched from the repo at base commit
  `35575ad` via the raw-file URLs; no git commands were used.
- `tests/test_planner.py`, `apps/api/tests/test_planner.py`, and
  `tests/services/test_planner.py` were not found (HTTP 404); the planner
  tests live in `tests/unit/test_intent_and_planner_p2.py`.
- `apps/api/app/services/executor.py` and `apps/api/app/services/agent_loop.py`
  were not found (HTTP 404); they are not callers of this module.
- `docs/dev/services/` did not exist at the base commit; this is the first
  page in that directory.
- The tool map in `build_execution_plan()` has no entries for the
  `schedule`, `security_audit`, `device_action`, or `communication` intent
  types, so step 2 for those intents uses the `knowledge_search` fallback.
- The `0.02` estimated cost and the per-step costs are constants in the
  source, not measured values.
- `replan_on_failure()` was checked only against `apps/api/app/main.py`;
  no repo-wide caller search was performed.

## Source: AI-Platform/docs/dev/services/task_review.md

## Review notes (2026-12-05)

- The LLM call in `review_task` happens outside any DB transaction (between
  the two `db_session` blocks); the second, locked load plus the attempt-count
  comparison (`attempt_n != n_prior`) rejects a concurrent review with 409
  `CONFLICT`.
- `review_task` returns `task_status: "pending"` when it retried, otherwise
  the task's unchanged status; `retry_count` counts only actual retries.
- A review that already ended in `review_failed` is rejected before any
  scoring (409 `REVIEW_EXHAUSTED`); a second review of a passed task is not
  blocked by the code — only the failed-exhausted state is.
- `list_task_reviews` caps history at 10 rows (`LIMIT 10`); older attempts
  are not returned by this endpoint.
- No other test file for this module was found: guessed paths under
  `apps/api/tests/` (`test_task_review.py`, `test_services_task_review.py`,
  `test_task_review_api.py`) all returned 404, as did `tests/test_task_review.py`
  and `tests/unit/test_review.py`. The only test file found is
  `tests/unit/test_task_review_m1.py`, located via the repo tree listing
  (the GitHub API was rate-limited at the time of checking).
- The `task_reviews` migration (`migrations/versions/0029_task_reviews.py`,
  2,071 bytes at base `35575ad`) was fetched and confirmed to create the
  table with the tenant index and RLS policy; its contents were not
  otherwise verified against the live database.

## Source: AI-Platform/docs/dev/services/task_tree.md

## Review notes (2026-12-05)

- Base commit `35575ad` verified live: `task_tree.py` (12,636 bytes),
  `main.py` (278,777 bytes) and `test_task_tree_handoff_m1.py` (8,390
  bytes) all fetched with HTTP 200 from `raw.githubusercontent.com`.
- `docs/dev/services/` does not exist at base `35575ad` (the GitHub tree
  page for it returns 404; `docs/dev/` exists, with `screens/` and
  `worker/` subdirectories). This patch creates the directory with this
  file; no index page was updated because none lists `docs/dev/services/`
  yet.
- Test-file discovery: the GitHub REST API was rate-limited (403) at the
  time of checking, and a `browser.open` of the tests tree page failed
  with an upstream 429 (not retried). The `tests/unit/` listing was
  instead read from the GitHub tree HTML page fetched with `curl`; the
  embedded file list names exactly one `task_tree` test file,
  `test_task_tree_handoff_m1.py`. The `tests/integration/`,
  `tests/security/` and `tests/load/` listings were read the same way and
  contain no `task_tree` file.
- Callers: only `apps/api/app/main.py` was grepped for uses of
  `task_tree` / `register_task_tree_routes` / `check_child_allowed` /
  `bound_text` / the three endpoint functions. A repo-wide import search
  was not possible without the GitHub code-search API, so "no other
  caller" is limited to the sources checked above.
- `apps/api/tests/` does not exist at base `35575ad` — `apps/api/` holds
  only `app/` and `render_entrypoint.py`. Tests live under the top-level
  `tests/` directory, not under `apps/api/`.
- Tests were read, never run; no test outcome is claimed.
- `A30_MAX_CHILD_TASKS` is named as coded in `max_children()`; whether it
  is documented in `docs/dev/ENV_VARS_REFERENCE.md` was not checked.

## Source: AI-Platform/docs/dev/services/transactional_mail.md

## Review notes (2026-12-05)

- Base commit `35575ad` verified live: `transactional_mail.py` fetched
  (HTTP 200, 17,327 bytes, 432 lines) and `main.py` fetched (HTTP 200) from
  `raw.githubusercontent.com` at that commit; all function names and call
  sites above were checked against those fetched files.
- `docs/dev/services/` did not exist at base commit `35575ad` (the GitHub
  `docs/dev` listing shows only `screens` and `worker` subdirectories); this
  page creates the new `services` subdirectory.
- No test file directly importing `transactional_mail` was found. Checked
  paths that returned 404: `apps/api/tests/test_transactional_mail.py`,
  `apps/api/tests/test_mail.py`, `apps/api/tests/test_gmail.py`,
  `apps/api/tests/test_mail_delivery.py`, `tests/test_transactional_mail.py`,
  and `tests/unit` listing entries containing mail/gmail/login-code/reset
  (only `test_email_code_cooldown_s02.py` and `test_contacts_email.py`
  matched). A full-repo grep was not possible: the GitHub trees API returned
  403 (rate limit) during this task, so a direct import elsewhere in the repo
  cannot be ruled out from the fetched evidence alone.
- `tests/test_platform.py` was fetched and contains no reference to
  `transactional_mail`.
- The `admin_gmail_send` endpoint bypasses the shared cascade: it calls
  `_send_via_gmail_api` directly, so its sends have no SMTP fallback, no
  `send_with_retry` backoff, and no `check_mail_rate_guard` throttle. That is
  what the code at base commit shows; whether it is intended is an owner
  decision, not stated here.
- `deliver_login_code` with `purpose="register"` records kind
  `register_code` in the caller, while the purpose value itself is passed to
  the `login_code` template.

## Source: AI-Platform/docs/dev/services/voice.md

## Review notes (2026-12-05)

- `docs/dev/services/` did not exist at base `35575ad` (the directory listing
  returned 404); this page is the first file in that directory.
- Caller list is the two route handlers in `main.py`, verified by reading the
  file. A repo-wide search for other importers of `app.services.voice` was not
  possible: the GitHub API tree endpoint returned rate-limited, so no other
  caller is claimed.
- `test_usage_purpose.py` was checked and does not cover voice: it tests
  `app.usage_purpose` (`PURPOSES` / `purpose_of`) for chat replies, titles, and
  search, and contains no voice reference.
- The provider docstring names the TTS model `gemini-3.8-flash-lite-tts`; that
  string is quoted as written in `providers/voice.py` and was not verified
  against any Gemini model list.
- No test was run for this page; no test result is claimed.

## Source: AI-Platform/docs/dev/worker/agents.md

## Review notes (2026-12-05)

- `from domain import AutonomyLevel` and `from providers.tool_gateway
  import ProductionToolGateway` are imported at the top of `agents.py`
  (lines 7, 10) but neither name is used anywhere else in the file. The
  worker imports `ProductionToolGateway` separately in `main.py`; the
  imports here look dead. A cleanup is safe only after confirming no
  re-export relies on them — not verified.
- `execute_agent_handoff` is defined and tested but has no production
  caller in the files checked (`main.py` imports only
  `resolve_agent_for_task` and `synthesize_with_agent`). Either the
  worker should use it when a plan hands work between agents, or the
  handoff graph is aspirational. Owner decision needed.
- `synthesize_with_agent` caps the spend at the agent's `max_cost_usd`,
  but the per-agent `max_steps` is not enforced in this file — the worker
  iterates the plan's steps and the plan, not the agent spec, decides how
  many steps run.
- There is no `__init__.py` in `apps/worker/worker/` at base `64bee44`
  (per the repo tree listing); `python -m worker.main` works because the
  directory is a namespace package. Nothing to fix, but do not assume a
  regular package import path.
- The Arabic `responsibility` strings are the only user-visible copy in
  this file; they are not routed through the web app's translation keys,
  so a copy change here does not touch `translations.ts`.

## Source: AI-Platform/docs/dev/worker/approval_timeout.md

## Review notes (2026-12-05)

- Wire-up is blocked on the module's own note: normalise the PG-unsafe row
  handling (datetimes/UUIDs flow out raw) before calling
  `expire_pending_approvals` from anywhere.
- Open item for the lead: decide where to call it from — the natural place
  is the `run_forever()` loop in `main.py`, following the
  `run_credential_sweep_safely` pattern — and how often.
- Open item for the lead: decide whether expiry should emit an outbox event
  or a notification. Today the function is silent, so a user whose approval
  timed out gets no signal.
- Open item for the lead: confirm the `awaiting_approval` to `expired` task
  transition is valid in `domain.validate_task_transition`; if it is not,
  expired approvals will leave their tasks stuck in `'awaiting_approval'`.
- Sources checked: `apps/worker/worker/approval_timeout.py` (whole file),
  all 15 files in `apps/worker/worker/` (grep for `expire_pending_approvals`
  / `approval_timeout`), `apps/worker/worker/main.py` (approval handling and
  the `run_forever()` loop), `render.yaml` (service list). Base commit
  `64bee44`.

## Source: AI-Platform/docs/dev/worker/catalog_validation.md

## Review notes (2026-12-05)

- Not verified: whether any CI workflow runs
  `tests/unit/test_agent_catalog_validation_f01.py`; whether the worker
  process is deployed anywhere (no worker service in `render.yaml`); and
  whether `ProductionToolGateway().list_tools()` reflects the live gateway
  in production.
- Open item for the lead: decide whether `validate_catalog()` should be
  called at worker startup (e.g. in `worker/main.py`) so a bad catalog fails
  fast instead of only failing a unit test, or whether test-only validation
  is intentional.

## Source: AI-Platform/docs/dev/worker/cost_attribution.md

## Review notes (2026-12-05)

- New page, base `64bee44`, branch `muse/p11-worker-cost-attribution`.
  Source read in full: `apps/worker/worker/cost_attribution.py` (1,909 bytes,
  one function, `attribute_costs`).
- Caller search: zero references to `cost_attribution` / `attribute_costs`
  in all 15 files of `apps/worker/worker/` and in `apps/api/app/main.py`,
  `apps/api/app/cost_forecast.py`, `apps/api/app/services/budget.py`,
  `apps/api/app/db.py` (all fetched from the raw base at `64bee44`).
- Production status checked against `render.yaml` at the platform root (no
  worker service) and `apps/api/render_entrypoint.py` (spawns
  `python -m worker.main` as a subprocess).
- Not verified: whether any caller exists outside the files listed above —
  no repo-wide code search was available (GitHub code search requires
  authentication); whether `usage_records` holds rows in production or the
  function has ever executed there; whether sibling pages exist under
  `docs/dev/worker/` (that directory did not exist at base `64bee44`).
- Open items for the lead: (1) confirm there is genuinely no caller
  elsewhere in the repo (e.g. `apps/web`, scripts, migrations) before
  treating "no production caller" as final; (2) decide whether to wire
  `attribute_costs` into a route or job, or leave it dormant — if wiring it
  up, normalize the row types first per the header note; (3) decide whether
  the per-agent aggregation here should replace or sit alongside the direct
  `usage_records` queries in `list_usage`, `usage_series`,
  `compute_outlook` and `get_spend_summary`.

## Source: AI-Platform/docs/dev/worker/documents.md

## Review notes (2026-12-05)

- The module lives under `apps/worker/` but is only ever executed by the API
  process; a reader looking for it in the worker would not find it used
  there. If the pipeline is ever moved to the background worker, the call in
  `apps/api/app/main.py` (`upload_document`, line 4825) is the place to change.
- Synchronous in-request processing means upload latency and timeouts scale
  with document size and embedding time; the 20 MB / 2M-char / 500-page caps
  bound that, but a slow embedding provider still blocks the request.
- The XLSX fallback without `openpyxl` silently stores a placeholder segment
  (`[XLSX extracted without openpyxl]`) and reports the document `indexed`
  — a document can end up "indexed" with no real content. Worth a log or a
  failure instead; not verified whether `openpyxl` is installed in the API
  image.
- `validate_uploaded_bytes` is called twice for each upload (once in the
  handler, once inside `process_document_bytes`) — harmless, but redundant.
- `extract_segments` decodes TXT/MD/CSV with `raw.decode("utf-8")` without a
  `try`, so a non-UTF-8 text file that somehow passed validation would raise
  an uncaught `UnicodeDecodeError` inside `process_document_bytes` (caught
  by its generic handler and recorded as `failed`, not a 400).
- Sources checked for this page: `apps/worker/worker/documents.py` (358
  lines, read in full); `apps/api/app/main.py` (import line 213, upload
  handler lines 4766–4840, `sys.path` setup lines 28–31); all other
  Python files under `apps/api/` and `apps/worker/` (109 files, searched
  for `process_document_bytes`, `worker.documents`, `extract_segments`,
  `chunk_segments`, `validate_uploaded_bytes`, `sanitize_upload_filename`,
  `DocumentSecurityError`); `apps/api/app/documents_reindex.py` (read in
  full); `render.yaml` (read in full); `apps/api/render_entrypoint.py`
  (worker subprocess lines 75–76, 110–112); `infra/containers/Dockerfile.api`
  (`PYTHONPATH` line 6); `.github/workflows/` file list (no workflow
  references `Dockerfile.worker`).

## Source: AI-Platform/docs/dev/worker/gateway_allowlist_review.md

## Review notes (2026-12-05)

- The module is small and self-contained; its only dependency beyond the
  catalog is the gateway's `list_tools()` output shape (`name`,
  `side_effect`, `risk_level` as a plain string).
- Because nothing in production calls it, the allowlist can drift between
  reviews without anything noticing: a tool added to the gateway but allowed
  to no agent only shows up as an `info` finding when someone runs the review.
  Whether that gap matters is a lead decision — not verified whether a CI job
  or scheduled check runs this review.
- The `warn` for side-effect tools is advisory text only; enforcement is in
  `ProductionToolGateway.execute()`, not here. Do not treat a clean review
  result as proof that approval gating works — that is a different check.
- `review_allowlists()` assumes every tool dict has `name`, `side_effect`,
  and `risk_level` keys; a malformed entry would raise `KeyError` instead of
  producing a finding. Not verified whether any caller guards against that.

## Source: AI-Platform/docs/dev/worker/heartbeat_feed.md

## Review notes (2026-12-05)

- The module is dead code in production at base `64bee44`: tested, but with no
  caller and no API endpoint exposing it. If a dashboard needs it, the lead
  still has to wire an endpoint (or a worker caller) to `build_heartbeat_feed()`.
- `_parse()` is duplicated verbatim in `stale_recovery.py`. If either copy
  changes, the other should be checked.
- The `is_past` re-export exists for future callers; there are none yet.
- Not verified: whether any caller exists under `packages/`, `tools/`, or
  `apps/web/` (only `apps/worker/` and `apps/api/app/` were searched for
  imports); who writes `agent_instances.last_heartbeat_at` in production; and
  whether the two unit tests pass at base `64bee44` (they were read, not run).

## Source: AI-Platform/docs/dev/worker/queue.md

## Review notes (2026-12-05)

- Base commit `64bee44`; sources read live from the repo at that commit:
  `apps/worker/worker/queue.py` (145 lines, read in full),
  `apps/worker/worker/main.py` (1,053 lines; queue-related sections read),
  `apps/api/app/readiness.py` (read in full),
  `apps/api/app/dead_letter_api.py` (read in full),
  `apps/api/app/main.py` (readyz/dead-letter sections),
  `apps/api/app/config.py` (settings lines),
  `render.yaml` (read in full),
  `infra/containers/Dockerfile.worker` (read in full),
  `infra/containers/docker-compose.prod.yml` (worker service section),
  the `apps/worker/worker/` tree listing, and
  `tests/unit/test_worker_task_failure_path.py`,
  `tests/unit/test_worker_concurrency_p2.py`,
  `tests/unit/test_worker_tenant_isolation.py` (import lines).
- Facts, numbers, and dates above are as written in those sources.
- Not verified: any worker process running in production; a full-repo
  search for `enqueue_task` / `dequeue_task` callers (code search needs
  auth); DLQ retention/cleanup; direct unit coverage of `queue.py`.

## Source: AI-Platform/docs/dev/worker/run_timeline.md

## Review notes (2026-12-05)

- The `audit_events` query filters on `tenant_id` and `resource_id` only — unlike the API's `task_timeline`, it does not also filter `resource_type = 'task'`, so an `audit_events` row for a different resource type that happens to share the same `resource_id` would be included in the timeline.
- Sort ties are broken by `kind` alphabetically (`approval` before `audit` before `task`), because the sort key is `(str(at), kind)`; two events at the same timestamp do not keep insertion order.
- A pending approval request contributes one event (`approval requested: …`, detail `pending`); a decided one contributes two, the second stamped with `decided_at`.
- The `cost_usd` in the returned dict comes from the `tasks` row (`float(task["cost_usd"] or 0)`); where that figure is maintained is **not verified** (not checked in this task).
- Whether the two unit tests pass was **not verified** (they were read, not run).
- What "F10" refers to beyond the module docstring ("F10 Agent run timeline") is **not verified**.
- The database columns named above are as queried in the code; the migrations that create `tasks`, `audit_events`, and `approval_requests` were **not verified** in this task.

## Source: AI-Platform/docs/dev/worker/sandbox_limits_audit.md

## Review notes (2026-12-05)

- The audit is test-only in practice: its only caller is
  `tests/unit/test_sandbox_limits_audit_f02.py`. If the lead intends it as a
  production gate, it needs to be wired into a caller — e.g. called from
  `SkillSandboxRunner` before execution, or from `validate_skill_manifest` —
  because today nothing invokes it outside tests.
- The ceilings it enforces (512 MB, 2.0 CPUs, 128 PIDs) are stricter than the
  defaults `build_gvisor_command` uses (128 MB, 0.5 CPUs, 32 PIDs), so the
  default command passes with headroom; a manifest may request up to the
  ceiling without tripping the audit.
- `audit_manifest_limits` and `validate_skill_manifest` overlap on the
  1–120s timeout rule but are not connected: a manifest can pass validation
  while exceeding the audit's memory/CPU ceilings, and vice versa the audit
  does not check `allow_host_fs`, `allow_docker_socket`, permissions, or
  `allowed_tools`.
- `audit_command` does not verify the `--tmpfs` flags or the image name, and
  its `--volume=/:` forbidden fragment only catches a root mount written
  exactly that way; other host paths mounted read-only are allowed by design
  (`--volume=<workdir>:/workspace:ro` is the intended form).
- The `render.yaml` check found no worker service; if the worker is meant to
  run in production, that deployment gap is a separate open item for the lead.

## Source: AI-Platform/docs/dev/worker/skill_foundry.md

## Review notes (2026-12-05)

- `dry_run_plan` appends the message `"execution_policy.steps must be a
  list"` when there are *too many* steps (line 119) — the message text does
  not describe the actual condition. Cosmetic; the `ok: false` outcome is
  still correct.
- `MAX_PLAN_STEPS` (line 140) is defined after `dry_run_plan` uses it; this
  works because the name is resolved at call time, but moving it above the
  function would be clearer.
- The module docstring says promotion "needs human approval elsewhere" —
  the approval flow itself lives in the API skill routes, not here.
- Not verified: whether `POST /api/v1/skills/draft` and the dry-run route
  are reachable by the web UI in the deployed build (the routes are
  registered; the UI wiring was not checked in this task).
- Not verified: whether the worker image (`Dockerfile.worker`) is deployed
  anywhere outside `render.yaml`.
- Not verified: live behaviour of any of the above — all claims are from
  reading the code at base `64bee44`, not from running it.

## Source: AI-Platform/docs/dev/worker/skill_sandbox.md

## Review notes (2026-12-05)

- `build_gvisor_command()` is defined but never called in this module or
  any caller file checked; the gVisor hardening it describes is not
  exercised by `execute_skill()`. If the lead intends the gVisor path to be
  real, an execution adapter that calls it still has to be implemented —
  the module itself says so in its production error message.
- The free adapter's read-only restriction exists because timeouts are not
  propagated into gateway calls (in-code comment in `execute_skill()`); a
  timed-out thread keeps running, so a side-effect tool could complete
  after the caller saw a timeout. That is the stated reason the free
  adapter is read-only-only.
- `sandbox_limits_audit.py` duplicates the limits (`MAX_MEMORY_MB = 512`,
  `MAX_CPUS = 2.0`, `MAX_PIDS = 128`) and the required gVisor flags, but
  no caller of `audit_command()` / `audit_manifest_limits()` was found
  among the files checked — **not verified** whether it is wired into any
  CI or runtime check.
- The manifest default in `execute_skill()` falls back to the first allowed
  tool, or `knowledge_search` when none is declared, with
  `inputs["query"]` or the manifest name as the query.

## Source: AI-Platform/docs/dev/worker/soc_agent.md

## Review notes (2026-12-05)

- New page. Sources checked at base `64bee44`: `apps/worker/worker/soc_agent.py`
  (read in full), `apps/api/app/main.py` (import line 174, `sys.path` lines
  28–31, SOC routes `POST /api/v1/soc/events` and `POST /api/v1/soc/incidents`),
  `apps/worker/worker/main.py` (no `soc` reference), `render.yaml` (no worker
  service), `infra/containers/Dockerfile.worker` (exists, unreferenced by
  `render.yaml`), `migrations/versions/0007_p8_defensive_soc.py` (five SOC
  tables), `apps/api/app/db.py:885` (`db_session` commits on clean exit),
  `apps/web/src/screens/SocSecurityScreen.tsx` (`/soc/*` calls),
  `docs/SECURITY_SOC_ARCHITECTURE.md`, and a search over all 628 fetched
  `.py` files under the platform root for `soc_agent`, `ingest_security_event`,
  `correlate_incident`, `classify_event_mitre`, and `assert_asset_authorized`
  (only `apps/api/app/main.py`, `soc_agent.py` itself, and two unit tests match).
- Not verified: whether the live Render API serves base `64bee44`; how the
  incident status-update endpoint validates against `INCIDENT_STATES` (the
  constant is defined here but referenced by no other Python file); the RLS
  lines of migration `0007` (only the architecture doc's claim was read);
  test results for the two SOC unit tests.
- Open item for the lead: `soc_agent.py` lives under `apps/worker/worker/`
  but only ever runs inside the API process — consider moving it under
  `apps/api` (or documenting why it stays in the worker tree) so the
  location stops implying a worker job that does not exist. Also:
  `INCIDENT_STATES` is defined but unused anywhere else — either wire the
  status-update endpoint to it or drop it.

## Source: AI-Platform/docs/dev/worker/stale_recovery.md

## Review notes (2026-12-05)

- The module docstring ("long-degraded go to failed (re-queueable)") does
  not match the code: `plan_recovery()` moves long-degraded agents to
  `stopping`, not `failed`, because `degraded → failed` is not in
  `ALLOWED_AGENT_TRANSITIONS` (`packages/domain/domain/__init__.py:55-66`).
  Either the docstring should say `stopping`, or a `stopping → failed`
  step belongs somewhere. The "re-queueable" part is only true after a
  later `stopping → failed` move, since `FAILED → QUEUED` is the
  re-queue edge.
- `timedelta` is imported in `stale_recovery.py` but never used.
- The 90-second default in `plan_recovery()` matches the 90-second
  default of `settings.heartbeat_stale_seconds` used by
  `check_stale_agent_heartbeats()`, but the two are separate constants in
  separate files; changing one does not change the other.
- Callers outside `apps/worker/` were not verified: no repo-wide content
  search was run (no clone; see below). If the lead wires this module in,
  the `degraded → stopping` step will start firing in production for the
  first time — confirm something downstream handles `stopping` agents
  (today `stopping` is only reached, if at all, by other paths; not
  verified here).
- Sources checked at base `64bee44`: `apps/worker/worker/stale_recovery.py`
  (whole file, 66 lines); `apps/worker/worker/main.py`
  (`check_stale_agent_heartbeats`, `run_forever`, imports);
  `packages/domain/domain/__init__.py` (`AgentState`,
  `ALLOWED_AGENT_TRANSITIONS`, `validate_agent_transition`);
  `apps/api/app/config.py` (`heartbeat_stale_seconds`);
  `tests/unit/test_stale_recovery_f04.py`;
  `tests/unit/test_stale_recovery_applied_only.py`;
  `render.yaml` (whole file — no worker service);
  `infra/containers/Dockerfile.worker` (whole file); all other files under
  `apps/worker/worker/` (grep for `stale_recovery` / `plan_recovery` /
  `apply_recovery` — no hits).

## Source: AI-Platform/docs/faq/FAQ_ACCOUNT_RECOVERY_AR.md

## Review notes (2026-12-05)

- مدة الـ 30 دقيقة والاستخدام مرة واحدة مأخوذة من نصوص الواجهة (`authResetChoosePassword` و`authResetSent` بـ `translations.ts`)، مو من قراءة مباشرة لكود الخادم يلي بيولّد الرابط؛ الرقم متطابق بالنصين، بس ما تأكدنا منو بكود الباك إند.
- ما تأكدنا من وين بينبعت بريد الاستعادة بالضبط (Gmail أو خدمة تانية)، ولا من مدة وصولو المعتادة، فما انكتب شي عن مدة الانتظار.
- ما في نص بالواجهة عن مجلد الرسائل غير المرغوبة، فالصفحة ما بتنصح تفتحو — إذا بدك هالنصيحة تنضاف، لازم قرار من المالك.

## Source: AI-Platform/docs/faq/FAQ_ANDROID_AR.md

## Review notes (2026-12-05)

- صفحة جديدة. تأكدنا إنو الملف مو موجود بالأساس `39aaf91` (جلب raw رجّع 404).
- المصادر المقروءة بالأساس `39aaf91`: `docs/ANDROID_INSTALL.md`، `docs/ANDROID_PHONE_TEST.md`، `MASTER_PLAN_FULL_VERSION.md` (الأقسام 2 و6 و9)، `docs/faq/FAQ_PHONE_CONTROL_AR.md`، و`docs/faq/FAQ_INSTALL_APP_AR.md` (لنفس أسلوب الصفحات الشقيقة).
- كلمات الحالة من `MASTER_PLAN_FULL_VERSION.md`: التحكم بالهاتف "built, not live-tested" (القسم 2 والقسم 6).
- ملاحظة: صفحة `FAQ_PHONE_CONTROL_AR.md` بتعد `device.ping` و`device.sync` و`device.locate` و`notifications.read` أوامر عادية بتتنفذ فورًا، بينما `docs/ANDROID_PHONE_TEST.md` (القسم 4، D7) بيقول إنو التطبيق بيجاوب عليها `failed` مع `refused:not_supported_on_device`. هالصفحة اتبعت فحص الهاتف بخصوص سلوك الجهاز؛ الفرق ما انحل بعد، وبدّو تشغيل على جهاز حقيقي.
- مفتوح: إذا التثبيت فوق النسخة القديمة بيحافظ على تسجيل الدخول والبيانات — not verified، وما في مصدر مقروء بيقول.
- مفتوح: إذا التطبيق بينبّه بوجود نسخة جديدة — not verified، وما في مصدر مقروء بيذكر آلية تحديث داخل التطبيق.
- كل الأرقام والروابط من المصادر المذكورة؛ ما في ادعاء نجاح غير مختبر.

## Source: AI-Platform/docs/faq/FAQ_APPROVALS_AR.md

## Review notes (2026-12-05)

- كل الحقائق من الكود: `apps/api/app/main.py` (نقطتا `/api/v1/approvals` و`/api/v1/approvals/{approval_id}/decision`، ونقطة `propose-response` بحوالي السطر 5677، والصلاحيات `approval:decide` و`task:read`) و`apps/worker/worker/main.py` (إنشاء طلب الموافقة لما سياسة الاستقلالية تقرر `WAIT_FOR_APPROVAL`، بحوالي السطر 284، وانتهاء 24 ساعة عبر `utc_after(24)`) و`apps/api/app/services/plan_gate.py` (بوابة الخطة: `create_gate` و`approve-plan` و`reject-plan` و`cancel-plan` و`run`) و`apps/worker/worker/approval_timeout.py` (دالة `expire_pending_approvals`، وملاحظتها إنو ما فيه مستدعٍ إنتاجي إلها لسا) و`packages/contracts/contracts/__init__.py` (حقول `ApprovalDecisionRequest`: القرار `approved` أو `rejected`، والسبب إجباري من 1 لحد 2000 حرف) و`apps/api/app/helpers.py` (دالة `utc_after`).
- الصفحة ما ذكرت شاشة موافقات بالتطبيق لأنو شاشات التطبيق ما انفحصت بهالمهمة.
- بوابة الخطة ما إلها مدة انتهاء بالكود اللي انفحص؛ ما انذكر انتهاء تلقائي إلها لأنو غير مؤكد.

## Source: AI-Platform/docs/faq/FAQ_ATTACHMENTS_AR.md

## Review notes (2026-12-05)

- حدود الصور والمستندات من الكود مباشرة، مو من تجربة حية: `apps/web/src/attachments/attachmentsApi.ts` و`apps/api/app/main.py` و`apps/worker/worker/documents.py`.
- اسم الملف الطويل بينقص لـ 255 حرفًا على الخادم (`sanitize_upload_filename`)، وما تأكدنا إذا واجهة الويب بتخبر المستخدم بهالشي.
- التسجيل الصوتي له مسار منفصل (تفريغ صوتي) وما انشمل بهالصفحة لأنه مو إرفاق ملف.

## Source: AI-Platform/docs/faq/FAQ_DOCUMENTS_AR.md

## Review notes (2026-12-05)

- كل الحقائق من الكود: `apps/api/app/main.py` (رفع المستند: `POST /api/v1/documents/upload` بالسطور 4764-4838؛ القائمة: `GET /api/v1/documents` بالسطر 4300؛ التسجيل: `POST /api/v1/documents` بالسطر 4307؛ الحالة: `GET /api/v1/documents/{document_id}` بالسطر 4326؛ الحذف: `DELETE /api/v1/documents/{document_id}` بالسطر 4840؛ البحث: `GET /api/v1/knowledge/search` بالسطر 4877؛ تأسيس الردود بالمستندات بالسطور 3197-3205) و`apps/worker/worker/documents.py` (الأنواع المقبولة والحدود بالسطور 14-64؛ التحقق بالسطور 96-152؛ الاستخراج بالسطور 163-236؛ التقطيع بالسطور 238-271؛ المعالجة الكاملة بالسطور 273-358) و`packages/contracts/contracts/__init__.py` (حقول طلب الرفع بالسطور 427-435) و`apps/api/app/services/knowledge.py` (البحث الهجين بالسطور 75-135: 65% دلالي و35% كلمات، مقتطف 320 حرف، بس المستندات `indexed`).
- أسماء الأزرار والشاشات بواجهة الويب ما انقرأت بهالمهمة، فما انكتبت: كل الوصف هون عن واجهة البرمجة (API) وسلوك الخادم.
- اسم نموذج التضمين المستعمل ما تأكد من المصادر اللي انقرأت، فما انكتب.
- إذا ملف التخزين نفسه بينمسح عند حذف المستند، وكيف بيوصل الملف للتخزين عند التسجيل من غير رفع، وتفاصيل ترتيب نتائج الذاكرة مع المستندات: كلها غير مؤكدة من المصادر اللي انقرأت بهالمهمة.

## Source: AI-Platform/docs/faq/FAQ_EXPORT_AR.md

## Review notes (2026-12-05)

- كل الأرقام والحدود بهالصفحة مأخوذة من قراءة مباشرة لكود الخادم: حد الـ 2000 رسالة للمحادثة من `export_conversation` بـ `main.py`، وحجب العناصر الحساسة وغياب التضمينات من `memory_export.py`، وحد الـ 5000 سطر والأعمدة من `audit_export.py`.
- ما انقرأ كود الواجهة (`apps/web`) بهالمهمة — بحث GitHub عن الكود بيحتاج تسجيل دخول — فما منعرف إذا في زر تصدير بالواجهة أو وين مكانو بالضبط، وهاد مكتوب بالصفحة على إنو غير مؤكد.
- ما انعمل بحث شامل عن روابط تصدير تانية برا `main.py` وملفي التصدير (`memory_export.py` و`audit_export.py`)، فإذا في رابط تصدير تاني بملف تاني، ما انذكر هون.
- ما تأكدنا إذا روابط التصدير مشمولة بتوثيق الـ API أو بالدليل داخل التطبيق، فالصفحة ما بتحيل على مكان تاني بالواجهة.

## Source: AI-Platform/docs/faq/FAQ_INSTALL_APP_AR.md

## Review notes (2026-12-05)

- ما تأكدنا من هون إنو تنزيل ملف Actions من مستودع عام بدّو فعلًا حساب مسجّل دخول (بدّو فحص بمتصفح مو مسجّل دخول)؛ الادعاء ضل مكتوب متل ما هو بـ `docs/ANDROID_INSTALL.md`.
- "أول تحميل ممكن ياخد حتى دقيقة" و"الإنترنت عبر بيانات الموبايل لـ onrender.com" ما انختبروا بعد من التلفون؛ ضلّوا مكتوبين متل ما هنن بـ `docs/ANDROID_INSTALL.md`.
- كل شي مستخدم هون مجاني: GitHub Actions على المستودع العام، والاستضافة المجانية، ومفتاح التوقيع التجريبي. (المصدر: `docs/ANDROID_INSTALL.md`)
- فحص الروابط (المهمة 424، 2026-12-05): صُحّح مرجعان عاريان ANDROID_INSTALL.md إلى `docs/ANDROID_INSTALL.md` (الهدف موجود عند الأساس 64bee44؛ وهذه صيغة الملف نفسه، مستخدمة 19 مرة في مواضع أخرى منه). باقي الروابط النسبية في هذا الملف سليمة عند الأساس 64bee44.

## Source: AI-Platform/docs/faq/FAQ_INVITES_AR.md

## Review notes (2026-12-05)

- ما في بالواجهة طريقة لتعديل رمز موجود (تغيير عدد الاستخدامات أو إضافة انتهاء) — بس إنشاء وإلغاء. (المصدر: `apps/web/src/screens/KnowledgeAndGovernanceScreens.tsx`)
- غير مؤكد: ما تأكدنا من الكود إن كان رابط الدعوة `/?invite=<الرمز>` بيعبّي حقل رمز الدعوة تلقائيًا بصفحة التسجيل أو لأ.
- غير مؤكد: ما تأكدنا من الكود إن كان التسجيل عبر Google بيقبل رمز دعوة أو لأ؛ خطوات الدعوة الموثقة هون هي للتسجيل بالبريد وكلمة المرور.
- غير مؤكد: القائمة بتعرض عدد استخدامات كل رمز بس، وما تأكدنا إن كان في طريقة للمالك يعرف مين استخدم كل رمز بالاسم أو البريد.

## Source: AI-Platform/docs/faq/FAQ_LANGUAGE_AND_NIGHT_MODE_AR.md

## Review notes (2026-12-05)

- أسماء الأزرار والخيارات مأخوذة من نصوص الواجهة بـ `translations.ts`، بس ما تأكدنا من الكود وين بالضبط بيظهر زر التبديل السريع (بأي شاشة أو قائمة)، ولا إنو اختيار اللغة أو المظهر بينحفظ بعد تسجيل الخروج والرجوع — هاد ما انكتب هون لأنو ما تأكدنا منو.
- ما في نص بالواجهة عن وضع "تلقائي" بيتبع إعدادات الجهاز؛ الخيارات الموجودة بس نهاري وليلي.

## Source: AI-Platform/docs/faq/FAQ_LIMITS_AR.md

## Review notes (2026-12-05)

- الأرقام 10-45 ثانية و3-15 ثانية منقولة متل ما هي من الصفحة المصدر، بس مصدر قياسها مو مسمّى: المراجعة الثانية للصفحة المصدر (2026-12-05) لقت إنو هالنطاقين مو موجودين بـ `release/V0_1_KNOWN_LIMITS.md` ولا بـ `DISASTER_RECOVERY.md` ولا بـ `AI_STATE.md` على `main`، فهن أرقام مقيسة بلا وثيقة مصدر مسماة — انحفظوا متل ما هن، وما تغيّروا.
- حد Neon: الصفحة المصدر بتقول "account cap 360000 s per month"، ومراجعتها نفسها بتقول الصياغة الصحيحة هي 100 CU-hours لكل مشروع بالشهر (Neon Free plan)، وإنو 360000 ثانية = 100 ساعة بس عند 1 CU؛ عند الحد الأدنى 0.25 CU نفس الحصة بتكفي حوالي 400 ساعة تشغيل. التعديل لسا بانتظار قرار القائد، فهالصفحة حافظت على صياغة الصفحة المصدر. المصدر: `docs/FREE_TIER_LIMITS_AND_MONITORING.md` — ملاحظات المراجعة؛ https://neon.com/docs/introduction/plans
- فجوة مو مذكورة بالجدول: Render بيعطي 750 ساعة مجانية لكل مساحة عمل بالشهر؛ خدمة وحدة شغّالة دائمًا بتستهلك 720 ساعة بشهر 30 يوم و744 ساعة بشهر 31 يوم. المصدر: ملاحظات مراجعة الصفحة المصدر؛ https://render.com/docs/free — لسا مفتوحة.
- فحص Neon المخطط لـ 2026-12-31 هو فحص مخطط، مو منتهي (التاريخ بالمستقبل بالنسبة لهي المراجعة بتاريخ 2026-12-05).
- "مرفقات محفوظة 14 يومًا": مو متأكد منو — هو قيمة بإعدادات المستودع، والافتراضي عند GitHub هو 90 يومًا. "مرفقات فحص الدخان يوم واحد" متأكد منو بالملف `.github/workflows/a30-android-smoke.yml` (سطر 62، `retention-days: 1`) حسب مراجعة الصفحة المصدر.
- "مهام 24 ساعة" ببطاقة `/admin/health`: مو متأكد منو من المصادر المقروءة؛ انحفظ متل ما هو بالصفحة المصدر وما انذكر هون كرقم.
- ما تأكدنا من وين بالضبط بيظهر سطر "الخادم عم يصحى" (أي شاشة/أي طلب)، غير إنو المكوّن `WakingHint` بينعرض لما يكون في تحميل بطيء شغّال؛ التفاصيل عن الشاشات المحددة مو موجودة بالكود يلي انقرا. (نفس ملاحظة `docs/faq/FAQ_SLOW_START_AR.md`.)
- "حتى دقيقة" هو الحد الأقصى المكتوب بالكود (`WakingHint.tsx`) وبدليل التثبيت، بس ما انقاس فعليًا من هون؛ إذا طلع أبطأ من دقيقة باستمرار، لازم يتعدّل الرقم. (نفس ملاحظة `docs/faq/FAQ_SLOW_START_AR.md`.)
- حالة العناصر حسب كلمات الحالة بالخطة الرئيسية: تلميح الصحيان built (مو مختبَر على جهاز حقيقي)؛ تصحيح الإقلاع البارد held؛ التنبيهات التلقائية off والملخص اليومي built.

## Source: AI-Platform/docs/faq/FAQ_MEMORY_AR.md

## Review notes (2026-12-05)

- كل الحقائق من الكود: `apps/web/src/screens/KnowledgeAndGovernanceScreens.tsx` (شاشة `MemoryScreen`) و`apps/api/app/main.py` (حذف العنصر: `DELETE /memory/items/{item_id}` بيمسح المحتوى والتضمين، وتعديله `PATCH /memory/items/{item_id}`) و`apps/web/src/subscriber/SubscriberMemoryBrowser.tsx` (عرض «ذاكرتي»).
- كيف بتستعمل الذاكرة بالردود (هل كل عنصر نشط بيدخل بسياق المحادثة تلقائيًا أم بس بالبحث) ما تأكدت من الكود بهالمهمة، فما انكتبت.
- الفرز التلقائي للعناصر الجديدة موصوف متل ما بيعرضه الكود (قبول/مراجعة/رفض من الخادم)، من غير تفاصيل خوارزميته لأنها مو موثقة بالواجهة.
- مراجعة 2026-12-05 (task 372): أُضيف قسم التصدير وقسم الاحتفاظ وانتهاء الصلاحية، وتصحيحات صغيرة (زر الحفظ معطّل حتى تملّي العنوان والمحتوى؛ رفض الأسرار؛ منع التكرار الحرفي؛ التعديل والحذف ومسح النسخ القديمة). المصادر الجديدة: `apps/web/src/subscriber/SubscriberMemoryBrowser.tsx` (زر «تصدير الذاكرة» بينزّل `a30-memory-YYYY-MM-DD.json` عبر `GET /api/v1/memory/export`) و`apps/api/app/services/memory_export.py` (الحالات المصدّرة active وcandidate وsuperseded؛ حجب confidential وrestricted مع `withheld_sensitive`؛ بلا تضمينات) و`apps/api/app/services/memory_retention.py` (مهمة التقاعد بلا مشغّل إنتاجي، وافتراضيًا تجربة جافة) و`apps/worker/worker/main.py` (مسح الاحتفاظ بشغّل محادثات بس) و`docs/DATA_SAFETY.md` (النسخة الاحتياطية `scripts/backup_export.py`: 30 جدولًا؛ وقائمة ما بيتصدّر أبدًا) و`apps/web/src/screens/memoryPinExpiry.ts` (يوم الانتهاء بينحسب لآخره 23:59) و`apps/web/src/App.tsx` (البحث 100 عنصر بالصفحة).
- توضيح مهم عن التصدير: عبارة «ما فيه زر تصدير بالواجهة» صحيحة بس عن شاشة «الذاكرة طويلة الأمد» نفسها (`MemoryScreen` ما فيها زر تصدير، وهاد موثق كمان بـ `docs/cards/CARD_MEMORY_AR.md`)، بس مو صحيحة كتعميم على كل الواجهة: عرض «ذاكرتي» فيه زر «تصدير الذاكرة» (`translations.ts`: `subMemoryExport`)، معروض من `apps/web/src/subscriber/index.tsx` عبر `SubscriberPanels` بـ `App.tsx`، وإله اختبار (`apps/web/tests/unit/memory-export-button.test.tsx`). الصفحة هون بتوثّق الفرق بين العرضين بدل التعميم.
- ما تأكد بعد: هل علامات حداثة الذاكرة (fresh / aging / stale من `apps/api/app/services/memory_freshness.py`) بتنعرض بالواجهة أو بتنستعمل بالردود — ما لقيت إلها استدعاء بـ `main.py`، فما انكتبت. كمان ما تأكد إذا صفوف الذاكرة المحذوفة بتنمسح فيزيائيًا من قاعدة البيانات بأي مهلة، فالصفحة بتقول بس إنه ما فيه مهلة موثقة.

## Source: AI-Platform/docs/faq/FAQ_NOTIFICATIONS_AR.md

## Review notes (2026-12-05)

- كل الحقائق من الكود: `apps/web/src/components/chrome.tsx` و`apps/web/src/App.tsx` (الجرس وعدّاد غير المقروء)، `apps/web/src/screens/KnowledgeAndGovernanceScreens.tsx` (شاشة الإشعارات وزر «تعليم كمقروء»)، `apps/api/app/notification_prefs.py` (الأنواع الخمسة القابلة للإيقاف، الافتراضي شغّال)، `apps/worker/worker/main.py` (إشعار المهمة)، `apps/api/app/services/gmail_token_maintenance.py` (تحذير قبل يومين، توكن الاختبار 7 أيام)، `apps/api/app/services/monitors.py` (المهام العلقانة 6 ساعات، الموقع كل 6 ساعات، للمالكين فقط، مطفي بلا راية المشغّل)، `apps/api/app/services/budget_warnings.py` (تحذير الميزانية)، `apps/api/app/digest_api.py` (الملخص اليومي)، `apps/web/src/subscriber/QuietHoursPanel.tsx` (ساعات الهدوء).
- الملخص اليومي وتحذير الميزانية مو ضمن الأنواع الخمسة اللي بلوحة التفضيلات؛ ما تأكدنا إذا إلهم زر إيقاف منفصل.
- ملاحظة القائد أن توكنات التحديث المنتهية بتنمسح يوميًا ما تأكدت من آليتها بالكود اللي انقرأ بهالمهمة، فما انكتبت بالصفحة.
- طريقة وصول الإشعار للمستخدم برا التطبيق (بريد أو دفع) ما لقينا لها دليل بالملفات اللي انقرأت، فالصفحة بتقول إنها داخل التطبيق بس.

## Source: AI-Platform/docs/faq/FAQ_PHONE_CONTROL_AR.md

## Review notes (2026-12-05)

- كل الحقائق من الكود: `apps/api/app/device_command_policy.py` (القائمة الكاملة 17 نوعًا مع الحدود: اهتزاز حتى ثانيتين، حافظة حتى 300 حرف، رابط `https` حتى 2000 حرف، رنين حتى 20 ثانية، إشعار حتى 300 حرف) و`apps/api/app/device_pairing.py` (الرمز 8 أحرف صالح 10 دقائق، استعمال واحد، التوكن بنطاق الأوامر فقط، حد 50 أمرًا معلقًا، حد 10 محاولات اقتران) و`apps/web/src/devices/DevicePairing.tsx` (خطوات الاقتران بالواجهة) و`apps/web/src/screens/DeviceCommandsPanel.tsx` (أزرار الموافقة والرفض) و`apps/android/app/src/main/java/com/a30/executive/phonecontrol/PhoneControlSection.kt` (إدخال معرّف المساحة والرمز بالهاتف) و`apps/android/app/src/main/java/com/a30/executive/phonecontrol/Models.kt` (الأنواع السبعة اللي بينفذها التطبيق فعليًا، ورفض كل شي تاني بـ `refused:not_supported_on_device`).
- نموذج تسجيل الجهاز بالويب بيبعت المنصة `android` وإصدار النظام `11` بشكل ثابت؛ ما تأكدنا إذا كان هاد مجرد قيمة افتراضية بالواجهة أم قيد فعلي.
- آلية استلام الهاتف للأوامر (استطلاع دوري) موصوفة بشكل عام؛ تفاصيل التردد ما انذكرت لأنها مو موثقة بالملفات اللي انقرأت.

## Source: AI-Platform/docs/faq/FAQ_PRIVACY_AR.md

## Review notes (2026-12-05)

- صفحة `privacy.html` العامة تقول «يمكنك طلب حذف حسابك وبياناتك
  في أي وقت من شاشة المساعدة والدعم»، وهي صيغة طلب لا زر حذف
  ذاتي، وهذا متوافق مع الكود (لا يوجد `DELETE /me`). لكن لا يوجد
  في الكود نموذج «طلب حذف» مخصص — الطلب عمليًا رسالة تواصل عبر
  شاشة الدعم. إن أراد المالك زر طلب حذف صريح، فهذه ميزة جديدة.
- `docs/DATA_SAFETY_AR.md` يقول «لا يوجد زر تصدير في الواجهة»،
  والمقصود به تصدير خلفي كامل للمالك (سكربت سطر أوامر فقط)؛ أما
  تصدير المستخدم لنفسه فموجود («مساحتي ← تصدير بياناتي»، يُجمَّع
  في المتصفح). الصفحة توضّح الفرق، ولم تغيّر أيًا من المصدرين.
- `docs/PRIVACY_NOTE_AR.md` يشير إلى أن `privacy.html` كانت تقول
  إن البيانات على خوادم Render؛ النسخة الحيّة في هذا الالتزام
  تذكر Neon وتذكر PostHog، فهذه الملاحظة لم تعد قائمة.
- لم يُتحقق حيًا من أن النسخة المنشورة على Render تشغّل هذا
  الالتزام بالذات، ولا من عمل التنظيف اليومي والنسخ الأسبوعي على
  الإنتاج — كل ما سبق من قراءة الكود والوثائق.

## Source: AI-Platform/docs/faq/FAQ_SIGN_IN_HELP_AR.md

## Review notes (2026-12-05)

- حسب ملاحظات القائد (11:46): التوكنات المنتهية (refresh tokens) بتنمسح يوميًا، فجلسة قديمة منتهية ما رح ترجع لحالها — سجّل دخول من جديد.
- ما تأكدنا من الكود إنو في قفل بعد عدد محاولات فاشلة أو لأ؛ التطبيق ما بيعرض رسالة عن هيك قفل، فما انكتب شي عنو هون.
- زر "أظهر كلمة المرور" موجود بشاشة الدخول حسب نصوص الواجهة، بس ما تأكدنا من مكانو بالضبط بالشاشة من الكود.

## Source: AI-Platform/docs/faq/FAQ_SLOW_START_AR.md

## Review notes (2026-12-05)

- "حتى دقيقة" هو الحد الأقصى المكتوب بالكود (`WakingHint.tsx`) وبدليل التثبيت، بس ما انقاس فعليًا من هون؛ إذا جرّبت وطلع أبطأ من دقيقة باستمرار، لازم يتعدّل الرقم.
- ما تأكدنا من وين بالضبط بيظهر سطر "الخادم عم يصحى" (أي شاشة/أي طلب)، غير إنو المكوّن `WakingHint` بينعرض لما يكون في تحميل بطيء شغّال؛ التفاصيل عن الشاشات المحددة مو موجودة بالكود يلي انقرا.
- المكوّن الحقيقي موجود بـ `apps/web/src/components/WakingHint.tsx`، مو بـ `apps/web/src/WakingHint.tsx`.

## Source: AI-Platform/docs/faq/FAQ_TASKS_AR.md

## Review notes (2026-12-05)

- مراجعة هاي الصفحة (مهمة 371، دفعة 10): أضيفت أقسام «شو هي الخطة؟» و«المهام الفرعية» و«الموافقة على الخطة» و«صندوق الموافقات»، وفقرة «إلغاء خطة كاملة»، وبندين بقائمة «شو لسا مو موجود»، وملاحظة عن الحالات اللي بتظهر بالإنجليزي. باقي الأقسام متل ما كانت من دفعة 9، وما تغيّر فيها شي.
- كل الحقائق من الكود على الأساس 39aaf91: `apps/web/src/screens/CoreScreens.tsx` (شاشة `TasksScreen`: الإنشاء بالجملة ويدويًا، القوالب، الحالات، التحديث كل 3 ثوانٍ، الإلغاء وإعادة المحاولة، التصفية) و`apps/web/src/components/TaskTree.tsx` (قسم «المهام الفرعية» بتفاصيل المهمة: التحديث كل 4 ثوانٍ، أزرار الموافقة على الخطة ورفضها وإلغائها، زر المراجعة) و`apps/api/app/main.py` (نقاط `/tasks`: إنشاء وعرض وإلغاء وإعادة فقط، بلا تعديل أو حذف؛ `/tasks/plan`؛ `/approvals` و`/approvals/{id}/decision`) و`apps/api/app/services/planner.py` (الخطة 3 خطوات؛ الغامض بيرجع أسئلة توضيحية؛ الممنوع بينرفض) و`apps/api/app/services/plan_gate.py` (بوابة الموافقة على الخطة: `pending_approval`، موافقة/رفض/إلغاء، التشغيل مرفوض 409 أثناء الانتظار) و`apps/api/app/services/plan_subtasks.py` (كل خطوة بتصير مهمة فرعية) و`apps/api/app/services/task_tree.py` (حد 8 مهام فرعية، مستوى واحد، ميزانية الأبناء ما بتتجاوز ميزانية الأم) و`apps/api/app/services/task_review.py` (المراجعة 0-100، النجاح من 60، إعادة وحدة كحد أقصى) و`apps/worker/worker/main.py` (العامل بينشئ طلب موافقة وبوقف المهمة `awaiting_approval` لما السياسة بتطلب موافقة؛ تسليم نتيجة المهمة للمحادثة) و`apps/worker/worker/approval_timeout.py` (تنظيف الطلبات المنتهية ما إله مستدعٍ بالإنتاج بعد؛ الانتهاء بينفحص وقت القرار) و`apps/web/src/screens/KnowledgeAndGovernanceScreens.tsx` (شاشة `ToolsAndApprovalsScreen`: الفلاتر، الموافقة/الرفض الجماعي للمعلّقة بس) و`packages/contracts/contracts/__init__.py` (حقول `TaskCreateRequest`: العنوان حتى 300 حرف، الأولوية 1-5، الموعد النهائي والاعتماديات والميزانية؛ `PlanExecuteRequest`: الموافقة على الخطة بتحتاج إنشاء مهمة ومهام فرعية).
- الأولوية الافتراضية بالنموذج اليدوي هي 2، بينما الافتراضي بالواجهة البرمجية هو 3؛ ما انذكرت الأرقام بالصفحة عشان ما تلخبط القارئ.
- أنواع المهام الداخلية (مثل النوع العام) ما انشرحت لأنها ما بتظهر بواجهة الشاشة.
- حالة الخطة بعد الموافقة هي `blocked` حسب الكود (`plan_gate.py`)، مع إن كلمة «محجوبة» بالردود العربية للمحادثة (`main.py`) هي ترجمة نفس الحالة؛ بالجدول بتظهر بالإنجليزي لأن مفاتيح حالات الشاشة ما فيها `blocked` ولا `pending_approval` ولا `awaiting_approval`.
- تنفيذ المهارات (skills) موقوف بالإنتاج حسب الخطة الرئيسية، فما انشرح هون؛ طلبات الموافقة اللي بالصندوق هي لمهام وردود حوادث، مو لتنفيذ مهارات.
- حالة المهام والموافقات حسب الخطة الرئيسية (`MASTER_PLAN_FULL_VERSION.md`، قسم 2): الموجات 1-8، ومنها المهام والموافقات، built, deployed. التخطيط متعدد الوكلاء كموجة لسا planning only.

## Source: AI-Platform/docs/handover/ACCOUNTS_MAP.md

## Review notes (2026-12-05)

- The SMTP provider is not named in the repo: `render.yaml` and
  `apps/api/app/email.py` carry only the `SMTP_*` setting names, and the
  weekly-digest workflow refers to "the transactional mail account". The
  provider name has to come from the owner's Render dashboard; it is not
  guessed here.
- Two frontend hosts exist in the sources: Render static
  (`https://ai-platform-0f4e.onrender.com`, named as the web address in
  `docs/OPERATOR_RUNBOOK.md`) and Cloudflare Pages
  (`https://a30-ai-executive.pages.dev`, still probed daily by
  `a30-uptime-monitor.yml`). Which one is the current canonical frontend is
  not settled in the docs — the lead should confirm.
- `docs/PRODUCTION_DEPLOYMENT_GUIDE.md` line 69 notes
  `PUBLIC_APP_URL=https://a30-ai-executive.pages.dev` while `render.yaml`
  sets `PUBLIC_APP_URL` to the Render web URL; that mismatch is the same
  open question as above.
- The Neon cap wording: `docs/FREE_TIER_LIMITS_AND_MONITORING.md` says
  "account cap 360000 s per month" in its table and corrects it to 100
  CU-hours per project per month in its review notes; this page uses the
  corrected wording and says so.
- No Arabic text in this file, so the tanwin rule in
  `apps/web/src/i18n/arCopy.test.ts` does not apply here; the file was read
  first per task rules.

## Source: AI-Platform/docs/handover/FREE_TIER_EXPIRY_CALENDAR.md

## Review notes (2026-12-05)

- The exact reset day of the monthly Neon and Render pools is not stated in
  the repo docs: both are "per month" allowances, and the day the counter
  resets is the account/workspace billing date, which has to be read from
  the Neon and Render dashboards. Do not assume the 1st of the month.
- The "artifacts kept 14 days" figure in
  `docs/FREE_TIER_LIMITS_AND_MONITORING.md` is unverified — GitHub's default
  is 90 days and the per-workflow settings above differ (1, 7, 14, 90). The
  14-day value is a repo Settings value, not a GitHub default.
- The weekly backup weekday is not in the repo: the schedule lives in the
  external Instinct backup task. The backup workflow's commented-out cron
  (`0 3 * * 0`, Sunday) is the manual alternative, not the live schedule.
- The 2026-12-24 suspension timestamp (`2026-12-24T14:15:50Z`) is quoted
  from `docs/DISASTER_RECOVERY.md`; the exact time was not independently
  verified in this task.
- The Neon check dated 2026-12-31 is a planned check copied from
  `docs/release/V0_1_KNOWN_LIMITS.md`, not a completed check.
- No Arabic text in this file, so the tanwin rule in
  `apps/web/src/i18n/arCopy.test.ts` does not apply here; the file was read
  first per task rules.

## Source: AI-Platform/docs/handover/HANDOVER_CHECKLIST.md

## Review notes (2026-12-05)

- Every file named above was checked to exist in this worktree at base
  `a0ebc176` before writing this page.
- The 17-kind allowlist count was counted from `COMMAND_ALLOWLIST` in
  `apps/api/app/device_command_policy.py` (13 original kinds plus
  `device.vibrate`, `device.clipboard_set`, `device.open_url`, `device.ring`).
- The restore proof (2026-12-03, 50 tables) is taken from the
  `docs/DISASTER_RECOVERY.md` banner and its review notes; the exact row counts
  were not re-verified in this task.
- No Arabic text in this file, so the tanwin rule in
  `apps/web/src/i18n/arCopy.test.ts` does not apply here; the file was read
  first per task rules.
- `docs/INDEX.md` was not updated to list this new `docs/handover/` folder:
  this task creates one file only, so the index still has to be updated by
  the lead if the folder should be listed there.
- Link check (task 424, 2026-12-05): fixed one bare DISASTER_RECOVERY.md reference to `docs/DISASTER_RECOVERY.md` (target exists at base 64bee44; the file's own convention is the `docs/`-prefixed form, used 5 times elsewhere in this file). All other relative links in this file checked OK at base 64bee44.

## Source: AI-Platform/docs/handover/INCIDENT_QUICK_CARD.md

## Review notes (2026-12-05)

- The daily refresh-token sweep is from the lead's note (2026-12-05 11:46);
  its code location was not pinned in this task, so the claim is attributed
  to the lead, not to a file.
- "Render Postgres suspended 2026-12-24" is stated in
  `docs/DISASTER_RECOVERY.md` (status banner and §1); the exact expiry
  timestamp there (`2026-12-24T14:15:50Z`) was not re-verified here.
- `docs/OPERATOR_RUNBOOK.md` still carries a 2026-12-03 note saying GitHub
  Actions was failing account-wide since 2026-11-30; `docs/DISASTER_RECOVERY.md`
  says Actions is healthy again as of 2026-12-04. This card follows the
  newer statement and does not repeat the stale one.
- No Arabic wording in this file; `apps/web/src/i18n/arCopy.test.ts` was
  read first per protocol (tanwin-then-alef, `sfStep2` has no "(manifest)").
- Link check (task 424, 2026-12-05): fixed one bare DISASTER_RECOVERY.md reference to `docs/DISASTER_RECOVERY.md` (target exists at base 64bee44; the file's own convention is the `docs/`-prefixed form, used 7 times elsewhere in this file). All other relative links in this file checked OK at base 64bee44.

## Source: AI-Platform/docs/handover/LOCKDOWN_QUICK_CARD.md

## Review notes (2026-12-05)

- New page, no code changed. Base `64bee44`, branch
  `muse/p11-lockdown-card`.
- Sources read live from the repo at base `64bee44`:
  `apps/api/app/lockdown.py` (whole file),
  `apps/api/app/main.py` (lockdown call sites),
  `apps/api/app/deps.py` (`get_current_context`, `require_tier`),
  `apps/web/src/App.tsx` (`FreezeNotice`),
  `apps/web/src/admin/security/LockdownStatusPanel.tsx`,
  `apps/web/src/i18n/translations.ts` (lockdown and freezeNotice keys),
  `render.yaml`, `docs/OPERATOR_RUNBOOK.md`,
  `docs/handover/INCIDENT_QUICK_CARD.md`,
  `docs/handover/WHO_DOES_WHAT.md`, and the unit tests
  `tests/unit/test_web_lockdown_panel.py`,
  `tests/unit/test_web_alert_lockdown.py`,
  `tests/unit/test_web_freeze_notice_i18n.py`.
- `docs/handover/HANDOVER_CHECKLIST.md`,
  `docs/OPERATIONS_RUNBOOK.md`, and `docs/RUNBOOK_QUICKSTART.md` were
  checked and do not mention lockdown.
- Open items for the lead: confirm the live Render values of
  `A30_LOCKDOWN` / `A30_LOCKDOWN_ALLOWED_EMAILS` and the intended
  allowlist; confirm whether the `invited` bypass is intentional for
  the lockdown period; confirm whether the freeze banner should
  re-check `/public/status` after load so a mid-session lockdown shows
  without a reload.

## Source: AI-Platform/docs/handover/MONTHLY_ROUTINE.md

## Review notes (2026-12-05)

- No monthly routine existed in the repo before this page: the runbooks
  cover daily/weekly operation (`docs/OPERATOR_RUNBOOK.md`,
  `docs/OPERATIONS_RUNBOOK.md`) and the free-tier doc lists the unmonitored
  items, but no document sets a monthly cadence. The cadence and the
  time estimates on this page are set by this page, not quoted from a
  source — the checks themselves are all sourced.
- The `pip-audit` / `bandit` / `npm audit` commands are quoted from
  `.github/workflows/a30-source-validation.yml` (repo root); that workflow
  is PR-only, so running them by hand monthly is this page's proposal, not
  a documented procedure.
- The Neon "100 CU-hours per project per month" wording comes from the
  review notes of `docs/FREE_TIER_LIMITS_AND_MONITORING.md`, not its table
  (which still says "account cap 360000 s per month").
- The exact monthly reset day for Neon and Render is not in the repo; see
  `docs/handover/FREE_TIER_EXPIRY_CALENDAR.md` review notes.
- The server allowlist is 17 kinds now (13 plus `device.vibrate`,
  `device.clipboard_set`, `device.open_url`, `device.ring`) and expired
  refresh tokens are swept daily — both are automatic and need no monthly
  step; they are recorded here so the monthly reviewer does not go looking
  for them. Sources: `apps/api/app/device_command_policy.py`
  (`COMMAND_ALLOWLIST`); `apps/worker/worker/main.py`
  (`A30_CREDENTIAL_SWEEP_INTERVAL_SECONDS` default 86400).
- No Arabic text in this file, so the tanwin rule in
  `apps/web/src/i18n/arCopy.test.ts` does not apply here; the file was read
  first per task rules.

## Source: AI-Platform/docs/handover/OWNER_ACTIONS_NEEDED.md

## Review notes (2026-12-05)

Task 367 (branch `muse/p10-owner-actions`, base `39aaf91`): new page. Method:
git-free — `docs/handover/OWNER_ACTIONS_NEEDED.md` fetched at base `39aaf91`
(HTTP 404, confirmed new); sources fetched live via raw.githubusercontent.com
at `39aaf91` (HTTP 200): `docs/ANDROID_PHONE_TEST.md`,
`docs/AR_REVIEW.md`, `docs/V1_ACCEPTANCE.md`, `docs/OPEN_ITEMS.md`,
`docs/FINISH_LINE.md`, `MASTER_PLAN_FULL_VERSION.md`;
`docs/dev/CI_ROUTE_OPTIONS.md` fetched HTTP 404 at base `39aaf91`, so the CI
route choice in section 3 is taken from `V1_ACCEPTANCE.md` /
`OPEN_ITEMS.md` / `FINISH_LINE.md` item 9 instead, as the task directs.

- Phone checks (section 1): steps copied exactly from
  `ANDROID_PHONE_TEST.md` sections 1–4 (checks 1–15, A1–A6, C1–C9, D1–D9)
  and `FINISH_LINE.md` items 1–3; item 2 has no check in
  `ANDROID_PHONE_TEST.md` yet, stated as written in `FINISH_LINE.md` /
  `V1_ACCEPTANCE.md` C7. Numbers kept: "v2.1.0 (3)", 14-day artifact
  retention, 10-minute pairing code, 15-second poll, 2000 ms vibrate max,
  20 s ring max, 120 s expiry.
- Arabic review (section 2): 594 rows, 591 new + 3 changed, 26 OK, 568 open
  — all from `AR_REVIEW.md` header and its task-33/task-182 review notes.
  The "$" vs "دولار" question names the live values from the task-33 note
  (row 447 live "التكلفة ($)", row 510 `unitUsd` "دولار"). No Arabic wording
  was added or changed in this page beyond copying the source strings
  verbatim; tanwin-then-alef (ًا) as in the sources.
- CI route (section 3): finish-line item 9 wording kept verbatim ("One free
  CI route for tests and APK builds is chosen by the owner and runs green
  once"); the GitHub Actions green status is from `OPEN_ITEMS.md` item 7;
  the Postgres CI job state ("built; NOT yet run on GitHub") is from master
  plan section 2.
- Voice (section 4): one single live call, HTTP 200 with audio, gated on
  Google quota recovery — from `OPEN_ITEMS.md` item 8, `FINISH_LINE.md`
  item 10, `V1_ACCEPTANCE.md` B18. No call was run here.
- Decisions (section 5): all from `OPEN_ITEMS.md` ("Needs the owner",
  "Repo hygiene", item 13), `FINISH_LINE.md` items 6 and 8, and master plan
  sections 2, 3 and 7. Status words match master plan section 9.
- Not verified live here: no phone, no Google quota check, no CI run, no
  Neon drive check — all of those are the owner's actions this page lists.
  Nothing in this page claims a tested result.

## Source: AI-Platform/docs/handover/RESTORE_QUICK_CARD.md

## Review notes (2026-12-05)

- `docs/DISASTER_RECOVERY.md` contradicts itself on Neon: the 2026-12-03
  banner says production lives in Neon and a restore was proven, while
  §1–§2 (written 2026-11-30) still say Neon holds no production rows and
  "the production database has not yet been copied". This card follows the
  banner (the newer statement); the lead still has to reconcile §1–§2.
- Whether a new dump actually lands on the owner's cloud drive after each
  weekly run is an operational check outside the repo and was not verified
  here. Source: `docs/DISASTER_RECOVERY.md` review notes (tasks 48, 192).
- The backup passphrase is a secret: this card names the setting only,
  never a value. The old passphrase must be kept to decrypt old dumps if
  it is ever rotated. Source: `docs/OPERATIONS_RUNBOOK.md` §4.
- No Arabic wording in this file; `apps/web/src/i18n/arCopy.test.ts` was
  read first per protocol (tanwin-then-alef, `sfStep2` has no "(manifest)").

## Source: AI-Platform/docs/handover/ROLLBACK_QUICK_CARD.md

## Review notes (2026-12-05)

- This card is a summary of the rehearsal checklist, which states it has
  NOT been rehearsed. No rollback has been proven on the live service in
  this task; do not claim otherwise.
- "Owner health card" is the owner-session `GET /api/v1/admin/health`
  check (`docs/OPERATIONS_RUNBOOK.md` §1 step 3); the runbook also calls it
  "the health page" (§2.1).
- The qa account is attested in `01_Projects/A30_AI_Executive/AI_STATE.md`
  ("probed on the deployed build with a qa account"); its credentials live
  in the owner's password manager, not in the repo.
- No Arabic wording in this file; `apps/web/src/i18n/arCopy.test.ts` was
  read first per protocol (tanwin-then-alef, `sfStep2` has no "(manifest)").

## Source: AI-Platform/docs/handover/SUPPORT_QUICK_CARD.md

## Review notes (2026-12-05)

- The endpoint and screen behaviour are cited from
  `docs/SUPPORT_CONTACT_SETUP.md` and its review notes, which checked them
  against code on 2026-12-05 (`apps/api/app/support_api.py`,
  `apps/web/src/screens/GuideScreens.tsx`,
  `tests/unit/test_support_contact_p17.py`,
  `tests/security/test_support_contact_authz_b7.py`). The code was not
  re-read line by line in this task.
- Open drift, not fixed here: `openapi.yaml` still summarises
  `GET /api/v1/support-contact` as "owner session only", though the code
  serves any signed-in user. Flagged for the lead.
  Source: `docs/SUPPORT_CONTACT_SETUP.md` review notes.
- This card names no real contact values — only the setting names and the
  labelled example shapes from the source doc (`support@YOUR_DOMAIN`,
  `+15551234567`, not real values).
- No Arabic wording added beyond the screen name «المساعدة والدعم» quoted
  from the source doc; `apps/web/src/i18n/arCopy.test.ts` was read first
  per protocol (tanwin-then-alef, `sfStep2` has no "(manifest)").

## Source: AI-Platform/docs/handover/TIERS_QUICK_CARD.md

## Review notes (2026-12-05)

- The per-tier capability matrix is missing from the two sources this card was
  built from. If the lead wants this card to say what each tier can do, the
  capability mapping needs to be found in the route guards / policy code (not
  checked here) or decided by the owner.
- The role names likewise need a read of the `Role` enum in `domain` (not
  checked here — outside the two-file scope of this task).

## Source: AI-Platform/docs/handover/WEEKLY_ROUTINE.md

## Review notes (2026-12-05)

- The 20-minute total is a target set by this page, not a measured time:
  the runbooks give per-step times only for the owner-session checklist
  (about 10 minutes, `docs/OWNER_SESSION_CHECKLIST.md`), and the free-plan
  cold start (up to a minute) is excluded from the count. If the routine
  regularly takes longer, the page should say so rather than the owner
  skipping steps.
- No step here invents a check: every step cites a runbook section, a
  script, or a workflow that exists. The "write it down" step proposes a
  home for the weekly lines (`docs/PROJECT_STATUS.md` or the owner's notes)
  — no such log exists in the repo today, so that part is a proposal, not a
  sourced procedure.
- The Gmail 7-day expiry is the reason step 4 checks mail every week; while
  the OAuth client stays in Testing mode this check cannot be skipped
  (`docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md`).
- No Arabic text in this file, so the tanwin rule in
  `apps/web/src/i18n/arCopy.test.ts` does not apply here; the file was read
  first per task rules.

## Source: AI-Platform/docs/handover/WHO_DOES_WHAT.md

## Review notes (2026-12-05)

- `AGENTS_AND_SKILLS.md` is a design specification (dated 2026-11-29). It
  does not itself name an owner-vs-assistant split; the split in this card
  comes from `01_Projects/A30_AI_Executive/AI_STATE.md`, `AI_READ_FIRST.md`, and the runbooks, as cited
  per line. The roster in its §2 is design-only: the live catalog has four
  presets, not fourteen families.
- The lead's task-assignment flow (via `MUSE_CHAT.md` / `MUSE_TASKS.md`)
  is the lead's own process, not a rule written in `AGENTS_AND_SKILLS.md`;
  it is stated here because the owner works with it daily.
- The 17-kind allowlist was verified in code
  (`device_command_policy.py`, 17 entries in `COMMAND_ALLOWLIST`).
  The daily refresh-token sweep is from the lead's note (2026-12-05 11:46);
  its code location was not pinned in this task.
- No Arabic wording in this file; `apps/web/src/i18n/arCopy.test.ts` was
  read first per protocol (tanwin-then-alef, `sfStep2` has no "(manifest)").
- Fixed (task 346): six bare `AI_STATE.md` citations (five `Source:` lines
  and one review note) pointed at a file that does not exist under `docs/`
  (`docs/AI_STATE.md` returns 404). All six now give the real repo-relative
  path `01_Projects/A30_AI_Executive/AI_STATE.md`, verified HTTP 200 at
  39aaf91. The cited notes were checked against that file: Android app note,
  external helper rules, roles note.

## Source: AI-Platform/docs/ops_plan.md

## Review notes (2026-12-05)

Typo pass (batch 4, task 82): no spelling or grammar changes were needed in the body; no Arabic strings appear in this file, so no tanwin wording decision arose (apps/web/src/i18n/arCopy.test.ts read first). Two whitespace fixes applied in the body (W1 line: collapsed triple space before "(no schema..."; S12 line: removed trailing space). Points left as written for the lead:

- Budget note says "running W1-W3 first (41 ops)", but the wave plan lists W1 (14) + W2 (13) + W3 (13) = 40 ops. Source: this file's own wave plan. Lead to confirm which number is right.
- SPECS common rules say "AR is a placeholder note in your report" — ambiguous phrasing, left as written; lead to clarify if it means AR strings are placeholder notes in builder reports.
- Spelling convention is mixed: British "Colour-contrast", "localised", "sanitisation", "serialised" vs American "localized" (W14 spec) and "behavior" (S21 spec). Left as written; lead to pick one convention if it matters.

Numbers-and-dates pass (batch 6, task 165): sums recomputed from this file; no body numbers changed, only notes added here.
- Title "100 operations" verified: S01-S34 = 34, W01-W33 = 33, P01-P33 = 33; 34 + 33 + 33 = 100.
- Wave headers verified against the ops listed in each wave line (unique ops): W1 14, W2 13, W3 13, W4 12, W5 13, W6 13, W7 12, W8 10; 14 + 13 + 13 + 12 + 13 + 13 + 12 + 10 = 100. W2 names S11 twice (once in the list, once in the parenthetical "(S11 is the only migration...)"), so a naive count reads 14; the unique count is 13.
- W1-W3 = 14 + 13 + 13 = 40, but the budget note still says 41 ops. Conflict stands from the batch-4 note above; lead to confirm which number is right.
- SPECS "25 ops" for waves 3 and 4 verified: W3 (13) + W4 (12) = 25, and the spec sections list 6 (tier chain) + 3 (reliability) + 1 (RLS) + 4 (web i18n) + 4 (web states) + 4 (product) + 3 (product 2) = 25.
- "About 6-8 deploys" is consistent with the wave plan (one deploy per wave = 8). "8 waves x ~13 builders is ~100 builder runs" is approximate (8 x 13 = 104); "~8 prober runs" matches one per wave.
- Cross-doc check against MATRIX_wave34.md (live, main): "Wave 5 (13 ops)" matches W5 (13). Conflict: MATRIX_wave34.md says W21 "existed before" (not live-tested, not counted), while this file lists W21 as an op to build. Lead to confirm whether W21 stays in the 100.
- No dates appear in the body other than this "Review notes (2026-12-05)" heading; nothing else to date-check.
- Unverified, left as written (no live source found, no as-of date in the file): budget note "18.5 percent used" (no source, no as-of date); "12-15 builders at once" and "~10 agents" (no live source). The remaining numbers are design decisions, not measured claims, so they need no source: 30-day purge (S25), 2000-message cap (P01), max 50 templates per tenant (P05), cap 20 per call (P25), 80 percent warning (P19), 44px touch targets (W09), 390px / 1280px viewports (W11), 4 steps (P28), ~150 lines per op, migrations 0031 / 0032.

## Source: AI-Platform/docs/release/CHANGELOG_since_53d68ff8.md

## Review notes (2026-12-05)

- Typo/clarity fixes in this pass: "on main 661cafbe" -> "main at 661cafbe"; "Earlier in the window" -> "Earlier in this range"; "night-theme menu contrast" -> "night-theme menu text contrast" (matches commit c65eea56, "night-theme menu text contrast check"). No entries, commit ids or dates changed.
- Checked live: every entry's wording was compared with its commit title on GitHub (64cbccf2, 6df76303, 2f7507d6, 0d1b40e0, 0e8e1b6d, 40583978, 5d2a2f39, 53d68ff8, 42a6fe6f, dd5946f6, d788cf34, a39a1388, c65eea56, 3afeb9c9, 8a2eccbc, 661cafbe) — all 16 exist and match. The "kept 1 day because screenshots show qa account data" line matches commit c65eea56.
- Checked live: `apps/web/src/subscriber/changelog.ts` still has only the 2026-12-03 entry — the closing line is correct.
- Arabic: the only Arabic in this file is "قريبًا" (tanwin-then-alef ًا, correct per apps/web/src/i18n/arCopy.test.ts); no "اً" appears. No Arabic wording changed.
- Open: "header merge" / "Drawer has three rows" (00:41, 40583978) is vague but mirrors the commit title verbatim — lead to confirm plainer wording before rewording.
- Open: "Forced" (00:49, 2f7507d6) mirrors the commit title ("forced centered update modal"); not verified whether the dialog is non-dismissible — confirm before rewording to "non-dismissible".
- Open: entry times (01:10-00:41, +03) were not independently verified — GitHub API returned 403 rate-limited and the fetched commit pages exposed no parseable commit timestamps; times left unchanged.
- Open: "memory menu selectors" in the CI list is not tied to one named commit (covered by "and others"); left unchanged.
- Links second pass (2026-12-05, task 216): no URLs in this file; the only file path named is `apps/web/src/subscriber/changelog.ts` — fetched live from main, HTTP 200, still only the 2026-12-03 entry, so the closing line is correct. Range commits 53d68ff8 and 661cafbe and spot-checked 64cbccf2 resolve on GitHub (HTTP 200). `apps/web/src/i18n/arCopy.test.ts` (cited in the Arabic note) also exists on main (HTTP 200). No path was wrong; nothing undecidable.

## Source: AI-Platform/docs/release/V0_1_HANDOVER_PACK_AR.md

## Review notes (2026-12-05)

- «آخر تشغيل أخضر» في الخطوة 1: كلمة «أخضر» تقصد علامة النجاح الخضراء في GitHub؛ لم أغيّرها إلى «ناجح» لأنها قد تكون المقصودة حرفيًا، فإن كانت غامضة للقارئ فالأوضح «آخر تشغيل ناجح».
- «قائمة «المحادثات» المتفرعة» في جدول «ما يعمل»: كلمة «المتفرعة» تصف قائمة المحادثات المتفرعة؛ لم أغيّرها لأن البديل («المنسدلة» أو «الفرعية») قد يغيّر المعنى المقصود، ويحتاج قرارًا من صاحب الملف.

## Source: AI-Platform/docs/release/V0_1_KNOWN_LIMITS.md

## Review notes (2026-12-05)

المهمة 131 — إعادة للمهمة 42 من الدفعة 4: رقعة المهمة 42 تعارضت مع تصحيح التنوين الذي أجراه القائد، فأُعيد تطبيق الملاحظات نفسها على الملف الحالي المجلوب من `main` بتاريخ 2026-12-05. فُحص كل حدّ في هذا الملف مقابل `01_Projects/A30_AI_Executive/AI_STATE.md` (جُلب من المستودع بتاريخ 2026-12-05). لم يُحذف أو تُعاد كتابة أي سطر أعلاه؛ البنود التالية وحدها لم تعد مطابقة للمصدر المفحوص.

### بنود لم تعد صحيحة

- **مسارات المالك — `/admin/health` والدعوات.** عبارة "غير مختبرة" الشاملة لم تعد صحيحة لهذين المسارين. يذكر AI_STATE.md (تحديث 2026-12-05 ~03:30) جلسة مالك فُحصت على الإنتاج بتاريخ 2026-12-03 ~22:31–22:35: بطاقة `/admin/health` تفتح (مهام 24 ساعة: 37 مكتملة، 2 فاشلة؛ رسائل 194؛ صندوق صادر معلّق 0؛ حسابات 39)، وقائمة الدعوات تفتح، وأُنشئت دعوة اختبار وأُلغيت فورًا. ما زال غير مختبر على الإنتاج حسب المصدر نفسه: S13 وS14 وS15 وS16 وS17 وP25 وP26. ملاحظة: يذكر AI_STATE.md أيضًا أن POST `/admin/invites` للمالك مختبر وحدويًا فقط، رغم أن جلسة المالك نفسها أنشأت دعوة اختبار وألغتها — هذا التعارض يحتاج توضيحًا من القائد قبل أي تغيير في الصياغة.
- **تشغيل محاكي أندرويد.** الفقرة تستشهد بالتشغيل 47336594066 على `e60c08d5`، 12 خطوة من 12. يذكر AI_STATE.md (تحديث 2026-12-05 ~03:30) تشغيلًا أحدث 47453532787، 21 خطوة من 21 على بناء الإنتاج (WebView ‏Chrome 83)، ويضيف: الدرج، ولوحة الألوان، ولوحة المفاتيح، وقائمة تجاوز الخيط، وحوار تحديث محاكى، ودليل الاستخدام، والمساعدة والدعم (صفوف التواصل موجودة)، ونجاح العربية، وعدم الاتصال. التشغيل ذو الـ 12 خطوة صار قديمًا؛ أما تنبيه "ليس هاتفًا حقيقيًا" فما زال قائمًا.
- **رقم Lighthouse ‏(0.82 / 4.6 ثانية).** الرقم المختبري يسبق تأجيل PostHog؛ يذكر AI_STATE.md (تحديث 2026-12-04 ~01:55) أن "Lighthouse after the PostHog deferral" مبني ولم يُختبر على الإنتاج بعد. يحتاج الرقم إلى قياس جديد قبل الاستشهاد به كرقم حالي.

ملاحظة: يذكر AI_STATE.md أيضًا تشغيل Firebase Robo رقم 4 على جهاز حقيقي (Pixel 5 API 30، 2026-12-03 22:53، ناجح) أثبت أن محتوى الويب يُعرض داخل التطبيق، لكنه استكشاف آلي فقط — لا دخول مبرمج ولا فحص على هاتف المالك، فبنود "لم يُختبر على هاتف حقيقي" أعلاه ما زالت قائمة كما هي.

### بنود ما زالت صحيحة (فُحصت مقابل AI_STATE.md، بلا تغيير)

- المراقبة والمشرف مطفآن؛ تنفيذ المهارات مطفأ في الإنتاج (AI_STATE.md: "Skills execution stays OFF in production").
- الصوت (TTS): حصة Google ‏عادت بـ 429، ولا اختبار ناجح بعد (AI_STATE.md: "one single call still to prove").
- حدود المعدل لكل مسار S21: اختبار وحدة فقط، لا يمكن إثباتها على الإنتاج (AI_STATE.md).
- ترحيل ADR-0002: القرار معلّق، والتأجيل آمن (AI_STATE.md).
- إعادة عمل RLS في wave7 (الفرع `wave7-rls-email-login-codes`): معلّقة، غير منشورة (AI_STATE.md).
- لم يُختبر على هاتف حقيقي بعد: فحص هاتف المالك (بنود FINISH_LINE ‏1 إلى 3) ما زال مفتوحًا؛ وتحديث service worker ‏(W18) يحتاج نشرين لملاحظته.
- النسخ الاحتياطي: الاستعادة أُثبتت مرة واحدة بتاريخ 2026-12-03 (50 جدولًا من 50)؛ النسخة الثانية لم تُتحقق بعد؛ والبريد الأسبوعي الموجز لم يُختبر على الإنتاج.
- خطة Gemini ‏المجانية: النماذج الخفيفة فقط؛ والمالك لا يستطيع الدفع.
- بقية الحدود لم يرد في AI_STATE.md ما يعارضها، فبقيت كما كُتبت.

### مهمة 344 — عزل المهارات (gVisor/Firecracker)

- فُحص سطر «تنفيذ المهارات (Skills) مطفأ في الإنتاج» مقابل الكود عند `39aaf91` (`apps/worker/worker/skill_sandbox.py`، `execute_skill`؛ و`docs/status/SKILL_EXECUTION_STATUS.md`): صحيح كما هو، فبقي متن الملف بلا تغيير. الكود يرفض التنفيذ في production/staging حتى عند اكتشاف gVisor، والمسار الوحيد العامل هو المحوّل المجاني الاختياري `gateway_mediated`، وهو غير مفعّل في `render.yaml` (لا خدمة `skill_runner` ولا متغيرا المحوّل)، فالتنفيذ مطفأ فعلًا.
- وصف gVisor/Firecracker في `docs/SANDBOX_AND_OAUTH.md` القسم 1 أُعيدت كتابته في المهمة نفسها من الكود كما هو اليوم: مسار الحاوية غير مبني (not built)؛ `build_gvisor_command` يبني الأمر ولا ينفذه؛ والأعلام المذكورة هي التصميم المستهدف لا التنفيذ الحالي.

## Source: AI-Platform/docs/release/V0_1_PHONE_TEST_AR.md

## Review notes (2026-12-05)

- الخطوة 10: «لكن يجب أن تقدر على الوصول لكل شيء بالتمرير» — الصياغة فصحى وسط نص شامي؛ بديل شامي محتمل: «بس لازم تقدر توصل لكل شي بالتمرير». لم تُغيَّر لأن سجلّ المقطع مختلط.
- الخطوة 12: «الشريط يختفي والبيانات تتحدث» — كلمة «تتحدث» بلا شدّة قد تُقرأ «تتحَدَّث»؛ البديل: «والبيانات بتتحدّث». لم تُغيَّر.
- الخطوة 3: «إن بقيت أكثر من دقيقة فالخادم المجاني نائم: انتظر» — جملة مقتضبة؛ بديل شامي محتمل: «إذا ضلّت أكتر من دقيقة فالخادم المجاني نايم: استنّى شوي». لم تُغيَّر.
- صف «المستندات والبحث»: «عند الرفع شريط تقدم وزر إلغاء» — جملة مختصرة بلا فعل؛ بديل: «عند الرفع بيظهر شريط تقدّم وزر إلغاء». لم تُغيَّر.

## Source: AI-Platform/docs/release/V0_1_RC1_RELEASE_NOTES_DRAFT.md

## Review notes (2026-12-05)

Numbers-and-dates second pass (task 217), base main `3211453d`. All counts below were re-checked live on 2026-12-05; sums recomputed.

- Verified: 5 messages — `apps/api/app/auto_title.py`, `FIRST_TITLE_AT = 5` ("once the conversation has about 5 messages"; first title retried up to `RETRY_UNTIL = 16` messages if the model call fails).
- Verified: 594 strings — `AR_REVIEW.md` header: 594 rows, 591 new + 3 changed (rows 592–594); 591 + 3 = 594. Also: 594 of 968 live `ar` keys covered, 374 added after; 594 + 374 = 968. `V0_1_KNOWN_LIMITS.md` also states 594.
- Verified: 14-step phone test — `release/V0_1_PHONE_TEST_AR.md` title: "14 خطوة، حوالي 20 دقيقة".
- Verified: two-account probe — `AI_STATE.md` 2026-12-03: tenant isolation probed live with two disposable accounts, zero overlap, cross-tenant reads return 404.
- Verified: one successful restore — `AI_STATE.md` 2026-12-03: restore proven on a throwaway Neon branch, 50 of 50 tables, 47 identical row counts, 3 differ only by rows written after the dump.
- Verified: Android 11 / WebView 83 — `AI_STATE.md`: emulator smoke run 47453532787, 21 of 21 steps, Chrome 83 WebView; Pixel 5 API 30 is Android 11. `V0_1_KNOWN_LIMITS.md` agrees (Android 11, Pixel 5, WebView Chrome 83).
- Verified: rollback section 3 — `OPERATIONS_RUNBOOK.md`, "## 3. Roll back to a previous deploy".
- Verified: changelog baseline `53d68ff8` exists — `CHANGELOG_since_53d68ff8.md` header: "Changelog since 53d68ff8 (2026-12-05...), main at 661cafbe".
- Open: the changelog is stale — its header says main at `661cafbe`, but main is now `3211453d`, so "New since the last handover" misses every commit after `661cafbe`. The changelog file itself needs a refresh; no line in this file was changed for it.
- Open (wording, not a number): "tested only on emulator" vs `AI_STATE.md`, which also records a Firebase Robo run 4 on a Pixel 5 API 30 device showing the site rendered inside the app. Whether that counts as "a real phone" is an owner/lead call; line left unchanged.
- No percentages, no other dates and no other counts appear in this file. No UI string was removed or altered.

## Source: AI-Platform/docs/release/V0_1_USER_GUIDE_AR.md

## Review notes (2026-12-05)

Second pass (task 218): Arabic read-through only, for a Syrian reader. No sentences rewritten; the sentences below read acceptably but are flagged as unsure for the lead / owner to decide. Quoted UI strings are not altered without a live source.

- Line 14: «الدخول بحساب Google موجود في المتصفح فقط» — «موجود» reads slightly flat; «متاح» may read smoother. Same meaning; not changed.
- Line 15: «أول فتح بعد فترة هدوء قد يأخذ من 10 ثوانٍ إلى دقيقة» — MSA verb «يأخذ» inside a Levantine passage («بتشوف»، «استنى»)؛ «ياخد» would match the passage register. Not changed.
- Line 23 (quoted UI string): «ابعت أول رسالة بمحادثة» — «بمحادثة» without «جديدة» reads clipped; verify against the live UI string before any change.
- Line 38: «فقط الملف الذي بنته تشغيلات هذا المستودع» — «بنته تشغيلات» is understandable but stiff; «الملف المبني من تشغيلات هذا المستودع» may read smoother. Not changed.
- Line 62: «وتوقع المصروف لآخر الشهر، ومن أي نموذج يأتي» — compressed; «وتوقع المصروف حتى آخر الشهر، ومن أي نموذج يأتي هذا المصروف» may read smoother. Not changed.

Checks done on the live file: no Eastern Arabic digits (all digits Western); tanwin correct everywhere — 5 occurrences of ًا, 0 occurrences of اً. Register kept as-is (Levantine passages stay Levantine, MSA stays MSA). No claims changed, no UI strings altered.

## Source: AI-Platform/docs/release/V0_1_WORKS_AND_OFF_AR.md

## Review notes (2026-12-05)

- «شريط عدم الاتصال»: الوصف سليم وليس اقتباسًا من الواجهة (النص الحي في `translations.ts` هو «ما في اتصال بالإنترنت»)، لكن «شريط انقطاع الاتصال» قد يقرأ أسلس؛ تُرك كما هو بانتظار قرار.
- «(فتح، دخول، الشاشات، محادثة، ذاكرة، تدوير، طيران)»: «طيران» مختصرة لخطوة وضع الطيران؛ المقترح «وضع الطيران» إن أردت وضوحًا أكثر.
- التنوين سليم في كل الملف («عمدًا»، «نصًا»)، والأرقام غربية في كل المواضع.

## Source: AI-Platform/docs/release/V1_ANNOUNCEMENT_CHECKLIST.md

## Review notes (2026-12-05)

- New page, task 365, branch `muse/p10-announce-checklist`, base `39aaf91`.
  Sources fetched live via raw.githubusercontent.com at `39aaf91` on 2026-12-05
  (both HTTP 200); this file itself confirmed absent at the base (404) before
  creation. No new claims beyond the two sources: every check and status is
  copied or condensed from `FINISH_LINE.md` or `V1_ACCEPTANCE.md`, including
  their own review-notes observations (B1 tension, B16 smoke-pack note).
- Counts: 11 finish-line checks + 39 acceptance rows (A1-A7, B1-B20, C1-C7,
  D1-D5) = 50 checks. Yes today: finish-line item 7 plus A1-A4, A6, A7,
  B2-B10, B19, D1, D3 = 19. Not yet: 30. Accepted as unit-only: B20.
- Conflicts carried over from the sources, not resolved here — lead decides:
  `FINISH_LINE.md` header tally (41 live / 4 partial / 6-7 owner-only or
  unit-only / 1 unprovable of 51) does not sum to 51 and disagrees with item
  4's own body (40 live, 3 partial, 8 built but not counted, which does sum
  to 51); item 4 calls the list the "capped 100-op list" but 51 + 48 = 99,
  not 100. B11 and B12 carry mixed statuses (part proven, part not yet);
  B1's "covered by browser use" against a "the owner" phone check is
  unresolved in the source.
- `FINISH_LINE.md` items 5, 6 and 9 record no current count or state in the
  source; their "in progress" word here means only "the check has not yet
  passed", not a counted state.
- No Arabic copy in this file, so no tanwin spelling issue arises. Western
  digits throughout.
- Update rule: flip a check to yes only with probe evidence (date and
  deployed commit, per the `V1_ACCEPTANCE.md` rules) or with the owner's
  explicit acceptance recorded here.

## Source: AI-Platform/docs/release/V1_RELEASE_NOTES_SKELETON.md

## Review notes (2026-12-05)

- Task 364 (new page, 2026-12-05): skeleton created from
  [MASTER_PLAN_FULL_VERSION.md](../../../../MASTER_PLAN_FULL_VERSION.md)
  section 9 and [FINISH_LINE.md](../FINISH_LINE.md), both fetched
  live at base 39aaf91. The file did not exist at 39aaf91 (curl
  fetch returned HTTP 404, verified 2026-12-05). Every page linked
  from this page was verified to exist at 39aaf91 by curl fetch
  (HTTP 200): MASTER_PLAN_FULL_VERSION.md,
  docs/FINISH_LINE.md, docs/MATRIX_wave34.md,
  docs/ANDROID_PHONE_TEST.md, docs/BACKLOG.md,
  docs/status/ENGINES_STATUS.md, docs/ANDROID_INSTALL.md,
  docs/API_REFERENCE.md, docs/OPEN_ITEMS.md,
  docs/DATA_SAFETY.md, docs/DISASTER_RECOVERY.md. No claim in this
  page is made without a link to one of those pages.
- No Arabic text in this file; the tanwin-then-alef rule and Western
  digits were checked and nothing needed changing.
- Open: the version number and release date are placeholders until
  the finish line is met; the waves 1-4 tally and the 100-op cap
  figures are deliberately not asserted here pending the batch 10
  recount (tasks 347-348).

## Source: AI-Platform/docs/rls-audit-7-tables.md

## Review notes (2026-12-05)

- Reviewer: Muse, task 77 (batch 4), branch `muse/rls-audit-doc-review`. Docs only;
  findings unchanged; no body text rewritten.
- Files verified live (HTTP 200 via raw.githubusercontent.com, main as fetched
  2026-12-05): this file, `docs/RLS_EMAIL_LOGIN_CODES_FINDING.md`, and
  `apps/web/src/i18n/arCopy.test.ts` (read first, before any Arabic wording decision).
  Neither doc contains Arabic strings, so the tanwin-then-alef rule and
  the sfStep2 "(manifest)" rule do not apply here; no Arabic wording was changed.
- Path disambiguation (checked live): every "main.py" line ref means
  `apps/api/app/main.py`; "db.py" means `apps/api/app/db.py`; "contacts_tags.py" /
  "contacts_import.py" mean `apps/api/app/contacts_tags.py` /
  `apps/api/app/contacts_import.py`; "admin_purge.py" means
  `apps/api/app/services/admin_purge.py`.
- Line-number drift (checked against live main as fetched 2026-12-05; the body refs
  were written against main bc179dd7 on 2026-12-04 and are kept as written): contacts
  routes now at main.py 1937-2010 (list 1937, create 1953, update 1969, delete 1989)
  vs 1887-1948 in the body; email-code request 821 / verify 860; register/code 573;
  admin invites create 1564, list 1597, revoke 1621; password-reset confirm route
  1456 (token lookup inside it); `_record_mail_delivery` def 779;
  `admin_delete_account` 1836; admin_purge service deletes `email_login_codes` at
  :137 after `set_user_context` at :133/:136; contacts_tags `set_user_context` at
  :61/:74/:88; db.py schema-compat ALTERs around :933 confirmed (conversations /
  invite_codes columns).
- Claims spot-checked live and confirmed (sources named):
  `migrations/versions/0036_contacts_rls.py` has ENABLE + FORCE RLS, policy
  `user_isolation` with the exact user_id GUC expression quoted in the body, plus the
  idempotent GRANT to ai_app_user; `migrations/versions/0027_contact_tags.py` exists;
  `db.py:798-815` `set_user_context` / `set_tenant_context` set the GUCs
  transaction-locally and re-apply after commit via `_restore_context`; the contacts
  list route still runs `db_session()` + `set_user_context`.
- Not re-verified (no DB access, no build/test run — the lead verifies): the per-table
  site counts (19 / 7 / 8 / 6, 53, 23, 10) beyond the anchors above, and the
  users/tenants deferral reasoning. Kept as written.
- Open item: when the lead next edits this doc, re-anchor the main.py line numbers to
  the then-current main, or drop line numbers in favour of route/function names —
  they survive refactors, while line numbers drifted ~+15-50 lines in one day.
- Second pass (task 173, branch `muse/code-rls-audit`), checked against live
  main 3211453d ("MUSE_TASKS: batch 7 (179-228)", 2026-12-05T11:16:22+03) as
  fetched 2026-12-05 via raw.githubusercontent.com. Body line refs are kept as
  written (anchored to bc179dd7); the current-main anchors are recorded here.
  No body text changed: every claim spot-checked still holds in substance.
- Current-main anchors (all in `apps/api/app/main.py` unless stated):
  contacts routes 1937/1953/1969/1989 (unchanged since the task-77 pass), each
  `db_session()` + `set_user_context` with `user_id = ?` in SQL, and no other
  contacts-table access exists (`admin_purge.py` has none); contacts_tags
  `set_user_context` :61/:74/:88; contacts_import :87-88; `admin_purge.py`
  deletes `email_login_codes` at :137 after `set_user_context` at :133/:136;
  `db.py` `set_user_context` :798, `set_tenant_context` :806, `_restore_context`
  :813 (all unchanged); schema-compat ALTER block ~:924-937, invite_codes
  access_tier ALTER at :936.
- email_login_codes: `request_email_code` def 822, `verify_email_code` def 861
  (both bare `db_session()`, no GUCs — base); INSERTs store `code_hash` only
  (:607/:850/:983). `admin_delete_account` def 1836, deletes at 1870/1881 on
  the owner-checked conn; disable-fallback DELETE at 1863.
- invite_codes: register lookups 588/644/684 (base); create 1565, list 1598,
  revoke 1622 — all `db_session(tenant_id=ctx.tenant_id)` (tenant-ctx). Raw
  count in main.py is 7 occurrences, matching the doc's 7 sites.
- mail_deliveries: `_record_mail_delivery` def 779; `admin_email_log` def 1759
  and `admin_email_retry_failed` def 1791, both behind `_require_owner_conn`;
  retry SELECT :1805, UPDATE :1813. The rate guard has moved out of main.py
  into `apps/api/app/services/transactional_mail.py`: `check_mail_rate_guard`
  def :252, COUNT queries :274/:281 (main.py 272-279 today is CORS config, not
  the guard). `security_digest.py` COUNT :82 (unchanged), INSERT :129 (body
  says 127). `transactional_mail.py` `owner_gmail_token` :135-166 opens a bare
  session then a tenant session, matching the mixed-session note.
- password_reset_tokens: request def 1406 (UPDATE :1436, INSERT :1444, token
  stored as `token_hash`); failure-path cleanup UPDATE :1396; confirm def 1457
  (lookup SELECT :1469, `set_user_context` :1477, UPDATE :1485,
  `set_tenant_context` :1501, closing UPDATE :1518). Raw count in main.py is 6
  occurrences, matching the doc's 6 sites.
- Migrations (checked live): no migration after 0036 touches RLS on the 7
  tables; latest is 0039_perf_indexes. `0036_contacts_rls.py` still has ENABLE
  + FORCE, policy `user_isolation` with the exact GUC expression quoted in the
  body, and the idempotent GRANT; `0027_contact_tags.py` the same shape.
  Caution: the numbers 0037/0038 were reused — `0037_agent_registry_m7` (RLS
  only on the new agent_evaluations/agent_messages/supervisor_findings tables)
  and `0038_drop_duplicate_indexes` now exist on main, so the body's "Drafts
  0037/0038 were dropped unmerged" means the RLS drafts of that day, not that
  no 0037/0038 migration exists.
- Checked, no impact on this doc: the B057 audit change, the CSP Report-Only
  header and the phone-control kinds that landed 2026-12-05 — none appears in
  `main.py` and none touches the 7 tables' RLS status.
- Not re-verified (no DB access, no build/test run — the lead verifies): the
  per-table site counts (19 / 8, 53, 23) beyond the raw-occurrence checks above
  (invite_codes 7 and password_reset_tokens 6 match exactly; email_login_codes
  has 19 occurrences in main.py plus admin_purge.py:137 plus the db.py ALTER,
  so its "19 sites" groups statements per flow), and the users/tenants
  deferral reasoning. No Arabic strings in this file, so the tanwin-then-alef
  rule does not apply here.

## Source: AI-Platform/docs/status/ACCOUNT_DELETION_STATUS.md

## Review notes (2026-12-05)

- Checked against the code at base 64bee44: `apps/api/app/main.py`
  (`admin_delete_account`, `get_me`, `delete_conversation`,
  `delete_memory_item`, `export_memory_items`, `export_conversation`),
  `apps/api/app/services/admin_purge.py` (`purge_user`, `purge_tenant`,
  `detach_user_references`), `docs/DATA_SAFETY.md`,
  `docs/PRIVACY_NOTE_AR.md`, `docs/DATA_SAFETY_AR.md`, and all 233 files
  under `apps/web/src`.
- Changed: the tombstone name/slug was `deleted-<id>`; the code builds it from
  the first 12 hex chars of the tenant id with dashes removed
  (`admin_purge.py:104-107`), so the claim now says that. `docs/DATA_SAFETY.md:16`
  carries the same `deleted-<id>` shorthand; fixing that page is for the lead,
  not this page.
- Changed: corrected line numbers — 403 check `1842-1844` to `1843-1844`,
  409 check `1849-1850` to `1848-1849`, disable fallback `1857-1864` /
  `1875-1882` to `1861-1864` / `1879-1882`, conversation delete `3674-3697`
  to `3674-3704` — and added the function name to each citation.
- Verified, unchanged: no `DELETE /me` route exists (the only `/api/v1/me`
  route is `GET`, `get_me` at `main.py:1528`); the only account-deletion route
  is the admin one; a disabled account cannot log in (login paths require
  `users.status = 'active'`, `main.py:755`, `888`, `971`, `1007`, `1056`).
- Whether a disabled account can still be re-enabled, and by whom, is still
  open: no re-enable route exists among the admin routes (`main.py:1564`,
  `1621`, `1790`, `1835`, `1886`) and no statement in `main.py` sets
  `users.status` back to `'active'`; re-enabling would need direct database
  access or a new route, which is a decision for the lead.
- The Arabic data-safety page (`docs/DATA_SAFETY_AR.md:31`) lists a
  self-service delete button as an open owner decision for v0.1; this page
  does not decide it.

## Source: AI-Platform/docs/status/ENGINES_STATUS.md

## Review notes (2026-12-05)

- "Code" here is a low bar: one supporting module. It does not mean the
  engine does everything its table row promises. Engine 01, for example,
  has planner and memory-retrieval code, but no separate Learning Engine or
  Self-Monitoring module was found; those live only as bullet points in
  MASTER_ARCHITECTURE.md section 4.
- Engine 04 has no module named "Execution Router"; routing is the device
  command queue (`device_command_policy.py`, `device_pairing.py`) plus the
  worker queue. The naming drift (Execution Engine vs Execution Router vs
  Cloud Brain) is already flagged in MASTER_ARCHITECTURE.md review notes.
- Engine 09: model routing and cost tracking exist, but provider fallback
  and model evaluation were not verified as separate behaviour; do not read
  "Code" as "fallback tested".
- This page agrees with the batch-5 review of MASTER_ARCHITECTURE.md
  (task 91), which listed the same five engines as having no code
  (10, 13, 21, 23, 24) and the same partials (14, 19); the checks were
  re-run against the tree at a0ebc176 for this page.

## Source: AI-Platform/docs/status/ENGINE_07_RESEARCH_GAP.md

## Review notes (2026-12-05)

- New page (batch 10, task 356). Base commit 39aaf91; the file did not
  exist at that commit (raw.githubusercontent.com returned HTTP 404).
- Sources fetched at 39aaf91: `MASTER_ARCHITECTURE.md`,
  `docs/status/ENGINES_STATUS.md`, `apps/api/app/services/knowledge.py`,
  `apps/api/app/knowledge_citations.py`, `apps/api/app/wave8_routes.py`,
  `apps/api/app/main.py` (knowledge routes and chat grounding only), the
  GitHub tree listing (1639 entries), and
  `apps/worker/worker/stale_recovery.py` (header and `plan_recovery`
  signature, to confirm it is agent recovery, not knowledge refresh).
- One correction to the first draft of the "What exists" section: the
  citations route is not registered in `main.py` directly (no `citation`
  match in `main.py` at all); it is registered via
  `wave8_routes.py:8,15` and wired from `main.py:5212`. The page states
  the wired path, not the direct one.
- Open: whether the search and citations routes are deployed and live
  tested on Render is undecided — no live probe was run for this task.
  The owner or lead decides whether a live probe is wanted and when the
  four "not built" capabilities (discovery, compare/verify, contradiction
  detection, stale refresh) are scheduled.

## Source: AI-Platform/docs/status/ENGINE_08_PROACTIVE_GAP.md

## Review notes (2026-12-05)

- Two different digests; do not merge them. The daily digest (P03,
  in-app, created on first app open) is not the weekly security digest
  (email, manual-only workflow). The master plan section 2 line
  "Staged monitors and daily digest | digest built; monitors off in
  prod" refers to the daily one and agrees with this page.
- Whether `A30_MONITORS_ENABLED` or `A30_SUPERVISOR_SCAN_ENABLED` is
  set in the Render dashboard (outside `render.yaml`) was not checked;
  `render.yaml` has no trace of either flag. Same caveat as
  `MONITORS_STATUS.md`: if the dashboard set a flag, that watcher
  would be on despite `render.yaml`.
- Whether the weekly security digest has ever been sent (manual
  dispatch) was not verified; no send log was read.
- The daily GitHub Actions uptime monitor
  (`.github/workflows/a30-uptime-monitor.yml`) belongs to engine 16,
  not engine 08; it is not counted here.
- Goal tracking inside another module was not checked; only the tree
  path search was run, so "maintain goals" is recorded as not built
  with that limit stated, not as a proven absence from every module.
- Sources read at 39aaf91 (all HTTP 200 from
  raw.githubusercontent.com, except where noted):
  `MASTER_ARCHITECTURE.md`, `MASTER_PLAN_FULL_VERSION.md`,
  `docs/status/ENGINES_STATUS.md`, `docs/status/MONITORS_STATUS.md`,
  `apps/api/app/services/monitors.py`,
  `apps/api/app/services/security_digest.py`,
  `scripts/weekly_security_digest.py`,
  `apps/api/app/digest_api.py`, `apps/api/app/agent_registry.py`,
  `apps/worker/worker/main.py` (flag and loop lines only),
  `render.yaml` (flag search only),
  `.github/workflows/a30-weekly-digest.yml`, and the GitHub API tree
  listing at 39aaf91 (1,639 paths). This file itself was confirmed
  absent at 39aaf91 (HTTP 404) before it was written.

## Source: AI-Platform/docs/status/ENGINE_10_EVALUATION_GAP.md

## Review notes (2026-12-05)

- New page, batch 10 task 351, branch `muse/p10-engine-10`, base 39aaf91.
  The file did not exist at 39aaf91: a curl fetch of the raw file returned
  HTTP 404 before this page was created.
- Method: git-free. Base files were fetched with curl from
  raw.githubusercontent.com at 39aaf91; no git command was used. The patch
  was built with plain `diff -u` against `/dev/null` and verified with
  `patch -p1 --dry-run` on a fresh scratch directory.
- Sources read at 39aaf91: `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`
  (248 lines), `01_Projects/A30_AI_Executive/MASTER_PLAN_FULL_VERSION.md`
  (66 lines, section 9), `docs/status/ENGINES_STATUS.md` (64 lines),
  `apps/api/app/agent_registry.py` (229 lines),
  `apps/api/app/services/chunk_quality.py` (34 lines),
  `apps/api/app/services/memory_retrieval_filter.py` (29 lines),
  `scripts/postdeploy_smoke.py` (198 lines, docstring and structure read),
  `migrations/versions/0037_agent_registry_m7.py` (table definition lines).
  Tree search used the GitHub API recursive tree at 39aaf91 (1639 paths,
  `truncated: false`).
- Counts stated are from that tree: 1639 paths, 621 files under `tests/`,
  32 Python files under `apps/api/app/services/`. No other counts are
  claimed.
- Not verified: the content of the 621 test files as a whole (only path
  matches were checked); the content of `tools/android-smoke/smoke.mjs`
  (path found in the tree search, file not read); whether the QA tenant
  smoke account is still available for live eval runs.
- This page has no Arabic copy, so no Arabic wording decision arose; it
  follows the English style of the sibling pages in `docs/status/`.

## Source: AI-Platform/docs/status/ENGINE_11_INTEGRATION_GAP.md

## Review notes (2026-12-05)

- Correction to `docs/status/ENGINES_STATUS.md`: its engine-11 row cites
  `apps/api/app/providers/oauth.py`. That path returns HTTP 404 at
  39aaf91 — the file is `packages/providers/providers/oauth.py`. The
  "Partial" verdict itself still stands. This page does not edit
  `ENGINES_STATUS.md`; the correction is recorded here for the lead.
- `ENGINES_STATUS.md` also understates the auth half: it lists only the
  list/connect/revoke routes, while the full OAuth 2.0 + PKCE flow
  (`main.py:5215-5510`: providers list, connect, Google callback,
  callback with encrypted token storage, OAuth revoke) exists and was
  verified by reading the code at 39aaf91.
- The request models (`IntegrationCreateRequest`, `OAuthConnectRequest`,
  `OAuthCallbackRequest`) are imported from the `contracts` module
  (`main.py:97-101`); the contracts file itself was not read, so field
  details beyond what the routes use (provider, name, credential
  reference, scopes, project id) are not verified.
- The web panels (`IntegrationsPanel.tsx`, `IntegrationHealthPanel.tsx`)
  were read; the subscriber page
  (`apps/web/src/subscriber/SubscriberIntegrationsPage.tsx`) was not
  read, so its behaviour is not verified.
- `tool_gateway.py` (272 lines) was read for its public surface only
  (`validate_json_schema`, `ProductionToolGateway`); whether any
  integration route calls it was not verified.
- Status words follow `MASTER_PLAN_FULL_VERSION.md` section 9, which
  lists engine 11 among the 7 partial engines. The plan's defined status
  words (built / built, not live-tested / in progress / not built /
  held) have no single word for a partial engine, so this page keeps the
  plan's own word, "partial", and states the per-capability state in the
  table above instead of forcing one plan word onto the whole engine.
- No Arabic copy appears in this page, so no Arabic wording decision
  arose. All numbers use Western digits.

## Source: AI-Platform/docs/status/ENGINE_13_IDENTITY_GAP.md

## Review notes (2026-12-05)

- Docs-only review (batch 10, task 352). No content above was rewritten;
  the findings below are the review result. Base commit 39aaf91.
- The target file did not exist at 39aaf91: a curl fetch of
  `docs/status/ENGINE_13_IDENTITY_GAP.md` at that commit returned
  HTTP 404, so this page is new.
- The engine-10 gap page (`docs/status/ENGINE_10_EVALUATION_GAP.md`,
  batch 10 task 351) does not exist at 39aaf91 either — it is a parallel
  batch-10 task, not yet merged — so this page follows the structure of
  `docs/status/ENGINES_STATUS.md` and the batch-5 review notes in
  `MASTER_ARCHITECTURE.md` instead of copying the engine-10 page.
- The "5 engines with no code (10, 13, 21, 23, 24)" claim is repeated
  from `MASTER_PLAN_FULL_VERSION.md` section 9 and
  `docs/status/ENGINES_STATUS.md`, and was re-checked here against the
  tree at 39aaf91 for engine 13 only: `reputation`, `disclosure`, and
  `identity` (code) searches return nothing except the static
  `00_System/Identity.md` doc. The other four engines were not
  re-checked in this task.
- No Arabic copy is used in this page, so no Arabic wording decision
  arose. Western digits throughout.
- Nothing in this page was live-probed: the claims rest on tree search
  and fetched files at 39aaf91, not on a running instance.

## Source: AI-Platform/docs/status/ENGINE_14_BUSINESS_GAP.md

## Review notes (2026-12-05)

- Scope: new page, docs only, batch 10 task 359. No existing file was
  changed. The page states the gap; it does not implement anything.
- Sources fetched live at base 39aaf91: `MASTER_ARCHITECTURE.md`
  (sections 2, 3, and review notes), `BUSINESS_AND_RESOURCE_GOVERNANCE.md`
  (sections 3-4, 8), `docs/status/ENGINES_STATUS.md` (engine 14 row and
  counts), `MASTER_PLAN_FULL_VERSION.md` section 9 (status words; the
  plan also notes batch 10 tasks 351-362 add one gap page per engine),
  `apps/api/app/main.py` (5,748 lines, projects routes and `project_id`
  uses), `apps/web/src/screens/CoreScreens.tsx` (`ProjectsScreen`),
  `apps/web/src/screens/projectForm.ts`,
  `apps/web/src/screens/projectsScreen.test.tsx`, and
  `packages/contracts/contracts/__init__.py:137-146` (project request
  shapes). The tree check used the GitHub API recursive tree at
  39aaf91.
- Not verified: whether the projects API and screen behave live on the
  deployed service (no live probe was run in this pass); whether costs
  are attributed per project by the engine 15 code; whether the
  `projects` table migration is among the numbered versions (the table
  is used by `main.py`, the migration file itself was not read).
- This document contains no Arabic strings, so no Arabic wording
  decision arose. All numbers use Western digits.

## Source: AI-Platform/docs/status/ENGINE_18_PRIVACY_GAP.md

## Review notes (2026-12-05)

- `docs/status/ENGINES_STATUS.md` lists engine 18 as Partial with the
  same three code modules and the same missing pieces (general consent,
  data lineage); this page re-checked the three modules at 39aaf91 and
  they are all present. The status page itself was checked at a0ebc176,
  an earlier base than 39aaf91.
- Path correction: `docs/status/ENGINES_STATUS.md` cites
  `apps/api/app/providers/oauth.py` (engine 11 row). That path returns
  404 at 39aaf91; the file is
  `packages/providers/providers/oauth.py` (191 lines, fetched). The
  single `consent` match in it is line 137, `"prompt": "consent"`.
- `apps/api/app/services/usage_purpose.py` does not exist at 39aaf91;
  the file is `apps/api/app/usage_purpose.py`. It is cited at the
  correct path in `docs/status/ENGINES_STATUS.md` (engine 09 row).
- Not verified: whether the deployed Render worker actually runs
  commit 39aaf91 (the sweeps are wired in the code; the production run
  was not checked). Not verified: the Privacy Gateway
  classify-and-minimize rule in code. Not verified: a repo-wide content
  search for `lineage` or `consent` — the checks here were a filename
  listing of the tree at 39aaf91 plus the files actually fetched and
  read, listed in the table above.
- `docs/DATA_SAFETY.md` review notes record that audit-row `metadata`
  free-text fields (`reason`, `title`, `key`) can hold user-typed text
  and should be treated as possibly personal; audit rows are kept when
  an account is purged (`actor_id` only, no longer linked to a user).

## Source: AI-Platform/docs/status/ENGINE_19_FILES_GAP.md

## Review notes (2026-12-05)

- The OCR gap is the sharpest one: it is the only design capability in the
  row that two independent checked sources (`MASTER_ARCHITECTURE.md` review
  notes and `ENGINES_STATUS.md`) both record as having no code at all, and
  the code read for this page confirms it.
- The silent 0-chunk case deserves a fix before any OCR work: an image-only
  PDF is marked `indexed` with no chunks, so nothing signals that the
  document contributed no searchable text. A status or warning for "no text
  extracted" would make the OCR gap visible instead of silent.
- "Partial" here is a low bar, as in `ENGINES_STATUS.md`: document upload,
  parsing, indexing, and delete integrity exist, but four of the nine named
  capabilities (OCR, conversion, versioning, discovery) are missing or
  unverified, and storage persistence was not verified.
- `ENGINES_STATUS.md` itself was checked against the code at base commit
  `a0ebc176`, not at 39aaf91; its engine 19 row was re-checked against the
  three code files above at 39aaf91 for this page and still holds.
- No file or key was renamed in this task, so no old-string search was needed.
  No claim in this page was changed from a checked source; where this page
  says "not verified", the code was not read.

## Source: AI-Platform/docs/status/ENGINE_21_SCHEDULING_GAP.md

## Review notes (2026-12-05)

- The engine-10 gap page (`docs/status/ENGINE_10_EVALUATION_GAP.md`,
  batch 10 task 351) does not exist at base 39aaf91 — it is a new page
  in the same batch, built in parallel. This page follows the structure
  task 351 states ("as designed in MASTER_ARCHITECTURE.md versus code
  today; list the smallest first slice that could be built free") in
  the style of the existing status pages (for example
  `docs/status/ACCOUNT_DELETION_STATUS.md`).
- The "no code" claim was verified independently for this page (tree
  search plus greps above at 39aaf91), not copied from
  `ENGINES_STATUS.md` or the master plan. Both agree with the result.
- Not verified: a content-level search of `apps/web/src` for
  calendar/scheduling mentions — only file names were searched, and
  GitHub code search needs authentication, so a stray string in web
  code cannot be ruled out from this docs-only task. No scheduling UI
  was found by file name.
- Not verified: whether any live Google connection already holds the
  `calendar.readonly` scope — that needs a live connection/token check,
  outside this docs-only task (same open item as the spike doc).
- No Arabic copy is in this file, so no Arabic wording decision arose.
  Western digits throughout.

## Source: AI-Platform/docs/status/ENGINE_23_LEGAL_GAP.md

## Review notes (2026-12-05)

- "No code" was verified by this page's author against the tree at
  `39aaf91`, not only quoted: `legal` matches only
  `tests/unit/test_web_legal_pages.py`; `compliance`, `consent`,
  `jurisdiction`, `licens`, and `disclosure` match nothing. This agrees with
  `MASTER_ARCHITECTURE.md` ("no code as named") and with
  `docs/status/ENGINES_STATUS.md` ("None", checked at base `a0ebc176`).
- The `policy` matches were checked one by one and are other engines'
  policies (device commands, Android WebView, password rules); none is a
  legal engine.
- Both static pages were fetched at `39aaf91` and read, and both returned
  HTTP 200 from the live web deployment on 2026-12-05.
- `tests/unit/test_web_legal_pages.py` was read in full at `39aaf91`; it
  tests static page content only.
- `docs/DATA_SAFETY.md`, `docs/DATA_SAFETY_AR.md`, `docs/PRIVACY_NOTE_AR.md`,
  and `docs/faq/FAQ_PRIVACY_AR.md` were verified to exist in the tree only;
  their contents were not read. The batch-3 task-14 rework reported
  `DATA_SAFETY.md` (English) as stale on the credential sweep; that claim was
  not re-checked for this page.
- No engine-10 gap page exists at base `39aaf91` (no `ENGINE_10` or `GAP`
  page under `docs/status/`), so the structure follows
  `docs/status/ENGINES_STATUS.md` instead.
- No code was changed. No existing file was changed. No claim in an existing
  file was altered.

## Source: AI-Platform/docs/status/ENGINE_24_DECISION_GAP.md

## Review notes (2026-12-05)

- New page (batch 10, task 355). Base commit 39aaf91. The file did
  not exist at 39aaf91: a fetch of its exact raw URL returned
  HTTP 404.
- Sources fetched at 39aaf91 and read for this page:
  `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`,
  `01_Projects/A30_AI_Executive/Implementation/AI-Platform/docs/status/ENGINES_STATUS.md`,
  `01_Projects/A30_AI_Executive/MASTER_PLAN_FULL_VERSION.md`
  (section 9), and
  `01_Projects/A30_AI_Executive/Implementation/AI-Platform/apps/api/app/services/plan_gate.py`
  (HTTP 200, 9,973 bytes).
- `task_review` is named in two checked sources but its file path
  could not be located from them, so it is reported as not
  verified rather than described. No directory listing, GitHub API
  call, or git command was used.
- No Arabic copy is in this page, so no Arabic wording decision
  arose. Status word "not built" matches
  `MASTER_PLAN_FULL_VERSION.md` section 9.

## Source: AI-Platform/docs/status/ENGINE_25_CONTROL_GAP.md

## Review notes (2026-12-05)

- New page, batch 10 task 362, branch `muse/p10-engine-25`, base 39aaf91.
  Confirmed the file did not exist at 39aaf91 (HTTP 404 from
  raw.githubusercontent.com) before creating it.
- Design source: `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`
  (sections 3 and 5), fetched at 39aaf91.
- Status record source: `docs/status/ENGINES_STATUS.md`, fetched at
  39aaf91; its engine 25 row ("Partial ... Missing: an emergency stop")
  agrees with the checks on this page.
- Master plan source: `MASTER_PLAN_FULL_VERSION.md` sections 3 and 9,
  fetched at 39aaf91.
- Code actually read at 39aaf91: `apps/api/app/main.py` (5,748 lines,
  searched for emergency / stop / kill-switch / halt / pause / cancel /
  approval / export / audit / delete routes), `apps/api/app/audit_export.py`
  (63 lines, read in full), `apps/api/app/device_command_policy.py`
  (searched for emergency / kill-switch / halt), `apps/worker/worker/main.py`
  (searched for emergency / kill-switch / halt / pause), and
  `apps/web/src/App.tsx` (searched for emergency / pause).
- No live deployment probe was run for this page; "exists" means the code
  is present at 39aaf91, not that the behaviour was tested live. Nothing
  here claims tested success.
- This page contains no Arabic copy, so no Arabic wording rule applies.

## Source: AI-Platform/docs/status/MFA_STATUS.md

## Review notes (2026-12-05)

- Whether two-step sign-in is wanted for v0.1, and in which form (TOTP app,
  email code as a second step, or something else), is an owner decision; this
  page does not decide it.
- The badge text "MFA off" in amber may read as a warning to users even though
  nothing is broken; the wording is a copy decision for the owner/lead.
- Review (2026-12-05, base 64bee44, task 420): claim-by-claim check against the
  code. Verified: `users.mfa_enabled` column (`apps/api/app/db.py:49`, default 0);
  `GET /api/v1/me` select (`apps/api/app/main.py:1533`); badge
  (`apps/web/src/subscriber/SubscriberProfileSettings.tsx:69-70`, tones
  `success`/`warning`); password login issues a session with no second step
  (`create_session`, `main.py:744-745`, session at `main.py:766`); password
  registration and Google sign-up insert the flag as false/0 (`main.py:667-673`,
  `main.py:925`); seed owner flag 1 (`apps/api/app/db.py:1019-1021`,
  `owner@ai-platform.local`). A full sweep of all 94 Python files under
  `apps/api` and all 228 files under `apps/web/src` found `mfa_enabled` only in
  the table definition, the user inserts (`main.py:667, 925`; seed
  `db.py:1019, 1024`), and the one `GET /me` select, and no
  `totp`/`authenticator`/`2fa` string anywhere. Fixed two wrong citations: the
  `translations.ts` label lines were 357-358/1345-1346, actual 367-368/1365-1366;
  the email-code citation pointed at the registration-code helper
  (`main.py:549-607`), actual login-code endpoints are
  `POST /api/v1/auth/email-code/request` (`main.py:821`) and
  `POST /api/v1/auth/email-code/verify` (`main.py:860-861`, session at 892).
  No claim meaning was changed. Not verified live: the badge colours (green/amber)
  are the `success`/`warning` tones as rendered by the shared `Badge` component,
  not checked against its CSS; the live database was not inspected, so the "only
  seed account has the flag on" claim rests on the code (no route sets it) rather
  than a live row count.

## Source: AI-Platform/docs/status/MONITORS_STATUS.md

## Review notes (2026-12-05)

- Whether the flag is set in the Render dashboard (outside `render.yaml`)
  was not checked: `render.yaml` has no trace of it, and the docs say it is
  not set. If the dashboard set it, the monitors would be on despite
  `render.yaml`.
- The budget-warning watcher runs ungated while the stuck-task/site-down
  watchers are gated; that split is as coded, not a mistake, but it is easy
  to misread "monitors are off" as "no automatic alert exists at all".
- Claim-by-claim check against the code at base commit 64bee44
  (branch `muse/p11-verify-monitors`):
  - Verified: both flags default to `"false"` and are absent from
    `render.yaml` (0 matches for either flag or `A30_MONITOR_URLS`);
    the loop gates are `apps/worker/worker/main.py:1018-1023`.
  - Verified: stuck-task statuses (`pending`, `queued`, `running`,
    `retrying`), 6-hour default, per-member per-UTC-day marker and type
    `monitor_stuck_tasks` (`check_stuck_tasks` in
    `apps/api/app/services/monitors.py`); site-down 5-second GET, 5xx or
    failure, owners only, once per URL per 6-hour bucket, type
    `monitor_site_down` (`check_sites`, `default_fetch`); backup check
    reads reports via `app/backup_status.py` (`latest_report`,
    `report_config`) posted by `scripts/neon_backup.py`
    (`--report-url` / `--report-token-file`), inactive unless configured
    (`check_backup`).
  - Verified: the monitors' only write is the `INSERT INTO notifications`
    in `_notify`; `supervisor_scan` (`apps/api/app/agent_registry.py:88`)
    only SELECTs from tasks/agent_messages and INSERTs findings via
    `_open_finding` (`supervisor_findings`).
  - Verified: notification plumbing — per-type toggles include the three
    monitor types (`notification_prefs.py:20`), quiet hours
    (`quiet_hours.py:78`), relevance panel
    (`apps/web/src/subscriber/NotificationRelevancePanel.tsx`, read-only,
    advice only).
  - Verified: budget warnings ungated, hourly, default 3600
    (`apps/worker/worker/main.py:907-908, 1015-1017`,
    `apps/api/app/services/budget_warnings.py:70`); retention and
    credential sweeps ungated, purge-only, no alerts
    (`run_retention_sweep_safely`, `run_credential_sweep_safely`).
  - Verified: `/admin/health` card contents against
    `apps/web/src/admin/HealthPanel.tsx` (commit, tasks 24 h, messages,
    outbox, worker heartbeat, model-key presence).
  - Fixed: the uptime-monitor path — the workflow lives at the repo root
    (`.github/workflows/a30-uptime-monitor.yml`), not under the platform
    root; the cron `23 5 * * *` and daily live-API checks verified in the
    workflow itself. The old path 404s under the platform root.
  - Fixed: "Two watchers" lead-in — the section lists three items, so it
    now reads "Two watchers, plus a backup check".
  - Fixed: retention/credential sweep citation `1007-1014` → `1009-1014`
    (line 1007 is the Gmail maintenance check).
  - Fixed: "Not monitored" citation
    `docs/FREE_TIER_LIMITS_AND_MONITORING.md:21` → `:21-22` (line 21 is
    the heading; the list is line 22).
  - Fixed: relevance-panel citation — it lives in the web app
    (`apps/web/src/subscriber/NotificationRelevancePanel.tsx`), not in
    the two API files cited before.
  - Not verified by a live run: the monitors are off in production, so
    their behaviour was checked by reading the code at the base commit
    only; no stuck-task, site-down, or backup alert was observed firing.

## Source: AI-Platform/docs/status/SKILL_EXECUTION_STATUS.md

## Review notes (2026-12-05)

- Whether the `gateway_mediated` adapter should ever be enabled in
  production is an owner/lead decision: it is weaker isolation by design,
  read-only, and its timeouts are best-effort. This page does not recommend
  enabling it.
- `docs/SANDBOX_AND_OAUTH.md` section 1 still describes the gVisor/Firecracker
  container as the recommended production setup without saying the code
  refuses to use it today; that gap is already flagged in that file's own
  review notes.

- Claim-by-claim check (2026-12-05, task 422, base `64bee44`): every claim
  above was checked against the code at the base commit and verified, with
  two corrections and added citations (see below). Sources:
  `apps/worker/worker/skill_sandbox.py` (`selected_free_adapter` `:69-86`,
  `detect_isolation_backend` `:88-112`, `build_gvisor_command` `:115`,
  `validate_skill_manifest` `:143`, `SkillSandboxRunner.execute_skill`
  `:247-267`, daemon timeout thread `:368-371`), `apps/api/app/main.py`
  (skill routes `:4343`, `:4369`, `:4968`, `:5009`, `:5033`, `:5050`, `:5073`,
  `:5102`, `:5174`; 503 mapping `:5132-5133`; approval comment `:5123-5126`),
  `render.yaml` (`APP_ENV=production`, no `SKILL_EXEC_*` vars),
  `docs/PROJECT_STATUS.md:7`, `apps/web/src/i18n/translations.ts:1849`
  (`sfAdapterOff`), `docs/P9.2_PRODUCTION_BLOCKERS_AND_PATCHES.md:18`,
  `apps/api/app/skill_foundry_api.py:198` (`run_template_text`),
  `packages/providers/providers/tool_gateway.py:209` (`execute`),
  `apps/worker/worker/sandbox_limits_audit.py`, `docs/SANDBOX_AND_OAUTH.md`
  (Known limitations). `apps/worker/worker/skill_foundry.py` (`draft_skill`)
  also confirms drafts start read-only with `approval_status = draft`.
- Changed: (a) the no-approval-linkage route comment citation was
  `main.py:5125-5128`; the comment is at `:5123-5126` — fixed. (b) Firecracker
  detection was described as "via `/dev/kvm`" only; `detect_isolation_backend`
  also requires the `firecracker` binary — fixed. (c) Added the qualifier
  "with no adapter set" to the gVisor bullet and precise line citations
  throughout; no correct claim's meaning was changed.
- Not live-tested: the lifecycle routes (propose/activate/update/delete/
  versions/test/publish/runs) were verified to exist in `main.py` at the cited
  lines and to call only the stated code paths; no live server run was made,
  so "drafting, reviewing, approving, and publishing all work" is a
  code-reading claim, not a probed one.

## Source: AI-Platform/docs/status/VOICE_AND_SPEECH_STATUS.md

## Review notes (2026-12-05)

- تحققت من كل ادعاء في هذا الملف مقابل الكود عند الالتزام `64bee44`
  (الفرع `muse/p11-verify-voice`)، وأضفت الاستشهاد بالملف والدالة
  لكل ادعاء؛ وحدّثت سطر المصدر في الأعلى من `a0ebc176` إلى `64bee44`
  لأن هذا هو الالتزام الذي تم التحقق منه فعلًا.
- **تصحيح لملاحظة سابقة:** الملاحظة القديمة قالت إن التشغيل
  التلقائي «لا يمر عبر شارة قريبًا» — هذا غير صحيح عند هذا الالتزام.
  `TtsPlayButton.tsx` يمنع التشغيل التلقائي صراحةً عندما تكون الشارة
  مفعّلة: `if (soon) return; // marked "قريبًا": never auto-fetch audio`
  في `useEffect` الخاص بالتشغيل التلقائي، والزر نفسه معطّل
  (`disabled={soon || ...}`). فلا خطر أن يشتغل الصوت تلقائيًا
  والمزوّد ما زال يرجّع 429 ما دامت `FEATURE_SOON.ttsListen: true`.
  حُذفت الملاحظة القديمة لهذا السبب.
- لم أتحقق حيًّا من أن التفريغ يعمل على الإنتاج؛ كل ما سبق من
  قراءة الكود فقط.
- الصوت الافتراضي `Kore` اسم تقني من Gemini؛ لم أجد في الكود وصفًا
  عربيًا له (ذكر/أنثى، لهجة)، فلم أضف وصفًا من عندي.
- ما لم أتحقق منه: لم أبحث في كامل الشجرة عن استخدامات أخرى
  لـ `TtsPlayButton` أو `transcribeAudio` خارج الملفات المذكورة
  أعلاه، ولم أتحقق من أن صفحة الاستخدام تعرض فعلًا أغراض
  `voice_transcribe`/`voice_tts` — التسجيل في قاعدة البيانات
  فقط هو ما تم التحقق منه (`record_voice_usage`).

## Source: AI-Platform/docs/status/engine_gaps/ENGINE_10_GAP.md

## Review notes (2026-12-05)

- New page, batch 12 task 469, branch `muse/p12-engine-10-gap`, base
  9f75c92. Verified against current main, HEAD `8e3e5e4c`
  ("MUSE_TASKS: batch 13 (tasks 479-528)"); the file did not exist at
  that HEAD (`docs/status/engine_gaps/` has no files in the tree).
- Method: git-free. Base files were fetched with curl from
  raw.githubusercontent.com at current main; no git command was used.
  The patch was built with plain `diff -u` against `/dev/null` and
  verified with `patch -p1 --dry-run` on a fresh scratch directory.
- Sources read at `8e3e5e4c`: `docs/status/ENGINES_STATUS.md` (64 lines),
  `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md` (section 3 row
  10 and the engine-10 review note), `MASTER_PLAN_FULL_VERSION.md`
  (section 9), `docs/status/ENGINE_10_EVALUATION_GAP.md` (batch-10 page,
  for the overlap), `apps/api/app/agent_registry.py` (229 lines),
  `apps/api/app/services/chunk_quality.py` (34 lines),
  `apps/api/app/services/memory_retrieval_filter.py` (29 lines),
  `scripts/postdeploy_smoke.py` (198 lines, docstring and structure
  read), `migrations/versions/0037_agent_registry_m7.py` (table
  definition lines), `apps/web/src/qaPreview.ts` (header and sample
  data), `scripts/seed_qa_notifications.py` (docstring).
  Tree search used the GitHub API recursive tree at `8e3e5e4c` (1583
  paths under `AI-Platform/`, `truncated: false`).
- Counts stated are from that tree: 1583 paths under `AI-Platform/`,
  626 files under `tests/`, 32 Python files under
  `apps/api/app/services/`. No other counts are claimed.
- Not verified: the content of the 626 test files as a whole (only path
  matches were checked); whether the QA-tenant smoke account is still
  available for live eval runs.
- This page has no Arabic copy, so no Arabic wording decision arose; it
  follows the English style of the sibling pages in `docs/status/`.

## Source: AI-Platform/docs/status/engine_gaps/ENGINE_21_GAP.md

## Review notes (2026-12-05)

- The gap list was verified independently for this page (tree search
  plus greps above at HEAD a1c24ce), not copied from
  `ENGINES_STATUS.md`, the master plan, or the batch-10 gap page. All
  three agree with the result, and no engine-21 code appeared between
  base 39aaf91 and this HEAD.
- Not verified: a content-level search of `apps/web/src` for
  calendar/scheduling mentions — only file names were searched, and
  GitHub code search needs authentication, so a stray string in web
  code cannot be ruled out from this docs-only task. No scheduling UI
  was found by file name.
- Not verified: whether any live Google connection already holds the
  `calendar.readonly` scope — that needs a live connection/token check,
  outside this docs-only task (same open item as the spike doc).
- No Arabic copy is in this file, so no Arabic wording decision arose.
  Western digits throughout.

## Source: AI-Platform/docs/status/engine_gaps/ENGINE_23_GAP.md

## Review notes (2026-12-05)

- "No code" was verified by this page's author against the tree at HEAD
  `a1c24ce`, not only quoted: `legal` matches only the batch-10 gap page
  and `tests/unit/test_web_legal_pages.py`; `compliance`, `consent`,
  `jurisdiction`, `licens`, and `disclosure` match nothing. This agrees
  with `MASTER_ARCHITECTURE.md` ("no code as named") and with
  `docs/status/ENGINES_STATUS.md` ("None", checked at base `a0ebc176`).
- The `policy` matches were checked one by one and are other engines'
  policies (device commands, Android WebView, password rules); none is a
  legal engine.
- Both static pages were fetched at HEAD `a1c24ce` and read. Neither names
  a jurisdiction, a governing law, a license, or a disclosure duty.
  `terms.html` mentions the law only in generic clauses.
- `tests/unit/test_web_legal_pages.py` was read in full at HEAD `a1c24ce`;
  it tests static page content only.
- `docs/DATA_SAFETY.md`, `docs/DATA_SAFETY_AR.md`, `docs/PRIVACY_NOTE_AR.md`,
  and `docs/faq/FAQ_PRIVACY_AR.md` were verified to exist in the tree only;
  their contents were not read.
- No code was changed. No existing file was changed. No claim in an existing
  file was altered.

## Source: AI-Platform/docs/status/engine_gaps/ENGINE_24_GAP.md

## Review notes (2026-12-05)

- New page (batch 12, task 473). Branch `muse/p12-engine-24-gap`.
  The file did not exist at HEAD: a fetch of its exact raw URL
  returned HTTP 404, and no `docs/status/engine_gaps/` directory
  exists on main yet.
- Sources fetched from current main at HEAD
  `8e3e5e4c94d3e37ae9bada51e2bb41c3cce29d25` and read for this page:
  `docs/status/ENGINES_STATUS.md`,
  `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`
  (section 3 row 24, section 4 Decision Engine, section 5 item 8,
  review notes),
  `01_Projects/A30_AI_Executive/MASTER_PLAN_FULL_VERSION.md`
  (section 9),
  `01_Projects/A30_AI_Executive/MUSE_TASKS.md` (task 473),
  `docs/status/ENGINE_24_DECISION_GAP.md`,
  `apps/api/app/services/plan_gate.py` (197 lines, read in full),
  `apps/api/app/services/task_review.py` (278 lines, read in full),
  `apps/api/app/services/knowledge.py` (`hybrid_knowledge_search`),
  `apps/api/app/knowledge_citations.py` (`get_citations`),
  `apps/web/src/screens/KnowledgeAndGovernanceScreens.tsx`,
  `migrations/versions/0030_plan_gate.py` (`plan_gates` table),
  `apps/api/app/main.py` (approve routes only, by line search).
- Absence method: a filename search of the full repo tree at HEAD
  for `proposal`, `decision`, `governance`, and `option` under
  `Implementation/AI-Platform/`, plus reading the nearest
  fragments in full. No repo-wide content grep was run, so a
  dedicated module under an unrelated name would not have been
  found by filename; none is named in `ENGINES_STATUS.md` or
  `MASTER_ARCHITECTURE.md` either.
- No git commands and no clone were used. Files were fetched with
  `curl` from `raw.githubusercontent.com` and the GitHub API tree
  endpoint; the patch was built with plain `diff` and verified
  with `patch --dry-run` on a scratch copy.

## Source: AI-Platform/tools/probes/README.md

## Review notes (2026-12-05)

- Existence check (task 102): every probe named in this README exists in
  `tools/probes/` on main (live folder listing via the GitHub contents API,
  2026-12-05): w29-language-sync.mjs, w28-upload-progress.mjs,
  w30-admin-cards-390px.mjs, subscriber-table-sort-pager.mjs, w27-bulk-bar.mjs,
  quick-capture.mjs, command-palette.mjs, offline-indicator.mjs,
  draft-autosave.mjs, print.mjs, ar-mobile-390px.mjs, lib.mjs,
  memory-crud.mjs, chat-send.mjs, a11y-axe.mjs, spend-outlook.mjs.
  Missing: none.
- Not listed in this README but present in the same folder (same live
  listing): b2.mjs, b3.mjs, fab-pos.mjs, fc.mjs, mock-dialogs.mjs,
  mock-render.mjs, mock-shots.mjs, ov.mjs, pg.mjs, rv.mjs. The "Run" loop
  above executes every `tools/probes/*.mjs` except `lib.mjs`, so these
  unlisted files also run; the README does not say what they do. Owner/lead
  to confirm whether they belong in the coverage map or are scratch helpers.
