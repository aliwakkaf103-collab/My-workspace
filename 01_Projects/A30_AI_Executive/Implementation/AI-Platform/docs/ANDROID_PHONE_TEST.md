# Android phone test: first run on the owner's phone

Short checklist for the first install of the A30 app on the owner's Samsung Galaxy A30.
Nothing here counts as passed until it is seen on the real phone (finish-line item 1 in
`docs/FINISH_LINE.md`). Checks 1-15 below cover item 1 only; item 2 (Back button goes
back one page, a file upload works, a download or export lands in Downloads) has no
check in this file yet. This repo is public, so this file contains no private links.

> ملخص عربي: نزّل ملف الـ APK من آخر تشغيل ناجح لسير عمل "A30 Android build" في تبويب
> Actions، ثبّته على الهاتف مع السماح المؤقت بالتثبيت من مصادر غير معروفة، ثم جرّب بالترتيب:
> تسجيل الدخول، الواجهة العربية من اليمين لليسار، إرسال رسالة، شريط عدم الاتصال، وبقاء
> الجلسة بعد إغلاق التطبيق، ثم تفضيلات الإشعارات وساعات الهدوء ولوحة الفائدة وبطاقة توقّع
> المصروف في صفحة الميزانيات (الفحوصات 7 إلى 12)، وأخيرًا شكل الواجهة الجديد: قائمة «⋯» في
> رأس المحادثة، بند «المحادثات» المتفرع في القائمة الجانبية، والشريط العلوي على الهاتف
> (الفحوصات 13 إلى 15). سجّل أي عطل بالرقم والخطوة مع لقطة شاشة.

## 1. Download the APK from CI

1. Open the repo on GitHub and go to the **Actions** tab.
2. Open the latest successful **A30 Android build** run on `main` (it runs on every change
   under `apps/android/` and can also be started manually with "Run workflow").
3. At the bottom of the run page, download the artifact named **A30-debug-apk**. It is a
   zip; inside it is `app-debug.apk`. Artifacts are kept for 14 days, so use a recent run.
4. Get `app-debug.apk` onto the phone (download it in the phone's browser while signed in
   to GitHub, or copy it over USB).

## 2. Install safely

1. Before installing, update **Android System WebView** in the Play Store; the app renders
   the website inside a WebView.
2. Open `app-debug.apk` on the phone. Android asks to allow installs from this source:
   allow it **only for the app you opened the file with** (browser or file manager).
3. Install, then open the app.
4. After the install, go back and **turn the unknown-sources permission off again**
   (Settings -> Apps -> the app you used -> Install unknown apps).
5. Only ever install APKs built by this repo's own Actions runs. Never install one received
   through chat or email.

## 3. Test in this order

| # | Check | What to do | Pass looks like |
|---|---|---|---|
| 1 | App opens | Tap the app icon | Loading screen shows "A30 AI Executive v2.1.0 (3)", then the website login appears |
| 2 | Login | Sign in with the owner account's **email and password** (the Google button is hidden inside the app on purpose: Google sign-in cannot complete there yet, post-v1 list) | Login succeeds and the conversations screen opens |
| 3 | Arabic RTL | Look at the login and main screens | Arabic text reads right-to-left, nothing cut off or mirrored wrongly |
| 4 | Send a message | Open a conversation, send a short message | The message sends and a reply arrives (the free API sleeps when idle; the first reply can take up to a minute) |
| 5 | Offline banner | Turn on airplane mode, watch the screen, then turn it off | While offline a banner appears ("ما في اتصال بالإنترنت. رح تتحدّث البيانات أول ما يرجع الاتصال."); it disappears and data refreshes when the connection returns |
| 6 | Session persistence | Sign in, kill the app from the recents view, reopen it | The app opens straight into the signed-in screens without asking for the password again |
| 7 | Notification preferences | Open **الإشعارات** (Notifications), read the preferences list | Five checkboxes, all labels readable and right-aligned: اكتمال المهام، تنبيهات اتصال Gmail، تنبيهات المهام العالقة، تنبيهات تعطل الموقع، تنبيهات النسخ الاحتياطي |
| 8 | A preference sticks | Untick **تنبيهات تعطل الموقع**, close and reopen the app, open Notifications again | It is still unticked. Tick it back afterwards |
| 9 | Quiet hours | In the same panel, under **ساعات الهدوء**, tick **فعّل ساعات الهدوء**, set a from and to time, save | The message "انحفظت ساعات الهدوء." appears and the times are still there after reopening. Untick it again at the end |
| 10 | Relevance panel | Scroll down to **كم الإشعارات مفيدة** | Either the empty line "لا توجد إشعارات كافية للقياس بعد." or one row per type with a percentage and counts. Nothing is cut off at the screen edge, and it is advice only (nothing gets muted) |
| 11 | Forecast card | Open **الميزانيات والتكلفة** (Budgets & Usage) | The card **توقّع المصروف لآخر الشهر** shows the projected month-end amount against the monthly limit, a basis line, and the line "تقدير استرشادي ما بيغيّر أي حد." Amounts are left-to-right numbers inside the Arabic text. If the card is simply missing, note it: it hides itself when the forecast cannot load |
| 12 | Monitors are off | Use the app normally for the test; do not expect any stuck-task, site-down or backup alert | No such alert arrives. The monitors only run when the operator turns on the worker flag `A30_MONITORS_ENABLED`, which is off for v1. Only the preference toggles from checks 7-8 exist |
| 13 | Conversation header menu | Open a conversation that has messages, then tap the **⋯** menu in its header | The header shows only the title, back and **⋯**. The menu lists **بحث في المحادثة** and **تعديل العنوان**, and a **مشاركة** group holding: نسخ المحادثة، تنزيل المحادثة، تصدير المحادثة (Markdown)، تصدير المحادثة (JSON) (and «حوّل هذا إلى مهارة» when available) |
| 14 | Drawer chat history | Open the side menu (☰) and tap **المحادثات** | The item expands to show: **+ محادثة جديدة**, **آخر محادثة مفتوحة** (only when a chat exists), and **عرض المزيد**, which lists all chats |
| 15 | Phone top bar | Look at the top bar on the phone, then open the user menu (your account icon) | The top bar has no (؟) help button and no refresh button on the phone. The language toggle and **الوضع الليلي** are inside the user menu |

## 4. Where to note failures

- For each failed check write: the check number, what actually happened, and a screenshot.
- Add them as a dated bullet in `docs/OPEN_ITEMS.md`, or send them to the assistant chat
  with the screenshots. Do not mark any finish-line item passed until the phone shows it.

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
