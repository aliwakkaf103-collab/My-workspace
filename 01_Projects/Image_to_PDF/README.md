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
