# Android v1 install: shortest path (sideload, no paid services)

For the owner's Galaxy A30. Nothing to buy: no Play Store listing, no developer account, no
signing certificate. Then follow `docs/ANDROID_PHONE_TEST.md` for what to check.
This repo is public, so this file has no private links.

> ملخص عربي: ما في متجر ولا دفع. نزّل `app-debug.apk` من تبويب Actions (سير العمل
> "A30 Android build"، الملف A30-debug-apk)، فكّ الضغط، ثبّته مع السماح المؤقت
> بالتثبيت من مصادر غير معروفة للتطبيق يلي فتحت منه الملف بس، وبعدها ارجع سكّر الإذن.

## What the build produces

- Workflow: `.github/workflows/a30-android-apk.yml` at the repo root (not under
  `AI-Platform/`), name **A30 Android build**. It runs on every push that touches
  `01_Projects/A30_AI_Executive/Implementation/AI-Platform/apps/android/` (or the workflow
  file itself) and by hand ("Run workflow"). It runs the
  JVM unit tests, compiles the instrumented tests, builds the debug APK, then uploads it
  (plus a 7-day unit-test-reports artifact).
- Artifact: **A30-debug-apk** (a zip holding `app-debug.apk`), kept 14 days. Re-run the
  workflow if it has expired.
- It is a **debug APK on purpose**: Android signs it automatically with a debug key, so it
  installs. It points at the live API (`https://a30-ai-platform-api.onrender.com/api/v1/`) and
  shows the live site (`https://ai-platform-0f4e.onrender.com/`) in a WebView.
- Do not use the `release` APK from the `a30-workspace-android-apks` artifact. That is an
  artifact name, not a workflow: it is produced by the PR validation workflow
  `.github/workflows/a30-source-validation.yml` ("A30 Source Validation"), which builds
  both debug and release APKs. The release build has no signing config, so it is
  `app-release-unsigned.apk` and Android refuses to install it. A signed release needs a
  keystore, which v1 does not have (plan with placeholders only: `docs/ANDROID_RELEASE_SIGNING.md`).
- App: package `com.a30.executive`, v2.1.0 (3), needs Android 8.0 or newer (minSdk 26).

## Steps

1. On a computer or the phone, open the repo on GitHub, **Actions**, **A30 Android build**,
   latest green run on `main`. Download **A30-debug-apk** and unzip it.
2. Get `app-debug.apk` onto the phone (phone browser download, or USB cable).
3. Update **Android System WebView** in the Play Store (or an APK mirror you already trust).
4. Open the APK. When Android asks, allow installs **only for the app you opened it from**.
5. Install and open. Then turn that unknown-sources permission off again.
6. Never install an APK that came through chat or email, only one built by this repo's runs.

## Syria notes

- GitHub: since September 2025 GitHub is available to developers in Syria again
  (https://github.blog/company/github-is-enabling-broader-access-for-developers-in-syria-following-new-government-trade-rules/).
  Downloading a public repo's artifact needs a signed-in GitHub account. I could not test
  from Syria, so if the page or download fails, do step 1 from a computer elsewhere and move
  the file over USB.
- No Google Play needed to install. Google sign-in is hidden inside the app for v1
  (it does not work in a WebView), so use the email and password login.
- The API runs on a free host that sleeps when idle: the first load or reply can take up to
  a minute. Mobile data to `onrender.com` is not tested from the phone yet.
- Everything used here is free: GitHub Actions on the public repo, the free hosting tier,
  and the debug signing key.

## Review notes (2026-12-05)

- Could not verify from here whether downloading a public repo's Actions artifact
  needs a signed-in GitHub account (needs a signed-out browser check); the claim
  in "Syria notes" is left as written.
- "The first load or reply can take up to a minute" and "mobile data to
  `onrender.com` is not tested from the phone yet" are untested-from-the-phone
  claims; they are left as written until the owner tests them on the Galaxy A30.
