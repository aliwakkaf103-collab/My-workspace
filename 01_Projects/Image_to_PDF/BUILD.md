# Build and run

## Requirements
- Android Studio (current stable)
- JDK 17
- Android SDK Platform 35 or newer

## Steps
1. Open the `AndroidApp` folder in Android Studio.
2. Wait for Gradle sync.
3. Connect an Android device (USB debugging enabled) or start an emulator.
4. Select the app run configuration and press Run.

## Build APK
In Android Studio: **Build → Build Bundle(s) / APK(s) → Build APK(s)**.

Or, from a terminal in `AndroidApp`:
```bash
./gradlew assembleDebug
```

Expected debug APK: `app/build/outputs/apk/debug/app-debug.apk`.

## Privacy and permissions
Image selection uses the system picker and document saving uses the Storage Access Framework. The app does not request broad media access, internet access, or an account.

## Review notes (2026-12-05)

Checked 2026-12-05 against the live files in `AndroidApp/` on `main` (base 68c3855). What still matches, and what differs:

- Matches: JDK 17 — `app/build.gradle.kts` sets Java 17 source/target compatibility and JVM target 17. Android SDK Platform 35 — `compileSdk = 35`, `targetSdk = 35`. Android 8.0+ — `minSdk = 26` (API 26 is Android 8.0). Expected debug APK path `app/build/outputs/apk/debug/app-debug.apk` is the standard AGP output for the `app` module. Opening in Android Studio, Gradle sync, and Run still applies: the `app` module exists and `MainActivity` is the launcher activity (`AndroidManifest.xml`).
- Differs — no Gradle wrapper in the repo: `AndroidApp/gradlew`, `AndroidApp/gradlew.bat`, and `AndroidApp/gradle/wrapper/gradle-wrapper.properties` all return 404 on `main` (checked 2026-12-05), so the terminal step `./gradlew assembleDebug` cannot run as written. Either commit a wrapper (generate once with a local Gradle install or Android Studio) or change the step to use a system Gradle / the Android Studio Build menu. The Android Studio menu path (Build → Build Bundle(s) / APK(s) → Build APK(s)) is unaffected.
- Note — pinned toolchain versions: the root `build.gradle.kts` pins AGP 8.7.3 and Kotlin 2.0.21. BUILD.md promises only "current stable" Android Studio, so this is not a mismatch, but a fresh current-stable Studio may offer an AGP upgrade on first sync.
- Verified in the same pass (sources: `app/src/main/java/com/workspace/imagetopdf/MainActivity.kt`, `AndroidManifest.xml`): multi-image selection, up/down reorder, remove, portrait/landscape A4 pages via `PdfDocument`, one page per image fitted preserving aspect ratio, save via the Storage Access Framework create-document contract, Arabic UI strings, `supportsRtl="true"`, and no permissions declared in the manifest (no internet, no broad media access) — all consistent with README.md and the privacy section above.
