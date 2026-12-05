# Android phone control (op 15, Android side)

Status (updated 2026-12-03 ~23:10): app v2.1.0 (3) installs and launches on a Firebase Pixel 5 (API 30) and the site renders in its WebView after the build-target fix (Robo run 4); phone-control itself (pairing, commands) is NOT tested on a device. Original note: built locally. 30 JVM unit tests pass and `assembleDebug` produces a debug APK (2026-12-03, JDK 17, Android SDK 35, Gradle 8.9; version 2.0.0, package com.a30.executive). NOT run on a real phone, NOT live-probed. The GitHub Actions workflow could not start (account-level failure, every workflow in the repo fails in 3-4 s), so the build was done outside CI.

## Flow
1. Web UI: enroll the device, then create a pairing code (`POST /api/v1/devices/{id}/pairing-code`).
   The code is one-time and valid 10 minutes.
2. App, Settings screen (edge ⋯ menu → "الإعدادات والتحكم بالهاتف"), "Phone control" section: enter the workspace slug and the code. The app calls
   `POST {API_BASE_URL}devices/pair` with `{tenant_slug, code}`. On 200 it stores `data.device_token`
   in EncryptedSharedPreferences (file `a30_device_pairing`). The token is never shown or logged.
3. Start: a foreground service polls `GET device/commands` with `Authorization: Bearer dvt.*`
   every 15 s (never faster). Errors back off 30 s, 60 s, ... up to 5 min. A 401 clears the token and stops.
4. Each command is run by the safe executor and answered with
   `POST device/commands/{id}/result` `{status: done|failed, result: {...}}`.

## Executed kinds (exactly seven)
| kind | payload | notes |
|---|---|---|
| `device.open_app` | `{"package": "com.x.y"}` | launch intent for an installed package only. Android 10+ blocks background launches, so a tap-to-open notification is also posted. |
| `device.notify` | `{"title"?: str<=80, "text": str<=300}` | needs notification permission |
| `device.torch` | `{"on": true|false}` | needs a flash unit |
| `device.vibrate` | `{"ms": int 1..2000}` | needs a vibrator |
| `device.clipboard_set` | `{"text": str<=300}` | text is never echoed in the ack |
| `device.open_url` | `{"url": "https://..."}` | https only, host required, no user:pass, no whitespace, <=2000 chars. javascript:, intent:, file:, content:, http: are refused on the server and again on the phone. Like open_app, a tap-to-open notification is also posted. |
| `device.ring` | `{"seconds"?: int 1..20}` (default 20) | find my phone: alarm sound at max alarm volume, hard stop after `seconds`, then the alarm volume is restored. If the app process dies mid-ring the volume is not restored. |

Anything else (messages.*, calls.*, payments.*, device.ping, unknown) is never executed. It is acked
`failed` with `result.error = "refused:not_supported_on_device"` (the server only accepts done or failed).

## Server side
Closed. `apps/api/app/device_command_policy.py` COMMAND_ALLOWLIST lists `device.open_app`, `device.notify`,
`device.torch`, `device.vibrate`, `device.clipboard_set`, `device.open_url` and `device.ring` (risk low), and
`validate_command_payload` checks their payloads (package name, notify text/title limits, torch `on` boolean,
vibrate ms, clipboard text, https-only url, ring seconds) before a command is queued in `device_pairing.py`. Covered by
`tests/unit/test_device_command_policy_op13_14.py`. The four newest kinds (vibrate, clipboard_set, open_url, ring) are unit-tested, not tested on device.

## Tests
`cd apps/android && gradle testDebugUnitTest` (JDK 17, Android SDK 35).

## Review notes (2026-12-05)

Checked against live `main`, fetched 2026-12-05: the Android `phonecontrol` package
(`DevicePoller.kt`, `SafeCommandExecutor.kt`, `Models.kt`, `DeviceApiClient.kt`,
`AndroidDeviceActions.kt`, `DeviceTokenStore.kt`, `PhoneControlSection.kt`,
`PhoneControlService.kt`), `MainActivity.kt`, `app/build.gradle.kts`,
`apps/api/app/device_pairing.py`, `apps/api/app/device_command_policy.py`, and
`tests/unit/test_device_command_policy_op13_14.py`.

