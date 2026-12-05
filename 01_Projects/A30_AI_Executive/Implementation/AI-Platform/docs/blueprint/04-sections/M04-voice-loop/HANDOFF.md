# M04 Handoff: voice loop, speak to it and hear it answer

Source: `docs/POST_V1_PLAN.md` M4 (3 to 6 days). First step is the one live TTS call that is still unproven (finish-line item 10).

## Scope

- Prove the existing endpoints live, once: transcribe a voice note, speak a reply.
- Hold to talk in the app, spoken answer back. Built-in Android SpeechRecognizer and TextToSpeech first, the Web Speech API on the web, the Google TTS endpoint as the high-quality path.
- Arabic quality check on the owner's phone.

## Out of scope

- On-device Whisper models (fallback only if built-in Arabic recognition disappoints; a 4 GB phone fits tiny models only).
- Coqui TTS (unmaintained, per the plan).
- Any paid speech service.

## Interface contracts

Shared envelope, auth, roles and error codes: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [data-models](../../03-contracts/data-models.md), [events-and-queue](../../03-contracts/events-and-queue.md), [env-names](../../03-contracts/env-names.md), [error-codes](../../03-contracts/error-codes.md).

Routes in `apps/api/app/main.py` (tag Conversations, scope `chat`):

| Route | Behavior |
|---|---|
| `POST /api/v1/chat/transcribe` | base64 audio in, text out. Bad base64 or a provider rejection gives 400 `VALIDATION_ERROR`; upstream failure gives 502 `UPSTREAM_UNAVAILABLE`. |
| `POST /api/v1/chat/tts` | text in, WAV audio out. Same error mapping. |

Both take a slot from a bounded semaphore (`VOICE_MAX_CONCURRENT`); when busy they return 503 `SERVICE_UNAVAILABLE` with `retry_after_seconds: 3` (`_voice_slot`, `main.py:3646`). Limits in `packages/providers/providers/voice.py`: audio at most 10 MiB (`MAX_AUDIO_BYTES`), TTS text at most 4000 characters (`MAX_TTS_CHARS`). Service wrapper: `apps/api/app/services/voice.py` (`transcribe_voice_note`, `speak_text`, `record_voice_usage`; usage purpose labels `voice_transcribe` and `voice_tts`, cost recorded as 0.0 on the Gemini free tier).

App side today: the WebView asks for the mic through `MainActivity.requestMic`, which requests `RECORD_AUDIO` (`MainActivity.kt:225-233`, `WebHost.kt:137`). The web side has voice recording components under `apps/web/src/voice`.

## Data it owns

Usage rows written through `record_voice_usage` into the existing usage tables. No new tables expected; if M04 needs one, propose it in a docs patch first.

## Env names (names only)

`GEMINI_API_KEY`, `TTS_MODEL`, `TTS_VOICE`, `VOICE_TRANSCRIBE_MODEL`, `VOICE_MAX_CONCURRENT`, `VOICE_TIMEOUT_SECONDS`. Defaults: `docs/dev/ENV_VARS_REFERENCE.md`.

## Files it owns

- `apps/api/app/services/voice.py`, `packages/providers/providers/voice.py`
- the two voice routes in `main.py` (changes only as small patches the lead approves)
- `apps/web/src/voice/`
- `apps/android/app/src/main/java/com/a30/executive/MainActivity.kt` mic permission code
- Tests: `test_voice.py`, `test_voice_audio_cap.py`, `test_voice_health_isolation_m1.py`, `test_voice_mime_whitespace.py`, `test_voice_timeout_m1.py`, `test_web_chat_voice.py`, `test_web_voice_cancel.py`, `test_web_voice_press.py`, `test_web_voice_timer.py`

## Files it must not touch

- Sign-in and WebView policy files (M2): `WebPolicy.kt`, `.../oauth/`.
- Phone-control executor (M1).
- Budget accounting rules in `apps/api/app/services/budget.py`.

## Acceptance criteria

1. One live `chat/tts` call and one live `chat/transcribe` call succeed with the real key, with the status and model name recorded (no key, no audio content in the report), or the quota blocker is reported as the honest result.
2. Hold to talk in the app records, transcribes, sends, and plays the reply; evidence tagged emulator or live device.
3. Arabic: a fixed list of short test phrases with the recognized text, per device; failures are listed, not hidden.
4. Busy and quota errors show a clear message, not a silent failure.
5. The listed voice tests and `gradle testDebugUnitTest` pass.

## Tests first

Extend the existing voice tests with the failing case first (new limit, new error code, new timer rule). Web voice behavior gets a test in the `test_web_voice_*` style before the component changes.

## Risks

- Google TTS quota is the known blocker (`docs/POST_V1_PLAN.md` M4 risks).
- Arabic recognition quality varies by device.
- The emulator WebView is Chrome 83; Web Speech API support there is unverified, so label it untested until checked.
- On-device models are heavy for the 4 GB phone.

## How to deliver patches back

- Work on a branch named `b7/<section>-<topic>` cut from a named base commit on origin/main (state the base sha in the report).
- Deliver `git format-patch <base>` output as attachments, with branch, commit id, what changed, and the gate result.
- Our gate runs before anything lands: the section's tests, `tests/unit/test_docs_b7.py` for docs, and a live probe where the section asks for one. The patch is applied with `git am` by the lead only.
- The builder never merges and never deploys. Free tier only. Report what was not run, and label every claim live, emulator, code-only or untested.
- Shared contracts live in the sibling Front 2 documents. This section links to them by name and does not redefine them: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [data-models](../../03-contracts/data-models.md), [events-and-queue](../../03-contracts/events-and-queue.md), [env-names](../../03-contracts/env-names.md), [error-codes](../../03-contracts/error-codes.md). If a contract file disagrees with the code cited here, the code wins and the disagreement goes in the cover note.
