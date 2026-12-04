# Android phone test: first run on the owner's phone

Short checklist for the first install of the A30 app on the owner's Samsung Galaxy A30.
Nothing here counts as passed until it is seen on the real phone (finish-line items 1-2 in
`docs/FINISH_LINE.md`). This repo is public, so this file contains no private links.

> ملخص عربي: نزّل ملف الـ APK من آخر تشغيل ناجح لسير عمل "A30 Android build" في تبويب
> Actions، ثبّته على الهاتف مع السماح المؤقت بالتثبيت من مصادر غير معروفة، ثم جرّب بالترتيب:
> تسجيل الدخول، الواجهة العربية من اليمين لليسار، إرسال رسالة، شريط عدم الاتصال، وبقاء
> الجلسة بعد إغلاق التطبيق. سجّل أي عطل بالرقم والخطوة مع لقطة شاشة.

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

## 4. Where to note failures

- For each failed check write: the check number, what actually happened, and a screenshot.
- Add them as a dated bullet in `docs/OPEN_ITEMS.md`, or send them to the assistant chat
  with the screenshots. Do not mark any finish-line item passed until the phone shows it.
