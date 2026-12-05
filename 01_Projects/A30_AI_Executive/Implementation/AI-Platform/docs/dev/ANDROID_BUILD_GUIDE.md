# Android Build Guide

How to build the A30 Android app (Kotlin + Jetpack Compose), from `apps/android/` and the Android CI workflows. All paths are under `01_Projects/A30_AI_Executive/Implementation/AI-Platform/` unless noted.

## What the app is

A native Android app in Kotlin using Jetpack Compose, Hilt, Retrofit, Room, and WorkManager. Package `com.a30.executive`, version 2.1.0 (versionCode 3). Minimum SDK 26 (Android 8.0), target and compile SDK 35, Java/Kotlin 17. Source: `apps/android/app/build.gradle.kts`; `apps/android/README.md`.

The debug build points at the live API (`https://a30-ai-platform-api.onrender.com/api/v1/`) by default and shows the live site (`https://ai-platform-0f4e.onrender.com/`) in a WebView. The API base URL is baked in at build time through `buildConfigField`; it is a URL, not a secret. Source: `apps/android/app/build.gradle.kts` (`debug` block, `API_BASE_URL` and `WEB_URL`).

## Prerequisites

- JDK 17 (Temurin in CI).
- Android SDK with platform-tools, platform android-35, and build-tools 35.0.0.
- Gradle 8.9.
- A phone or emulator running Android 8.0 or later for installing; the project targets the Samsung Galaxy A30 (Android 11, API 30) as its reference phone, but minSdk is 26. Source: `.github/workflows/a30-android-apk.yml`; `apps/android/app/build.gradle.kts`.

## The Gradle wrapper

`apps/android/` now has a Gradle wrapper (`gradlew`, `gradlew.bat`, `gradle/wrapper/`), pinned to Gradle 8.9 with a checked distribution hash. It was added on 2026-12-05. Its files were verified to run `./gradlew --version`; a full Android build through the wrapper has not been proven yet. CI still installs Gradle 8.9 with `gradle/actions/setup-gradle` and runs the plain `gradle` command. Locally you can use either `./gradlew ...` or an installed Gradle 8.9 from `apps/android/`. Source: directory listing of `apps/android/`; `.github/workflows/a30-android-apk.yml`.

## Building the debug APK

From `apps/android/`:

```bash
gradle testDebugUnitTest assembleDebug
```

Output: `app/build/outputs/apk/debug/app-debug.apk`. Source: `apps/android/README.md` (commands); `.github/workflows/a30-android-apk.yml`.

Install it on a connected phone with:

