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
| 10 | Relevance panel | Scroll down to **كم الإشعارات مفيدة** | Either the empty line "ما في إشعارات كافية للقياس لسا." or one row per type with a percentage and counts. Nothing is cut off at the screen edge, and it is advice only (nothing gets muted) |
| 11 | Forecast card | Open **الميزانيات والتكلفة** (Budgets & Usage) | The card **توقّع المصروف لآخر الشهر** shows the projected month-end amount against the monthly limit, a basis line, and the line "تقدير استرشادي ما بيغيّر أي حد." Amounts are left-to-right numbers inside the Arabic text. If the card is simply missing, note it: it hides itself when the forecast cannot load |
| 12 | Monitors are off | Use the app normally for the test; do not expect any stuck-task, site-down or backup alert | No such alert arrives. The monitors only run when the operator turns on the worker flag `A30_MONITORS_ENABLED`, which is off for v1. Only the preference toggles from checks 7-8 exist |
| 13 | Conversation header menu | Open a conversation that has messages, then tap the **⋯** menu in its header | The header shows only the title, back and **⋯**. The menu lists **بحث في المحادثة** and **تعديل العنوان**, and a **مشاركة** group holding: نسخ المحادثة، تنزيل المحادثة، تصدير المحادثة (Markdown)، تصدير المحادثة (JSON) (and «حوّل هذا إلى مهارة» when available) |
| 14 | Drawer chat history | Open the side menu (☰) and tap **المحادثات** | The item expands to show: **+ محادثة جديدة**, **آخر محادثة مفتوحة**, your recent chats, and **عرض المزيد**, which lists all chats |
| 15 | Phone top bar | Look at the top bar on the phone, then open the user menu (your account icon) | The top bar has no (؟) help button and no refresh button on the phone. The language toggle and **الوضع الليلي** are inside the user menu |

## 4. Where to note failures

- For each failed check write: the check number, what actually happened, and a screenshot.
- Add them as a dated bullet in `docs/OPEN_ITEMS.md`, or send them to the assistant chat
  with the screenshots. Do not mark any finish-line item passed until the phone shows it.
