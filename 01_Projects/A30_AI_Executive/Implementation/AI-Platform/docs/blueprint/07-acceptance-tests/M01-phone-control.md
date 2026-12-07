# M01 acceptance tests: phone control on the owner's Galaxy A30

One checklist for M01, taken from the acceptance criteria in the M01 handoff. M01 counts as done only when every row is passed with evidence, after the gate and a live probe on the owner's device. Written against origin/main `94e6466`. Paths are relative to `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`.

Sources: [M01 handoff](../04-sections/M01-phone-control/HANDOFF.md) (its acceptance criteria are the checklist source), `docs/POST_V1_PLAN.md` M1 (3 to 5 days, needs the owner's device time), `docs/android-phone-control.md` (flow, executed kinds, server side, tests). The combined file [M01-M06](M01-M06.md) already carries the same checks in substance (its rows 1.1 to 1.6); this page is the per-milestone version of those rows, expanded to one row per executor kind and per server rule. See "Review notes (2026-12-07)" for the differences.

Evidence tags, one per row: `live` (real device), `emulator`, `code-only` (unit test), `untested`. A row without a tag is not passed. Rows marked `[owner]` need the owner's Galaxy A30; if the owner time is not available the row stays `untested` and the report says so.

Proof column: `unit test` means the check can be proven by a named test that already exists at base (listed, not run — no test result is claimed here); `live probe` means it needs the owner's device. Tests are read/listed, not run. Never claim untested success.

Common gate for M01: `tests/unit/test_device_pairing_op12.py` and `tests/unit/test_device_command_policy_op13_14.py`, `tests/unit/test_docs_b7.py` for docs, and for Android work `cd apps/android && gradle testDebugUnitTest` (JDK 17, SDK 35). No secret, token, key, password or personal address in any log, report or fixture. Env variable names only.

## 1. Pairing

| # | Check | Endpoint or screen | Expected result | Proof |
|---|---|---|---|---|
| 1.1 | Pairing code created in the web UI pairs the phone | Web: `apps/web/src/devices/DevicePairing.tsx` calls `POST /api/v1/devices/{device_id}/pairing-code` (`create_pairing_code`, `apps/api/app/device_pairing.py`); app Settings screen, "Phone control" section, enter workspace slug and code | 201, one-time code, valid 10 minutes (`CODE_TTL_SECONDS = 600`); phone pairs | live probe [owner] |
| 1.2 | Code is one-time: reuse is rejected | `POST /devices/pair` (`pair_device`, `device_pairing.py`) | Second use of the same code fails; a new code replaces the old one | unit test: `test_full_flow_code_is_one_time`, `test_new_code_replaces_old_and_wrong_tenant_fails` in `tests/unit/test_device_pairing_op12.py` |
| 1.3 | Expired code is rejected | `POST /devices/pair` (`pair_device`, `device_pairing.py`) | Code past `expires_at` fails to pair | unit test: `test_expired_code_rejected` in `tests/unit/test_device_pairing_op12.py` |
| 1.4 | Token is stored, never shown or logged | `POST /devices/pair` returns 200 with `data.device_token`; Android `DeviceTokenStore.kt` stores it in EncryptedSharedPreferences, file `a30_device_pairing` | Token stored on the phone; never shown in the UI and never written to a log | unit test: `test_code_and_token_stored_hashed_only` in `tests/unit/test_device_pairing_op12.py`; live probe [owner] (read logcat with URLs redacted, `WebPolicy.redactUrl`) |
| 1.5 | Pairing is rate limited | `POST /devices/pair` (`pair_device`, `device_pairing.py`); limits in `docs/dev/api/rate_limit.md` | Repeated pairing attempts are throttled | unit test: `test_pair_is_rate_limited` in `tests/unit/test_device_pairing_op12.py` |
| 1.6 | Revoke kills the token and blocks re-pair | `POST /devices/{device_id}/revoke` (`revoke_device`, `device_pairing.py`); state via `GET /devices/pairing-status` (`pairing_status`) | After revoke the old token is refused and the device cannot re-pair with it | unit test: `test_revoke_kills_token_and_blocks_repair` in `tests/unit/test_device_pairing_op12.py` |

## 2. The seven executor kinds

Each kind is queued from the web with `POST /devices/{device_id}/commands` (`queue_command`, `device_pairing.py`, 201), picked up by the phone's foreground service polling `GET /device/commands` (`device_poll_commands`, `DevicePoller.kt` `pollOnce`, every 15 s, `intervalMs = 15_000L`), run by the safe executor (`SafeCommandExecutor.kt` `execute`), and answered with `POST /device/commands/{command_id}/result` (`device_command_result`, `device_poll_commands` companion route in `device_pairing.py`) with `status: done` or an honest `failed` with a reason. Results are visible in the web command list `GET /devices/{device_id}/commands` (`list_device_commands`, `device_pairing.py`).

| # | Check | Endpoint or screen | Expected result | Proof |
|---|---|---|---|---|
| 2.1 | `device.open_app` opens the app | Queue from the web; executor `SafeCommandExecutor.kt` `openApp` | The named installed package opens; on Android 10+ a background launch is blocked, so a tap-to-open notification is also posted | live probe [owner] |
| 2.2 | `device.notify` shows a notification | Queue from the web; executor `notify`; payload limits in `validate_command_payload` (`device_command_policy.py`): title at most 80, text at most 300 characters | Notification appears on the phone | live probe [owner] |
| 2.3 | `device.torch` toggles the flashlight | Queue from the web; executor `torch`; payload `{"on": true\|false}` | Flashlight turns on and off as queued | live probe [owner] |
| 2.4 | `device.vibrate` vibrates the phone | Queue from the web; executor `vibrate`; payload `ms` 1 to 2000 (`validate_command_payload`) | Phone vibrates for the queued duration | live probe [owner] |
| 2.5 | `device.clipboard_set` sets the clipboard | Queue from the web; executor `clipboardSet`; payload text at most 300 characters | Clipboard holds the queued text; the text is never echoed in the ack | live probe [owner] |
| 2.6 | `device.open_url` opens an https link | Queue from the web; executor `openUrl`; payload https only, at most 2000 characters (`validate_command_payload`, `_https_url_error`); Android 10+ also posts a tap-to-open notification | The link opens in the phone browser | live probe [owner] |
| 2.7 | `device.ring` rings the phone | Queue from the web; executor `ring`; payload `seconds` 1 to 20, default 20 (`validate_command_payload`) | Phone rings at full alarm volume and stops after `seconds`; alarm volume is restored afterwards | live probe [owner] |
| 2.8 | Every kind returns `done` or an honest `failed`, visible in the web command list | `GET /devices/{device_id}/commands` (`list_device_commands`) | Each queued kind shows `done` or `failed` with a reason in the web list | live probe [owner] |

## 3. Server rules (code-only)

| # | Check | Endpoint or screen | Expected result | Proof |
|---|---|---|---|---|
| 3.1 | Unknown kind is rejected | `POST /devices/{device_id}/commands` (`queue_command`, `device_pairing.py`) | 400 `COMMAND_NOT_ALLOWED` | unit test: `test_unknown_kind_rejected` in `tests/unit/test_device_command_policy_op13_14.py` |
| 3.2 | Payload limits are enforced before queueing | `validate_command_payload` (`apps/api/app/device_command_policy.py`), called by `queue_command` | Over-long notify title/text, vibrate ms outside 1..2000, over-long clipboard text, non-https or over-long URL, ring seconds outside 1..20 are refused | unit test: `test_phone_action_kinds_allowlisted_and_validated`, `test_vibrate_clipboard_url_ring_payloads_validated` in `tests/unit/test_device_command_policy_op13_14.py` |
| 3.3 | `messages.*`, `calls.*`, `payments.*` wait in `pending_approval` | `queue_command` sets `status = "pending_approval"` when `command_requires_approval` (`device_command_policy.py`); decided by `decide_command` (needs `approval:decide`) | Sensitive kinds never reach the device before approval in the web UI | unit test: `test_sensitive_kinds_need_approval`, `test_pending_approval_is_invisible_to_device_until_approved`, `test_rejected_command_never_reaches_device` in `tests/unit/test_device_command_policy_op13_14.py` |
| 3.4 | Allowlisted but unimplemented kinds are refused on the phone | `COMMAND_ALLOWLIST` (`device_command_policy.py`): `device.ping`, `device.sync`, `device.locate`, `notifications.read` marked `"implemented": "no"`; Android `DeviceKinds.REFUSED_NOT_SUPPORTED` (`Models.kt`) | The executor acks them `failed` with `result.error = "refused:not_supported_on_device"`; they are never executed | unit test: `test_every_entry_has_an_implemented_flag_and_yes_set_matches_the_phone` in `tests/unit/test_device_command_policy_op13_14.py`; live probe [owner] to see the ack on a real device |
| 3.5 | Command timeouts: default 120 s, maximum 3600 s | `DEFAULT_TIMEOUT_SECONDS = 120`, `MAX_TIMEOUT_SECONDS = 3600` (`device_command_policy.py`); enforced by `expire_due_commands` and the poll sweep in `device_poll_commands` | A command not picked up or not answered in time expires instead of running late | unit test: `TestTimeoutsAndTransitions` (`test_queued_command_expires_before_pickup`, `test_delivered_command_expires_without_result`, `test_expired_command_cannot_be_decided`) in `tests/unit/test_device_command_policy_op13_14.py` |
| 3.6 | Approval gate is not loosened | `APPROVAL_PREFIXES` (`device_command_policy.py`) | `messages.`, `calls.`, `payments.` (and `device.ui_`) kinds still require approval; no change to the gate | unit test: `test_calls_messages_payments_still_gated_or_unknown` in `tests/unit/test_device_command_policy_op13_14.py` |

## 4. Polling service and device conditions

| # | Check | Endpoint or screen | Expected result | Proof |
|---|---|---|---|---|
| 4.1 | Polling runs every 15 s and backs off on error | `DevicePoller.kt` `pollOnce` / `run` / `backoff` (`intervalMs = 15_000L`, `maxBackoffMs = 300_000L`); `GET /device/commands` (`device_poll_commands`) | Polls every 15 s, never faster; errors back off 30 s, doubling, up to 5 min | live probe [owner] (observe poll timing in logcat) |
| 4.2 | A 401 clears the token and stops polling | `DevicePoller.kt` `run` / `pollOnce`; `get_device_context` (`device_pairing.py`) | On 401 the stored token is cleared and the service stops | live probe [owner] |
| 4.3 | A killed polling service (battery saver) is documented with the observed behavior and the owner's setting that fixes it | Owner's Galaxy A30, battery saver on; record in `docs/android-phone-control.md` | The observed behavior (missed or delayed commands) and the exact setting that fixes it are written down | live probe [owner] |
| 4.4 | `device.ring` volume caveat is observed or recorded | Executor `ring` (`SafeCommandExecutor.kt`) | If the app process dies mid-ring the alarm volume is not restored; the run notes whether this was observed | live probe [owner] (or recorded as not observed) |

## 5. Docs and gate

| # | Check | Endpoint or screen | Expected result | Proof |
|---|---|---|---|---|
| 5.1 | Status line in `docs/android-phone-control.md` carries an evidence tag per kind | Read `docs/android-phone-control.md` | Each of the seven kinds is tagged `live`, `emulator`, `code-only` or `untested` | read the file (code-only) |
| 5.2 | `gradle testDebugUnitTest` (JDK 17, SDK 35) passes | `apps/android` | Android unit tests pass | unit test run (gate) |
| 5.3 | The two server unit test files pass | `tests/unit/test_device_pairing_op12.py`, `tests/unit/test_device_command_policy_op13_14.py` | Both files pass | unit test run (gate) |

## Out of scope (not acceptance)

- Shizuku capabilities (parked until M01 is proven, `docs/POST_V1_PLAN.md` open items).
- Executing `messages.*`, `calls.*`, `payments.*`, `device.ping`, `device.sync`, `device.locate`, `notifications.read` on the phone (see row 3.4).
- `device.ui_read` / `device.ui_*` kinds: allowlisted and approval-gated (`COMMAND_ALLOWLIST`, `APPROVAL_PREFIXES` includes `device.ui_`), implemented in the executor via the accessibility service (`SafeCommandExecutor.kt` `executeUi`, `A30AccessibilityService.kt`); not part of the M01 seven-kind proof and not checked here.

## Review notes (2026-12-07)

- The same checks already appear in substance in [M01-M06](M01-M06.md) rows 1.1 to 1.6: 1.1 (pairing, token stored) is rows 1.1 and 1.4 here; 1.2 (seven kinds) is rows 2.1 to 2.8; 1.3 (unknown kind) is row 3.1; 1.4 (approval wait) is row 3.3; 1.5 (killed polling service) is row 4.3; 1.6 (status line tags) is row 5.1. This page expands them to one row per kind and per server rule, with the endpoint or screen and the proving test named for each.
- `docs/POST_V1_PLAN.md` M1 names only three kinds (`device.open_app`, `device.notify`, `device.torch`); the handoff and the allowlist prove seven. The four newer kinds (`device.vibrate`, `device.clipboard_set`, `device.open_url`, `device.ring`) are unit-tested, not tested on device.
- The handoff says `APPROVAL_PREFIXES = ("messages.", "calls.", "payments.")`; the code at base `94e6466` also includes `"device.ui_"` (`device_command_policy.py` line 62). Row 3.6 records the code as it is.
- `docs/android-phone-control.md` says the allowlist lists 17 kinds; the code at base lists 18 (`COMMAND_ALLOWLIST` adds `device.ui_read`, `"implemented": "yes"`). The seven executor kinds are unchanged.
- `docs/android-phone-control.md` status line (updated 2026-12-03 ~23:10) says phone control itself (pairing, commands) is NOT tested on a device. Every `[owner]` row above is therefore `untested` until the owner run happens; nothing in this page claims a device result.

## Reporting a run

Each run is reported as: section (M01), base SHA, row number, result (`pass`, `fail`, `untested`), evidence tag, one line of what was observed. A `fail` or `untested` row blocks the section; it is not rounded up. Evidence is a screenshot or a logcat line (URLs redacted, `WebPolicy.redactUrl`) for live rows, and the test name plus its pass for code-only rows.