- Verified (device side): exactly three executed kinds (`device.open_app`,
  `device.notify`, `device.torch`); anything else is acked `failed` with
  `result.error = "refused:not_supported_on_device"` and never executed
  (`SafeCommandExecutor.kt`, `Models.kt` — also asserted in the unit tests). Poll every
  15 s with a 15 s floor, errors doubling the wait (30 s, 60 s, …) capped at 5 min, and
  a 401 clearing the token and stopping the service (`DevicePoller.kt`). Token stored
  in `EncryptedSharedPreferences`, file `a30_device_pairing`, never shown or logged
  (`DeviceTokenStore.kt`, `PhoneControlSection.kt`). Pair / poll / result endpoints and
  payloads match (`DeviceApiClient.kt`). Limits match: notify title ≤ 80, text ≤ 300 and
  required; open_app package ≤ 150 and package-name regex; torch `on` must be boolean.
  Tap-to-open notification for `open_app` (Android 10+ blocks background launches),
  torch needs a flash unit, notify needs notifications enabled
  (`AndroidDeviceActions.kt`). The pairing-code 10-minute TTL is now stated in Flow
  step 1 (`CODE_TTL_SECONDS = 600`, `device_pairing.py`); the Settings-screen wording
  in step 2 now matches `MainActivity.kt` (⋯ edge menu → "الإعدادات والتحكم بالهاتف").
- Verified (server side): pairing-code and pair endpoints, token prefix `dvt.`,
  commands-only scope, result accepts only `done`/`failed`, queue validation in
  `device_pairing.py`; test file exists at `tests/unit/test_device_command_policy_op13_14.py`
  (AI-Platform root, not under `apps/api/tests/`).
- CORRECTION NEEDED — the "Server side" paragraph above is wrong about the allowlist,
  so it was left as written (batch-4 rule: findings listed here, not rewritten) for
  the lead to decide: live `COMMAND_ALLOWLIST` in
  `apps/api/app/device_command_policy.py` lists 13 kinds, not only the three —
  `device.ping`, `device.sync`, `device.locate`, `notifications.read`, `messages.read`,
  `messages.send`, `calls.place`, `calls.end`, `payments.initiate`, `payments.status`,
  plus the three. Messages/calls/payments kinds are approval-gated (`pending_approval`
  until approved in the web UI), not refused outright, and `device.ping` is allowlisted
  and runs end-to-end in the server test (queued → delivered → done). The three-kinds
  claim holds for the Android executor only. Unknown kinds never reach the device: the
  server rejects them with 400 `COMMAND_NOT_ALLOWED`. Note also that an approved
  messages/calls/payments command *can* reach the device, and the Android executor
  then refuses it with `refused:not_supported_on_device` — never executed.
  `validate_command_payload` only validates the three kinds (returns no error for the
  others), so "checks their payloads" is accurate for the three.
- "30 JVM unit tests": counted 26 `@Test` in the three phone-control unit-test files
  plus 7 in `WebPolicyTest` = 33 across the four files checked; the "30" figure is
  dated 2026-12-03 and no test run was done here — lead to confirm.
- Version: the Status line says app v2.1.0 (3) but the build note in the same paragraph
  says version 2.0.0; live `app/build.gradle.kts` is versionName 2.1.0, versionCode 3 —
  lead to confirm whether 2.0.0 was the version at the 2026-12-03 build or a stale number.
- Gradle: no wrapper found at `apps/android/gradle/wrapper/gradle-wrapper.properties`
  (404) or `apps/android/gradlew` (404), so "Gradle 8.9" was not re-checked; the doc's
  `gradle testDebugUnitTest` implies system Gradle.
- Arabic: this file has no Arabic wording; `apps/web/src/i18n/arCopy.test.ts` was read
  first per the task rules (tanwin-then-alef ًا; `sfStep2` has no "(manifest)") — no
  Arabic change was needed.
