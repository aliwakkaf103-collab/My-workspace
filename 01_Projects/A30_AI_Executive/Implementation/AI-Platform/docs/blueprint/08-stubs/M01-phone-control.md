# Stubs M01: phone control

Source: `04-sections/M01-phone-control/HANDOFF.md`. Most of M01 is device proof; the stubs cover server rules and executor code.

## Existing tests to keep green
- `tests/unit/test_device_pairing_op12.py`, `tests/unit/test_device_command_policy_op13_14.py`
- JVM: `apps/android/app/src/test/java/com/a30/executive/phonecontrol/SafeCommandExecutorTest.kt`, `CommandHandlersAllKindsTest.kt`, `DevicePollerTest.kt`
- `python -m pytest tests/security/test_android_hardening_b7.py` (Android source rules)

## New test stubs
| Name | Asserts | Fakes |
|---|---|---|
| `test_pairing_code_single_use` (extend `test_device_pairing_op12.py`) | A pairing code works once; the stored token is never in a response body after pairing or in a log line. | Injected clock for expiry. |
| `test_command_result_reason_required` (extend `test_device_command_policy_op13_14.py`) | A `failed` result without a reason is rejected, so the web list always shows why. | None. |
| `HandlerFailureReasonTest` (JVM, `phonecontrol/`) | Each executor kind returns `failed` with a non-empty reason when the system call is denied. One case per kind. | Fake Android services, same pattern as `CommandHandlersAllKindsTest.kt`. |
| `PollerBackoffTest` (JVM) | After a polling failure the next poll waits longer and resets on success. | Fake clock and fake HTTP client (as in `DevicePollerTest.kt`). |
| `LogRedactionTest` (JVM) | Logged URLs go through `WebPolicy.redactUrl`; the token string never appears in captured log output. | Capturing logger. |

## Fakes and injection points
Injected clock, fake HTTP client for the poller, fake system services for handlers. Names above are the ones already used by the existing JVM tests; read them before copying.

## Not stubbable
Pairing on the owner's Galaxy A30, each of the seven kinds returning `done` or an honest `failed`, and the battery-saver behavior of the polling service. These need the owner's device and a written checklist; screenshots or logcat lines with URLs redacted are the evidence. Without them the status stays `untested`.

## Not verified
The assertions inside the existing JVM tests were not re-read for this page; the new names are proposals.