```bash
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

Or take the `A30-debug-apk` artifact from the `A30 Android build` workflow run (kept 14 days; the unit-test-reports artifact is kept 7 days). Before installing, update Android System WebView, and when Android asks, allow installs only for the app you opened the APK from — then turn that permission off again. Never install an APK that arrived through chat or email; only one built by this repo's runs. Google sign-in is hidden in v1 (it does not work in a WebView), so log in with email and password. Downloading a public repo's artifact needs a signed-in GitHub account. Source: `docs/ANDROID_INSTALL.md`; `.github/workflows/a30-android-apk.yml`.

To point a debug build at a different API (for example a local one), set `A30_DEBUG_API_BASE_URL` as a Gradle property or environment variable before building; the default is the live API above. Source: `apps/android/app/build.gradle.kts` (`debug` block).

## Tests

- **Unit tests:** `gradle testDebugUnitTest`. Test files live in `app/src/test/java/com/a30/executive/`: `AuthAndShizukuUnitTest`, `ManifestTest`, `NetworkErrorsTest`, `WebPolicyTest`, and `phonecontrol/` tests (`DeviceApiClientTest`, `DevicePollerTest`, `DeviceTokenHandlingTest`, `SafeCommandExecutorTest`). Source: `.github/workflows/a30-android-apk.yml`; directory listing of `app/src/test/`.
- **Instrumented tests, compile-only in CI:** `gradle assembleDebugAndroidTest` compiles the Espresso-web login test (`app/src/androidTest/java/com/a30/executive/WebLoginTest.kt`) on every Android push, but nothing runs it there — there is no emulator or device in that job. The test is executed on a physical device per `docs/android-login-test.md`. Source: `.github/workflows/a30-android-apk.yml` (inline comment).
- **Emulator launch check:** the `a30-android-emulator` workflow (on demand only) builds the debug APK, boots an emulator (API 30, x86_64, Google APIs), installs the APK, launches it, waits, and saves a screenshot plus crash logs as `emulator-shots`. It proves the app starts without crashing; it is not a functional test. Source: `.github/workflows/a30-android-emulator.yml`.
- **Smoke on emulator:** the `a30-android-smoke` workflow runs `tools/android-smoke/smoke.mjs` on an emulator (API 30, Pixel 5). Source: `.github/workflows/a30-android-smoke.yml`.

## Release builds — read this first

The `release` build type enables minification and resource shrinking, but there is **no `signingConfig`** in `app/build.gradle.kts`, so a plain release build produces `app-release-unsigned.apk`, which Android refuses to install. A signed release needs a keystore, and there is none in v1. Do not use the `release` APK from the `a30-workspace-android-apks` artifact (produced by the PR validation workflow) — it is unsigned. Source: `apps/android/app/build.gradle.kts` (`release` block); `docs/ANDROID_INSTALL.md`.

A release build also fails outright unless `A30_API_BASE_URL` is set to a production HTTPS API URL (Gradle property or environment variable); the build script throws a `GradleException` otherwise. The PR validation workflow sets it to the live API when it runs `assembleRelease`. Source: `apps/android/app/build.gradle.kts` (top of file); `.github/workflows/a30-source-validation.yml`.

```bash
A30_API_BASE_URL=https://a30-ai-platform-api.onrender.com/api/v1/ gradle assembleRelease
```

That produces an unsigned APK (see above) — useful only for checking that release compiles and minifies, not for installing.

## What CI does

| Workflow | When | What it builds/checks |
| --- | --- | --- |
| `a30-android-apk.yml` ("A30 Android build") | Pushes touching `apps/android/**`; on demand | JDK 17, SDK platform-tools, Gradle 8.9, `sdkmanager` android-35 / build-tools 35.0.0; `gradle testDebugUnitTest`, `gradle assembleDebug`, `gradle assembleDebugAndroidTest`; uploads `A30-debug-apk` (14 days) and `A30-unit-test-reports` (7 days) |
| `a30-source-validation.yml` (android-build job) | Pull requests to `main` that touch `apps/android/`; on demand | Same toolchain, plus PostHog CLI install; `gradle testDebugUnitTest assembleDebug assembleRelease` with both API URLs set to the live API; uploads `a30-workspace-android-apks` and the R8 mapping |
| `a30-android-emulator.yml` | On demand only | Builds the debug APK, boots an emulator, launches the app, saves screenshot + crash logs |
| `a30-android-smoke.yml` | Pushes touching `tools/android-smoke/**`; on demand | Builds the debug APK, runs `tools/android-smoke/smoke.mjs` on an emulator |

Source: the four workflow files in `.github/workflows/`. See also `docs/dev/CI_WORKFLOW_MAP.md`.

## Permissions (for context, not a build step)

The manifest requests `INTERNET`, `ACCESS_NETWORK_STATE`, `POST_NOTIFICATIONS`, `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_DATA_SYNC`, plus `RECORD_AUDIO`, `MODIFY_AUDIO_SETTINGS`, and `WRITE_EXTERNAL_STORAGE` (max SDK 28, for downloads on API 26–28). Shizuku is optional and off by default, enabled only when the user explicitly opts in. Firebase Cloud Messaging code is present (service in the manifest, `firebase.messaging` dependency), but the `com.google.gms.google-services` plugin is not applied in `app/build.gradle.kts`, so FCM is not wired up by the build as it stands. Source: `apps/android/app/src/main/AndroidManifest.xml` (via the verified notes in `apps/android/README.md`); `apps/android/app/build.gradle.kts`.

## Review notes (2026-12-05)

- The Gradle wrapper was added after this page was first written (see the wrapper section). A build through it has not been run yet.
- No build was run in this worktree (no JDK/Android SDK here), so the commands above are taken from the README and the workflow files, not from an observed successful build.
- The manifest permission list is taken from the verified review notes already in `apps/android/README.md`, not from a fresh read of `AndroidManifest.xml` line by line; the FCM plugin claim was checked against the `plugins` block in `app/build.gradle.kts`.
- The free Render host sleeps when idle, so the first load or first API reply on the phone can take up to about a minute; that is the host, not the APK. Source: `docs/ANDROID_INSTALL.md`.
