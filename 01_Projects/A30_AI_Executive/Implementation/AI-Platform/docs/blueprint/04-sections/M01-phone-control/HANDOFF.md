# M01 Handoff: phone control works end to end on the owner's phone

Source: `docs/POST_V1_PLAN.md` M1 (3 to 5 days, needs the owner's device time). Status of the code: server side closed, phone side built, device proof missing (`docs/android-phone-control.md`, status line).

## Scope

- Prove pair, command, result on a real Galaxy A30: pair with a code from the website, run `device.open_app`, `device.notify`, `device.torch` (and the four newer kinds `device.vibrate`, `device.clipboard_set`, `device.open_url`, `device.ring`) from the web, see the result come back.
- Fix whatever the device run finds in the pairing flow, the 15 s polling service, or the executor.
- Record evidence per kind: live device, emulator, code-only, or untested.

## Out of scope

- Shizuku capabilities (parked until M1 is proven, `docs/POST_V1_PLAN.md` open items).
- Executing `messages.*`, `calls.*`, `payments.*`, `device.ping`, `device.sync`, `device.locate`, `notifications.read` on the phone. The executor refuses them with `refused:not_supported_on_device` (`docs/android-phone-control.md`, Executed kinds).
- Loosening the approval gate: `APPROVAL_PREFIXES = ("messages.", "calls.", "payments.")` in `apps/api/app/device_command_policy.py` stays.

## Interface contracts

Shared envelope, auth, roles and error codes: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [data-models](../../03-contracts/data-models.md), [events-and-queue](../../03-contracts/events-and-queue.md), [env-names](../../03-contracts/env-names.md), [error-codes](../../03-contracts/error-codes.md).

All paths are under `/api/v1`, declared in `apps/api/app/device_pairing.py` unless noted.

| Caller | Route | Shape |
|---|---|---|
| Web user | `POST /devices/{device_id}/pairing-code` | 201, one-time code, valid 10 minutes. Needs `device:write`. |
| Phone | `POST /devices/pair` | body `{tenant_slug, code}`; 200 returns `data.device_token` (prefix `dvt.`). Rate limited (see `docs/dev/api/rate_limit.md`). |
| Web user | `POST /devices/{device_id}/commands` | body `{kind, payload}`; 201. Unknown kind: 400 `COMMAND_NOT_ALLOWED`. |
| Web user | `GET /devices/{device_id}/commands`, `GET /devices/pairing-status`, `POST /devices/{device_id}/revoke` | list, state, revoke. |
| Phone | `GET /device/commands` | device token only; polled every 15 s, backoff 30 s up to 5 min on error; a 401 clears the token. |
| Phone | `POST /device/commands/{command_id}/result` | body `{status: "done"|"failed", result}`. |

Payload limits (`validate_command_payload`, `device_command_policy.py`): `device.notify` title at most 80 and text at most 300 characters; `device.vibrate` ms 1 to 2000; `device.clipboard_set` text at most 300; `device.open_url` https only, at most 2000 characters; `device.ring` seconds 1 to 20. Command timeout defaults 120 s, maximum 3600 s (`DEFAULT_TIMEOUT_SECONDS`, `MAX_TIMEOUT_SECONDS`).

## Data it owns

Tables `device_pairing_codes` (code stored as `code_hash`, `used_at`, `expires_at`) and the device command queue rows written by `queue_command` (`device_pairing.py`). The token lives on the phone in EncryptedSharedPreferences, file `a30_device_pairing`.

## Env names (names only)

`API_BASE_URL` is a build constant in the Android app, not a server variable. Server side: no new variables. Shared names are in `docs/dev/ENV_VARS_REFERENCE.md` (`TRUST_CLIENT_IP_HEADER`, `AUTH_RATE_LIMIT_PER_MINUTE`).

## Files it owns

- `apps/api/app/device_pairing.py`, `apps/api/app/device_command_policy.py`
- `apps/android/app/src/main/java/com/a30/executive/phonecontrol/`, `.../services/`
- `docs/android-phone-control.md`
- `tests/unit/test_device_pairing_op12.py`, `tests/unit/test_device_command_policy_op13_14.py`

## Files it must not touch

- `apps/android/.../WebHost.kt`, `WebPolicy.kt` and `.../oauth/` (owned by M2).
- `apps/api/app/services/voice.py`, `transactional_mail.py` (M4, M3).
- `apps/api/app/main.py` except one-line registrations the lead asks for.
- Anything under `apps/android/.../shizuku/`.

## Acceptance criteria

1. On the owner's device, a pairing code created in the web UI pairs the phone and the token is stored, never shown or logged.
2. Each of the seven executor kinds queued from the web returns `done` or an honest `failed` with a reason; results are visible in the web command list.
3. A killed polling service (battery saver) is documented with the observed behavior and the owner's setting that fixes it.
4. `docs/android-phone-control.md` status line is updated with evidence tags per kind.
5. `gradle testDebugUnitTest` (JDK 17, SDK 35) and the two unit test files above pass.

## Tests first

Write or extend before changing code: a JVM test for any executor change in `apps/android/app/src/test`, and the unit tests above for any server rule. Device steps are a written checklist run with the owner; screenshots or logcat lines (URLs redacted, `WebPolicy.redactUrl`) are the evidence.

## Risks

- Android 10+ blocks background launches; `open_app` and `open_url` also post a tap-to-open notification (`docs/android-phone-control.md`).
- Battery savers can stop the 15 s polling service on a Galaxy A30.
- `device.ring` does not restore alarm volume if the process dies mid-ring.
- Needs the owner's device time; without it the section stays untested, and must say so.

## How to deliver patches back

- Work on a branch named `b7/<section>-<topic>` cut from a named base commit on origin/main (state the base sha in the report).
- Deliver `git format-patch <base>` output as attachments, with branch, commit id, what changed, and the gate result.
- Our gate runs before anything lands: the section's tests, `tests/unit/test_docs_b7.py` for docs, and a live probe where the section asks for one. The patch is applied with `git am` by the lead only.
- The builder never merges and never deploys. Free tier only. Report what was not run, and label every claim live, emulator, code-only or untested.
- Shared contracts live in the sibling Front 2 documents. This section links to them by name and does not redefine them: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [data-models](../../03-contracts/data-models.md), [events-and-queue](../../03-contracts/events-and-queue.md), [env-names](../../03-contracts/env-names.md), [error-codes](../../03-contracts/error-codes.md). If a contract file disagrees with the code cited here, the code wins and the disagreement goes in the cover note.
