# Android phone control (op 15, Android side)

Status (updated 2026-12-03 ~23:10): app v2.1.0 (3) installs and launches on a Firebase Pixel 5 (API 30) and the site renders in its WebView after the build-target fix (Robo run 4); phone-control itself (pairing, commands) is NOT tested on a device. Original note: built locally. 30 JVM unit tests pass and `assembleDebug` produces a debug APK (2026-12-03, JDK 17, Android SDK 35, Gradle 8.9; version 2.0.0, package com.a30.executive). NOT run on a real phone, NOT live-probed. The GitHub Actions workflow could not start (account-level failure, every workflow in the repo fails in 3-4 s), so the build was done outside CI.

## Flow
1. Web UI: enroll the device, then create a pairing code (`POST /api/v1/devices/{id}/pairing-code`).
2. App, Settings tab, "Phone control": enter the workspace slug and the code. The app calls
   `POST {API_BASE_URL}devices/pair` with `{tenant_slug, code}`. On 200 it stores `data.device_token`
   in EncryptedSharedPreferences (file `a30_device_pairing`). The token is never shown or logged.
3. Start: a foreground service polls `GET device/commands` with `Authorization: Bearer dvt.*`
   every 15 s (never faster). Errors back off 30 s, 60 s, ... up to 5 min. A 401 clears the token and stops.
4. Each command is run by the safe executor and answered with
   `POST device/commands/{id}/result` `{status: done|failed, result: {...}}`.

## Executed kinds (exactly three)
| kind | payload | notes |
|---|---|---|
| `device.open_app` | `{"package": "com.x.y"}` | launch intent for an installed package only. Android 10+ blocks background launches, so a tap-to-open notification is also posted. |
| `device.notify` | `{"title"?: str<=80, "text": str<=300}` | needs notification permission |
| `device.torch` | `{"on": true|false}` | needs a flash unit |

Anything else (messages.*, calls.*, payments.*, device.ping, unknown) is never executed. It is acked
`failed` with `result.error = "refused:not_supported_on_device"` (the server only accepts done or failed).

## Server side
Closed. `apps/api/app/device_command_policy.py` COMMAND_ALLOWLIST lists `device.open_app`, `device.notify` and
`device.torch` (risk low), and `validate_command_payload` checks their payloads (package name, notify text/title
limits, torch `on` boolean) before a command is queued in `device_pairing.py`. Covered by
`tests/unit/test_device_command_policy_op13_14.py`. Not yet proven on the owner's device (needs his phone).

## Tests
`cd apps/android && gradle testDebugUnitTest` (JDK 17, Android SDK 35).
