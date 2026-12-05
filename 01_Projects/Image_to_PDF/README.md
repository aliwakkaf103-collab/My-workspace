# Image to PDF — Android

## Project
A privacy-first Android app for converting multiple photos/images into a PDF locally on the device.

## Current status
**MVP source scaffold completed.** A native Android project is included in `AndroidApp/`. It supports selecting multiple images, rearranging their order, choosing page orientation, generating a PDF, and saving it through Android's document picker.

## Product decisions
- Android-first, Kotlin + Jetpack Compose + Material 3.
- No account, server, cloud upload, ads, or analytics in MVP.
- Images stay on-device. Android Photo Picker is used to avoid broad media permissions.
- PDF creation uses Android's built-in `PdfDocument`.
- Default page size: A4; default orientation: portrait.
- Output quality: fit image inside page, preserve aspect ratio.

## Included
- Multi-image selection.
- Selected-image list and thumbnails.
- Move selected image up/down; remove images.
- A4 PDF generation in portrait or landscape.
- Save PDF through Storage Access Framework.
- Basic Arabic RTL-friendly interface.

## Not yet implemented
- Crop/perspective correction, advanced compression sliders, password protection, merge/split PDFs, PDF page extraction, OCR, history, and custom page sizes.
- Automated Android UI tests and signed release APK.

## Build
Open `AndroidApp/` in Android Studio (recent stable version), allow Gradle sync, then run on Android 8.0+ device/emulator. See `BUILD.md`.

## Acceptance checks
- Selecting multiple image files yields an ordered list.
- Reorder controls affect the resulting PDF page sequence.
- Removed items are excluded.
- PDF is generated with one page per image.
- The saved file opens as a valid PDF.
- No image is uploaded or sent to a server.

## Last updated
2026-11-29

## Review notes (2026-12-05)

- Wording — "Android Photo Picker is used": the code uses `ActivityResultContracts.GetMultipleContents()` (`app/src/main/java/com/workspace/imagetopdf/MainActivity.kt`, line 74), the generic multi-content picker, not the dedicated `PickVisualMedia` photo-picker contract. On Android 13+ the system picker UI is the photo picker, so the user-facing behaviour is close, but the named API differs. No wording change made here; flagging for the owner to decide.
- Build steps: see the "Review notes (2026-12-05)" section in BUILD.md — the Gradle wrapper files are missing from `AndroidApp/`, so `./gradlew assembleDebug` cannot run as written. Everything else in the build steps (JDK 17, SDK 35, Android 8.0+) still matches the Gradle files.
- Verified 2026-12-05 against live `main` (base 68c3855): the feature claims above (multi-select, reorder, A4 portrait/landscape, `PdfDocument`, SAF save, Arabic RTL UI, no permissions) are all present in `MainActivity.kt` / `AndroidManifest.xml`.
