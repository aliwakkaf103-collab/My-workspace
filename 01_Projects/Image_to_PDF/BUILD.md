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
