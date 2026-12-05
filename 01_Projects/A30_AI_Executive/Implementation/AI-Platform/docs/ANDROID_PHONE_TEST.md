# Android phone test: first run on the owner's phone

Short checklist for the first install of the A30 app on the owner's Samsung Galaxy A30.
Nothing here counts as passed until it is seen on the real phone (finish-line item 1 in
`docs/FINISH_LINE.md`). Checks 1-15 below cover item 1 only; section 4 is the phone-control checklist and section 5 the layout notes; item 2 (Back button goes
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
| 11 | Forecast card | Open **الميزانيات والاستخدام** (Budgets & Usage) | The card **توقّع المصروف لآخر الشهر** shows the projected month-end amount against the monthly limit, a basis line, and the line "تقدير استرشادي ما بيغيّر أي حد." Amounts are left-to-right numbers inside the Arabic text. If the card is simply missing, note it: it hides itself when the forecast cannot load |
| 12 | Monitors are off | Use the app normally for the test; do not expect any stuck-task, site-down or backup alert | No such alert arrives. The monitors only run when the operator turns on the worker flag `A30_MONITORS_ENABLED`, which is off for v1. Only the preference toggles from checks 7-8 exist |
| 13 | Conversation header menu | Open a conversation that has messages, then tap the **⋯** menu in its header | The header shows only the title, back and **⋯**. The menu lists **بحث في المحادثة** and **تعديل العنوان**, and a **مشاركة** group holding: نسخ المحادثة، تنزيل المحادثة، تصدير المحادثة (Markdown)، تصدير المحادثة (JSON) (and «حوّل هذا إلى مهارة» when available) |
| 14 | Drawer chat history | Open the side menu (☰) and tap **المحادثات** | The item expands to show: **+ محادثة جديدة**, **آخر محادثة مفتوحة** (only when a chat exists), and **عرض المزيد**, which lists all chats |
| 15 | Phone top bar | Look at the top bar on the phone, then open the user menu (your account icon) | The top bar has no (؟) help button and no refresh button on the phone. The language toggle and **الوضع الليلي** are inside the user menu |

## 4. Phone control: real-device checklist (Galaxy A30)

Nothing in this part has been run on a phone. The Kotlin handlers are unit-tested on a JVM
(`CommandHandlersAllKindsTest`) and the server validation is unit-tested; the device flow itself
(pairing, polling, the OS actions) is **not tested on device** until you tick these boxes.
Do parts A to D in order. Stop and note the step number at the first failure.

> ملخص عربي: ثبّت التطبيق (الأقسام 1 و2)، سجّل دخول الموقع، افتح «الأجهزة» وسجّل الهاتف وأنشئ رمز اقتران،
> أدخل المعرّف والرمز في إعدادات التطبيق ثم اضغط «تشغيل». بعدها أرسل أمرًا واحدًا لكل نوع وراقب الهاتف
> والنتيجة في لوحة الأوامر. الأنواع السبعة: فتح تطبيق، إشعار، كشاف، اهتزاز، نسخ نص، فتح رابط، رنين.

### A. Enrol and pair

| # | Step | Pass looks like |
|---|---|---|
| A1 | In the website (signed in as the owner), open the Devices section and enrol the phone with a name such as "A30 test phone" | The device appears in the list with a pairing state of "not paired" |
| A2 | Press the pairing-code button for that device | A one-time code appears. It is shown once and is valid for 10 minutes. Do not screenshot it into chat |
| A3 | In the app open the edge **⋯** menu, then "الإعدادات والتحكم بالهاتف", then the **Phone control (experimental)** section | Two fields: workspace slug and pairing code |
| A4 | Enter the workspace slug and the code, press **Pair** ("اقتران") | The message "Paired" ("تم الاقتران"). A wrong or old code gives "Code invalid, used or expired" and does not pair |
| A5 | Press **Start** ("تشغيل") | A permanent notification "A30 / التحكم بالهاتف مفعّل" with a stop action appears. The website device list now shows the device as paired |
| A6 | Allow notifications for the app when Android asks (needed for the notify test) | Android notification permission is on (Settings, Apps, the app, Notifications) |

### B. How to send a command

The website command panel (Devices and integrations, "أوامر الهاتف") now has payload fields for all seven executed
kinds, but it is still switched off: it shows "قريبًا" (soon) and its buttons are disabled
(`FEATURE_SOON.deviceCommands` in `apps/web/src/featureAvailability.ts`, because the phone side was never
tested). Two ways to send the test commands:
- once the lead turns that flag off in a build, use the panel (pick the kind, fill the payload field, press the queue button);
- today, use `curl` from a computer, as below. Replace the placeholders; never paste a token or password into chat.

```bash
API=https://a30-ai-platform-api.onrender.com/api/v1
read -r -p "owner email: " EMAIL; read -r -s -p "password: " PW; echo
TOKEN=$(curl -s -X POST "$API/auth/session" -H 'Content-Type: application/json' \
  -d "{\"email\":\"$EMAIL\",\"password\":\"$PW\"}" | python3 -c 'import sys,json;print(json.load(sys.stdin)["data"]["access_token"])')
curl -s "$API/devices" -H "Authorization: Bearer $TOKEN"        # note the id of "A30 test phone"
DEVICE_ID=PUT-THE-ID-HERE
send() { curl -s -X POST "$API/devices/$DEVICE_ID/commands" -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' -d "$1"; echo; }
```

Then each test below is one `send '{...}'` line. The reply says `"status":"queued"`. The phone picks it up
within about 15 seconds (it polls every 15 s, never faster). Read the result with
`curl -s "$API/devices/$DEVICE_ID/commands" -H "Authorization: Bearer $TOKEN"`: each command shows `done` or
`failed` with an error code (the website panel can show it too once it is switched on). These curl lines were NOT run against the live API.

### C. One test per command kind (all low risk, no approval step)

| # | Kind | Send | Pass looks like on the phone | Result in the panel |
|---|---|---|---|---|
| C1 | `device.notify` | `send '{"kind":"device.notify","payload":{"title":"A30 test","text":"hello from the web"}}'` | A notification "A30 test / hello from the web" | `done` |
| C2 | `device.torch` on | `send '{"kind":"device.torch","payload":{"on":true}}'` | The flashlight turns on | `done` (or `failed: no_flash_unit`) |
| C3 | `device.torch` off | `send '{"kind":"device.torch","payload":{"on":false}}'` | The flashlight turns off | `done` |
| C4 | `device.vibrate` | `send '{"kind":"device.vibrate","payload":{"ms":800}}'` | One buzz of about 0.8 s | `done` |
| C5 | `device.clipboard_set` | `send '{"kind":"device.clipboard_set","payload":{"text":"clip-test-123"}}'`, then paste into any text field | The pasted text is `clip-test-123` | `done`, and the result shows only the length, never the text |
| C6 | `device.open_url` | `send '{"kind":"device.open_url","payload":{"url":"https://example.com/"}}'` | The browser opens example.com, or a tap-to-open notification appears | `done` |
| C7 | `device.open_app` | `send '{"kind":"device.open_app","payload":{"package":"com.android.settings"}}'` | Settings opens, or a tap-to-open notification appears | `done` |
| C8 | `device.ring` | Put the phone on silent, then `send '{"kind":"device.ring","payload":{"seconds":8}}'` | The alarm sound plays loudly for about 8 s even on silent, then stops, and the **alarm** volume is back where it was (check Settings, Sounds, Volume) | `done` |
| C9 | `device.ring` from the website panel | Only after the panel is switched on (see part B): pick `device.ring`, leave seconds empty, press the queue button | Rings for up to 20 s (the default), then stops and the volume is restored | `done` |

### D. Things that must be refused or rejected

| # | Send | Pass looks like |
|---|---|---|
| D1 | `send '{"kind":"device.open_url","payload":{"url":"http://example.com/"}}'` | The server answers a validation error (422). Nothing is queued, nothing happens on the phone |
| D2 | `send '{"kind":"device.open_url","payload":{"url":"javascript:alert(1)"}}'` | Same: 422 |
| D3 | `send '{"kind":"device.vibrate","payload":{"ms":5000}}'` | 422 (the maximum is 2000) |
| D4 | `send '{"kind":"device.ring","payload":{"seconds":60}}'` | 422 (the maximum is 20) |
| D5 | `send '{"kind":"calls.place","payload":{"number":"+10000000000"}}'` | The status is `pending_approval`. The phone does nothing. Reject it: `curl -s -X POST "$API/device-commands/COMMAND_ID/decision" -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d '{"decision":"rejected","reason":"test"}'` (COMMAND_ID is the `id` in the send reply). Do not approve it: even an approved call or message is refused by the app |
| D6 | `send '{"kind":"messages.send","payload":{"to":"x","body":"x"}}'` | Same as D5: `pending_approval`, then reject it |
| D7 | `send '{"kind":"device.ping","payload":{}}'` | Queued, but the phone answers `failed` with `refused:not_supported_on_device`. Nothing happens on the phone. (`device.sync`, `device.locate` and `notifications.read` behave the same way) |
| D8 | In the app press **Stop**, then send `device.vibrate` | Nothing buzzes, the command stays `queued` until it expires (default 120 s), then shows `expired` |
| D9 | Revoke the device (website Devices section, or `curl -s -X POST "$API/devices/$DEVICE_ID/revoke" -H "Authorization: Bearer $TOKEN"`) | The app's next poll gets a 401, clears its token and stops. The foreground notification goes away |

### Seventeen kinds, where each one is covered

| Kind | On the phone | Real-device step |
|---|---|---|
| `device.open_app`, `device.notify`, `device.torch`, `device.vibrate`, `device.clipboard_set`, `device.open_url`, `device.ring` | executed | C1 to C9 |
| `device.ping`, `device.sync`, `device.locate`, `notifications.read` | refused (not implemented) | D7 |
| `messages.read`, `messages.send`, `calls.place`, `calls.end`, `payments.initiate`, `payments.status` | refused, and approval-gated on the server | D5, D6 |

## 5. Rotation and tablet layout notes (B021, B022)

Measured in desktop Chrome with a mocked API and an empty workspace, not in the Android WebView
(Chrome 83) and not on the A30. Treat the numbers as the CSS behaviour and re-check on the phone.
The width breakpoint is `max-width: 768px` (inclusive); the short-height class `vh-short` comes from JS at
height under 480 px and its rules only apply inside that same 768 px width query.

| Viewport (CSS px) | Layout seen | Notes |
|---|---|---|
| 411 x 751 (A30 portrait, from the 751 px innerHeight recorded in `viewportHeight.ts`) | Phone | Top bar 56 px, drawer 272 px, no horizontal scroll |
| 751 x 380 (estimated A30 landscape) | Phone, short | `vh-short` is on, so in the chat the top bar and title are hidden and the thread plus composer fill the screen. No horizontal scroll |
| 800 x 380 (a wider short landscape screen) | Desktop | Top bar 56 px plus a 31 px page header put the content start at y 80, which is 21% of the height. The page scrolls (the shell is 572 px tall) and the sticky sidebar is 324 px. `vh-short` is on but does nothing here, because its rules sit inside the 768 px query |
| 767 x 1024 and 768 x 1024 | Phone layout | Top bar 56 px, drawer 272 px, content 768 px wide, no horizontal scroll |
| 769 x 1024 | Desktop layout | Sidebar 208 px, content 561 px wide: the first width where the sidebar stays open, so the content column is narrowest here |
| 1024 x 768 (tablet landscape) | Desktop | Sidebar 208 px, content 816 px, fine |

- B021 (landscape header budget): the A30 in landscape should land on the 751 px row, where the chat is immersive.
  The width of 751 is an estimate. On the phone, rotate it and check the basics: the composer is fully visible,
  the thread scrolls, and the drawer can still be opened while the top bar is hidden (try the chevron in the
  conversation header and a swipe from the edge). If the drawer cannot be reached, note it as a failure.
  Pages other than chat keep the 56 px top bar in landscape.
- B022 (tablet 768): 768 px and below use the phone layout with a drawer, 769 px and above use the desktop layout.
  No horizontal overflow was found at 767, 768 or 769 px. No code change is proposed.
- Not checked: the Android WebView itself, real touch, the soft keyboard in landscape, RTL screenshots on a tablet.

## 6. Where to note failures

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

Fourth pass (task 229, base `51f45025`): structure and terms only — no mechanical fix. Headings 1–4 are unique; the table is 15 rows × 4 cells with no short or long rows; no `اً` in the file (tanwin-then-alef holds, e.g. "أخيرًا"). Every Arabic UI term matches the live label at this base: `navBudgets` "الميزانيات والاستخدام" (`translations.ts:402`), `forecastTitle` (`:970`), `relevanceTitle` (`:322`), `quietHoursTitle`/`quietHoursEnable` (`:306,308`), `themeToggleToNight` (`:713`), `navConversations` (`:396`), `showMore` (`:761`), `newChat`/`lastOpenChat` (`:723,191`), the five `notifPrefsType*` labels (`:300-304`), and the check-13 menu labels `searchInConv`/`renameConv`/`share`/`copyTranscript`/`downloadTranscript`/`exportConvMd`/`exportConvJson`/`makeSkill` (`:24,753-758,717-718`), confirmed against `ConversationsScreen.tsx:1363-1391` and `chrome.tsx:385-410` (`renderHistory`).
- Judgement calls, left as written: the Arabic summary groups checks 7–12 together ("... وبطاقة توقّع المصروف في صفحة الميزانيات (الفحوصات 7 إلى 12)") although check 12 (monitors off) is not on the Budgets page — "في صفحة الميزانيات" reads as attaching to the forecast card only, so the sentence is ambiguous, not wrong. The summary's "لوحة الفائدة" is a paraphrase, not the live title "كم الإشعارات مفيدة"; check 10 quotes the live title correctly. None of the lead's do-not-fix items (P9 vs P9.1, ten vs 50-domain matrix, traceability path prefix, root README items 1–7, endpoint-count drift) appear in this file.
