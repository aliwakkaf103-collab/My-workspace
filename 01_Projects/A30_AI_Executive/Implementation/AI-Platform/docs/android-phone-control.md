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
Note: `device.ping`, `device.sync`, `device.locate`, `notifications.read` and the approval-gated
messages/calls/payments kinds are allowlisted on the server and can be queued (see Server side); the Android
executor still refuses them with `refused:not_supported_on_device` — they are never executed on the phone.
Unknown kinds never reach the device at all: the server rejects them with 400 `COMMAND_NOT_ALLOWED`.

## Server side
Closed. `apps/api/app/device_command_policy.py` COMMAND_ALLOWLIST lists 17 kinds: the seven the Android
executor runs (`device.open_app`, `device.notify`, `device.torch`, `device.vibrate`, `device.clipboard_set`,
`device.open_url`, `device.ring`, all risk low) plus `device.ping`, `device.sync`, `device.locate` (risk low),
`notifications.read` (risk medium), and the approval-gated `messages.read`, `messages.send`, `calls.place`,
`calls.end`, `payments.initiate`, `payments.status` (risk sensitive). `validate_command_payload` checks the
payloads of the seven executor kinds (package name, notify text/title limits, torch `on` boolean, vibrate ms,
clipboard text, https-only url, ring seconds) and returns no error for the other kinds; it runs before a command
is queued in `device_pairing.py` (`queue_command`). Unknown kinds are rejected with 400 `COMMAND_NOT_ALLOWED`,
and messages/calls/payments kinds wait in `pending_approval` until approved in the web UI (`decide_command` in
`device_command_policy.py`) — they never reach the device before approval. Covered by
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
- FIXED in task 170 second pass (2026-12-05, base 3211453d): the "Server side" paragraph above
  is now corrected — live `COMMAND_ALLOWLIST` in `apps/api/app/device_command_policy.py`
  lists 17 kinds, not 13 (the batch-4 count missed the four newest executor kinds) and not only
  the seven executor kinds: `device.ping`, `device.sync`, `device.locate`,
  `notifications.read`, `messages.read`, `messages.send`, `calls.place`, `calls.end`,
  `payments.initiate`, `payments.status`, plus the seven. Messages/calls/payments kinds are
  approval-gated (`pending_approval` until approved in the web UI), not refused outright, and
  `device.ping` is allowlisted and runs end-to-end in the server test (queued → delivered → done).
  The seven-kinds claim holds for the Android executor only. Unknown kinds never reach the device:
  the server rejects them with 400 `COMMAND_NOT_ALLOWED`. Note also that an approved
  messages/calls/payments command *can* reach the device, and the Android executor
  then refuses it with `refused:not_supported_on_device` — never executed.
  `validate_command_payload` only validates the seven executor kinds (returns no error for the
  others), so "checks their payloads" is accurate for the seven.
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

- Second pass (task 170, 2026-12-05, base 3211453d — `MUSE_TASKS: batch 7 (179-228)`):
  re-checked every behaviour claim against live code; per-kind citations: seven executor kinds
  and their payload limits in `Models.kt` (`DeviceKinds.SUPPORTED`) and `SafeCommandExecutor.kt`
  (`execute`, `openApp`, `notify`, `torch`, `vibrate`, `clipboardSet`, `openUrl`, `ring`); poll
  15 s floor, doubling backoff capped at 5 min, 401 clears token and stops in `DevicePoller.kt`
  (`pollOnce`, `backoff`); pair/poll/result endpoints, `dvt.` token prefix and done|failed-only
  acks in `DeviceApiClient.kt`; token in EncryptedSharedPreferences file `a30_device_pairing` in
  `DeviceTokenStore.kt`; tap-to-open notifications, flash-unit/vibrator/notification checks, ring
  volume save/restore in `AndroidDeviceActions.kt`; foreground service in `PhoneControlService.kt`;
  server allowlist (17 kinds), approval gate (`command_requires_approval`, `APPROVAL_PREFIXES`),
  payload validation and 400 `COMMAND_NOT_ALLOWED` in `device_command_policy.py`
  (`COMMAND_ALLOWLIST`, `validate_command_payload`); queue, 10-minute pairing-code TTL
  (`CODE_TTL_SECONDS = 600`), pending_approval flow and audit event in `device_pairing.py`
  (`queue_command`); server tests in `tests/unit/test_device_command_policy_op13_14.py`
  (18 test methods, incl. `test_vibrate_clipboard_url_ring_payloads_validated`,
  `test_pending_approval_is_invisible_to_device_until_approved`,
  `test_queue_sets_expiry_and_poll_delivers_then_result_completes` with `device.ping`).
  Settings-screen wording re-verified in `MainActivity.kt:304`. App version still
  versionName 2.1.0, versionCode 3 in `app/build.gradle.kts`.
- Still open (unchanged from the batch-4 notes above): the "30 JVM unit tests" figure and
  the 2.0.0 vs 2.1.0 version note are dated 2026-12-03 claims; no test run was done here
  (docs-only task, no build/test). No B057-audit or CSP-header claim appears in this file,
  so nothing to fix on those; current main (3211453d) was used throughout.
