# M01 ownership: phone control on the owner's Galaxy A30

Branch `muse/p16-bp-m01-ownership`. Base `94e6466` on `main`.
Source: `docs/blueprint/04-sections/M01-phone-control/HANDOFF.md` — its
"Files it owns", "Files it must not touch" and "Data it owns" headings are
the source of record for this page. If this page and the HANDOFF disagree,
the HANDOFF wins.

## Milestone

M01 (M1 in `docs/POST_V1_PLAN.md`): phone control works end to end on the
owner's Galaxy A30 — pair the phone with a code from the website, run
`device.open_app`, `device.notify`, `device.torch` (and the four newer kinds
`device.vibrate`, `device.clipboard_set`, `device.open_url`, `device.ring`)
from the web, see the result come back. Effort 3–5 days, most of it device
testing with the owner (`docs/POST_V1_PLAN.md`, M1). Server side closed,
phone side built, device proof missing (`docs/android-phone-control.md`,
status line; `docs/blueprint/04-sections/M01-phone-control/HANDOFF.md`).

## Files it owns

Every path below was checked against the repo tree at base `94e6466` and
exists there. All paths are relative to
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/`.

### Server

- `apps/api/app/device_pairing.py` — pairing codes, device token issue,
  command queue. `create_pairing_code` (line 83) inserts into
  `device_pairing_codes` with `code_hash`; `pair_device` (line 110)
  verifies the hash; `queue_command` (line 190) inserts rows into
  `device_commands`; `device_poll_commands` (line 285) serves the phone's
  15 s poll; `device_command_result` (line 304) records results.
- `apps/api/app/device_command_policy.py` — payload limits and the approval
  gate. `APPROVAL_PREFIXES` (line 62) and `command_requires_approval`
  (line 157) decide which kinds need owner approval before queueing.

### Phone (Android)

- `apps/android/app/src/main/java/com/a30/executive/phonecontrol/` —
  11 files at base: `A30AccessibilityService.kt`,
  `AndroidDeviceActions.kt`, `CommandSignature.kt`, `DeviceApiClient.kt`,
  `DevicePoller.kt`, `DeviceTokenStore.kt`, `HttpTransport.kt`,
  `Models.kt`, `PhoneControlSection.kt`, `PhoneControlService.kt`,
  `SafeCommandExecutor.kt`.
- `apps/android/app/src/main/java/com/a30/executive/services/` — 1 file
  at base: `Services.kt`.

### Docs and tests

- `docs/android-phone-control.md` — the phone-control doc; its status line
  carries the evidence tags per kind (live device, emulator, code-only,
  untested).
- `tests/unit/test_device_pairing_op12.py` — unit tests for pairing.
- `tests/unit/test_device_command_policy_op13_14.py` — unit tests for the
  command policy.

## Data it owns

- Table `device_pairing_codes` — code stored as `code_hash`, with `used_at`
  and `expires_at` (`device_pairing.py`, `create_pairing_code`, line 97).
- Table `device_commands` — the device command queue rows written by
  `queue_command` (`device_pairing.py`, line 217).
- The device token lives on the phone in EncryptedSharedPreferences, file
  `a30_device_pairing` (HANDOFF, "Data it owns").

## Files it must not touch

Every path below was checked against the repo tree at base `94e6466` and
exists there. The owner in brackets is the milestone that owns it, per the
HANDOFF and `docs/blueprint/09-ownership/README.md`.

- `apps/android/app/src/main/java/com/a30/executive/WebHost.kt` (M02).
- `apps/android/app/src/main/java/com/a30/executive/WebPolicy.kt` (M02).
- `apps/android/app/src/main/java/com/a30/executive/oauth/` (M02) — 1 file
  at base.
- `apps/api/app/services/voice.py` (M04).
- `apps/api/app/services/transactional_mail.py` (M03).
- Anything under `apps/android/app/src/main/java/com/a30/executive/shizuku/`
  — Shizuku capabilities are parked until M1 is proven
  (`docs/POST_V1_PLAN.md`, open items). 1 file at base.
- `apps/api/app/main.py` except one-line registrations the lead asks for
  (see "Shared files" below).

Out of scope for the milestone itself (HANDOFF, "Out of scope"): executing
`messages.*`, `calls.*`, `payments.*`, `device.ping`, `device.sync`,
`device.locate`, `notifications.read` on the phone — the executor refuses
them with `refused:not_supported_on_device`. Loosening the approval gate is
forbidden: `APPROVAL_PREFIXES` in `device_command_policy.py` stays as the
lead defines it.

## Shared files: nobody owns them, the lead reviews

These four files are shared across milestones. M01 does not own any of
them. All four exist at base `94e6466` (checked against the repo tree).

| File | Why M01 touches it | How a builder delivers the change |
|---|---|---|
| `apps/api/app/main.py` | The only file where M01's server code is wired in: `device_pairing_router` and `device_command_policy_router` are imported and their routes extended onto the app (lines 382–386). | One-line registrations only, and only a line the lead asks for. Send it as its own separate small patch, named as a registration patch, so the lead can apply or drop it without the rest of the work. Never bundle it inside a feature patch. |
| `apps/web/src/i18n/translations.ts` | Any user-visible phone-control string in the web UI (pairing code screen, command list, revoke) needs an Arabic/English string here. | One small patch per screen or per string set, listing the exact keys added or changed. No string changes bundled with server or Android patches. |
| `openapi.yaml` | The pairing, command and result routes (`POST /devices/{device_id}/pairing-code`, `POST /devices/pair`, `POST /devices/{device_id}/commands`, `GET /devices/{device_id}/commands`, `GET /devices/pairing-status`, `POST /devices/{device_id}/revoke`, `GET /device/commands`, `POST /device/commands/{command_id}/result`) are declared here; the spec must match `device_pairing.py`. | One small patch that changes only the spec entries for the routes M01 changed, with the matching code change referenced by patch name. If the code and the spec disagree, the code wins and the disagreement goes in the cover note (HANDOFF, "How to deliver patches back"). |
| `apps/web/src/styles/global.css` | Any phone-control web screen that needs a layout or style change (for example the full-height pairing screen on the old Android WebView, where `vh` units resolve to 0 — use the `--vh` shim, `docs/POST_V1_PLAN.md`, engineering follow-ups). | One small patch per screen, styles only, no markup or logic in the same patch. |

General rule for shared files, from `docs/blueprint/09-ownership/README.md`
(section 2): nobody owns them, the lead reviews. A builder who needs a
file no section lists stops and asks the lead through the parent; they do
not edit it and note it afterwards (README, section 4).

## Overlaps with other milestones

- `WebPolicy.kt`, `WebHost.kt`, `oauth/`: M02 only. M01 lists them as
  forbidden; M04 also lists them as forbidden (README, section 3, item 4).
- `apps/api/app/main.py`: M04 may add its two voice routes and M06 its
  three handlers there; M01, M02, M03, M05 must not touch it except a
  registration line the lead asks for (README, section 2). The mail
  delivery recorder `_record_mail_delivery` lives in `main.py` but its
  table belongs to M03.
- `apps/api/app/security.py`, `deps.py`, `envelope.py`: M02 and M03 forbid
  `security.py`; M05 and M06 forbid `deps.py` and `envelope.py`. M01 does
  not list them; treat them the same unless the lead says otherwise
  (README, section 2).

## Review notes (2026-12-07)

- The same ownership is already covered in substance in
  `docs/blueprint/09-ownership/README.md` (combined ownership coverage for
  M01–M06, base `2b65507a`): its M01 row lists the same code, data and
  narrow-edit rules, and its sections 2–4 cover the shared files and the
  M02/M04 overlaps. This per-milestone page adds the verified-at-base
  path list, the function-level citations, and the shared-file delivery
  table; the HANDOFF stays the source, and the README stays the combined
  map. If the three disagree, the HANDOFF wins.
- Discrepancy found while verifying at base `94e6466`: the HANDOFF quotes
  `APPROVAL_PREFIXES = ("messages.", "calls.", "payments.")`, but
  `device_command_policy.py` line 62 at base reads
  `APPROVAL_PREFIXES = ("messages.", "calls.", "payments.", "device.ui_")`
  — a fourth prefix, `device.ui_`, is present in the code. The code wins;
  the HANDOFF line is stale on this point. Nothing in this page changes
  the gate: loosening it is still forbidden.
- `openapi.yaml` sits at the AI-Platform root, not under `apps/api/`.
  The `services/` Android directory holds a single file at base
  (`Services.kt`); the `oauth/` and `shizuku/` directories likewise hold
  one file each at base.
- Nothing was run. Tests are listed, not run: the two unit test files
  above, plus `gradle testDebugUnitTest` (JDK 17, SDK 35) and a JVM test
  in `apps/android/app/src/test` for any executor change (HANDOFF,
  "Acceptance criteria" and "Tests first"). No test result is claimed.
  Device proof is still missing — the milestone needs the owner's device
  time, and until then the section stays untested and must say so.
