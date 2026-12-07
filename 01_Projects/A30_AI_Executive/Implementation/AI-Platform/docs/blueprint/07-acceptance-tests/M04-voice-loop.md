# Acceptance tests M04 — Voice loop

Speak to it, hear it answer. One checklist, taken from the acceptance criteria in the M04 handoff. M04 counts as done only when every row is passed with evidence, after the gate and a live probe. Written against origin/main `94e6466`. Paths are relative to `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`.

Handoff: [M04](../04-sections/M04-voice-loop/HANDOFF.md)
Plan: `docs/POST_V1_PLAN.md` M4 — "Voice loop: speak to it, hear it answer" (3–6 days). Outcome: hold to talk in the app, get a spoken answer; the one live TTS call (finish-line item 10) is proven first.

Evidence tags, one per row: `live` (deployed service or real device), `emulator`, `code-only` (unit test), `untested`. A row without a tag is not passed. Rows marked `[owner]` need the owner's device or account; if the owner time is not available the row stays `untested` and the report says so.

Each row names the endpoint or screen, the expected result, and how it is proven: `unit` (a unit test can prove it) or `live probe` (it needs a live call, an emulator run, or the owner's device). Tests are read and listed here, not run — no test result is claimed on this page.

No secret, token, key, password, or personal address in any log, report, or fixture. A live-probe report records the status and the model name only — never the key and never audio content.

## The loop under test

| Step | Endpoint / screen | Code (verified at base `94e6466`) |
|---|---|---|
| Transcribe a voice note | `POST /api/v1/chat/transcribe` — base64 audio in, text out | `apps/api/app/chat_api.py`: `register_chat_media` registers the route; `_transcribe_voice` decodes base64, calls `transcribe_voice_note`, records usage with purpose `voice_transcribe` |
| Speak a reply | `POST /api/v1/chat/tts` — text in, WAV audio out | `apps/api/app/chat_api.py`: `_speak_reply` calls `speak_text`, records usage with purpose `voice_tts`, returns `audio/wav` with `Cache-Control: no-store` |
| Service layer | — | `apps/api/app/services/voice.py`: `transcribe_voice_note`, `speak_text`, `record_voice_usage` (usage cost recorded as 0.0 on the Gemini free tier) |
| Provider layer | — | `packages/providers/providers/voice.py`: `transcribe_audio`, `synthesize_speech`, `MAX_AUDIO_BYTES = 10 * 1024 * 1024`, `MAX_TTS_CHARS = 4000` |
| Concurrency slot | — | `apps/api/app/chat_api.py`: `_voice_slot` (bounded semaphore, `VOICE_MAX_CONCURRENT`, default 4); when busy, 503 `SERVICE_UNAVAILABLE` with `retry_after_seconds: 3` |
| Web mic button | Chat composer | `apps/web/src/voice/VoiceRecorderButton.tsx`: `VoiceRecorderButton` (press to record via `MediaRecorder`, press again to stop) |
| Web voice calls | — | `apps/web/src/voice/voiceApi.ts`: `transcribeAudio` (`POST /chat/transcribe`), `synthesizeSpeech` (`POST /chat/tts`), `MAX_TTS_TEXT = 4000` |
| Web spoken reply | Assistant reply | `apps/web/src/voice/TtsPlayButton.tsx`: `TtsPlayButton` (fetches WAV from `/chat/tts`, plays inline) |
| Android mic permission | App WebView | `apps/android/app/src/main/java/com/a30/executive/MainActivity.kt`: `requestMic` (line 234; grants `RECORD_AUDIO` only for the in-app origin); `apps/android/app/src/main/java/com/a30/executive/WebHost.kt`: `onPermissionRequest` (line 138) forwards to `requestMic` |

Env names (names only): `GEMINI_API_KEY`, `TTS_MODEL`, `TTS_VOICE`, `VOICE_TRANSCRIBE_MODEL`, `VOICE_MAX_CONCURRENT`, `VOICE_TIMEOUT_SECONDS`. Defaults: `docs/dev/ENV_VARS_REFERENCE.md`.

## Checklist

| # | Endpoint / screen | Expected result | Proof |
|---|---|---|---|
| 4.1 | `POST /api/v1/chat/tts` | One live call with the real key succeeds and returns WAV audio; the report records the HTTP status and the model name only. If the quota blocks it, the quota blocker is reported as the honest result, not a pass. | live probe |
| 4.2 | `POST /api/v1/chat/transcribe` | One live call with the real key succeeds on a short test clip and returns text; the report records the HTTP status and the model name only. | live probe |
| 4.3 | `POST /api/v1/chat/transcribe`, `POST /api/v1/chat/tts` when busy | When all voice slots are taken, the call returns 503 `SERVICE_UNAVAILABLE` with `retry_after_seconds: 3` (`_voice_slot`, `apps/api/app/chat_api.py`) instead of hanging or exhausting the thread pool. | unit — `tests/unit/test_voice_health_isolation_m1.py` and neighbors |
| 4.4 | `POST /api/v1/chat/transcribe` (audio over 10 MiB), `POST /api/v1/chat/tts` (text over 4000 characters) | Over-limit input is refused: audio over `MAX_AUDIO_BYTES` and text over `MAX_TTS_CHARS` raise `VoiceError`, mapped to 400 `VALIDATION_ERROR` (`packages/providers/providers/voice.py`, `apps/api/app/chat_api.py`). | unit — `tests/unit/test_voice_audio_cap.py`, `tests/unit/test_voice.py` |
| 4.5 | `POST /api/v1/chat/transcribe` (bad base64, upstream failure) | Bad base64 gives 400 `VALIDATION_ERROR`; a provider rejection gives 400 `VALIDATION_ERROR`; an upstream failure gives 502 `UPSTREAM_UNAVAILABLE` (`_transcribe_voice`, `_speak_reply`, `apps/api/app/chat_api.py`). | unit — `tests/unit/test_voice.py`, `tests/unit/test_voice_mime_whitespace.py`, `tests/unit/test_voice_timeout_m1.py` |
| 4.6 | App: `VoiceRecorderButton` → `transcribeAudio` → chat send → `synthesizeSpeech` / `TtsPlayButton` | Hold to talk in the app records, transcribes, sends, and plays the reply; evidence tagged `emulator` or `live` device. | live probe — emulator first, then [owner] phone |
| 4.7 | App, on the owner's phone | Arabic: a fixed list of short test phrases, with the recognized text recorded per device; failures are listed, not hidden. | live probe — [owner] |
| 4.8 | App, on busy and quota errors | Busy and quota errors show a clear message in the app, not a silent failure. | live probe — emulator, then [owner] phone |
| 4.9 | Gate | The listed voice tests pass, and `gradle testDebugUnitTest` passes (JDK 17, SDK 35). | unit — `tests/unit/test_voice.py`, `test_voice_audio_cap.py`, `test_voice_health_isolation_m1.py`, `test_voice_mime_whitespace.py`, `test_voice_timeout_m1.py`, `test_web_chat_voice.py`, `test_web_voice_cancel.py`, `test_web_voice_press.py`, `test_web_voice_timer.py`; plus `tests/unit/test_docs_b7.py` for docs |

## Reporting a run

Each run is reported as: section, base SHA, row number, result (`pass`, `fail`, `untested`), evidence tag, one line of what was observed. A `fail` or `untested` row blocks the section; it is not rounded up.

## Review notes (2026-12-07)

- The same checks already appear in substance in `docs/blueprint/07-acceptance-tests/M01-M06.md` (rows 4.1–4.6 there). This page is the per-milestone expansion of those rows: it adds the endpoint/screen per check, the expected result, the unit-vs-live-probe split, and the verified file and function citations. It does not change what M04 must prove.
- Correction to the M04 handoff: the handoff places the two voice routes in `apps/api/app/main.py` (`_voice_slot`, `main.py:3646`). At base `94e6466` they live in `apps/api/app/chat_api.py` (`register_chat_media`, `_transcribe_voice`, `_speak_reply`, `_voice_slot`); `main.py` is 444 lines and only imports the contracts and `register_chat_media`. The code wins; this page cites `chat_api.py`.
- Also corrected: the handoff cites `MainActivity.kt:225-233` for the mic permission code; at base `94e6466` `requestMic` starts at line 234 and the `RECORD_AUDIO` grant is at lines 238–242. `WebHost.kt:137` in the handoff is line 138 at this base (`onPermissionRequest` forwards to `requestMic`).
- Out of scope, per the handoff: on-device Whisper models (fallback only), Coqui TTS (unmaintained), any paid speech service.
- Known risks, per `docs/POST_V1_PLAN.md` M4 and the handoff: Google TTS quota is the known blocker for rows 4.1–4.2; Arabic recognition quality varies by device (row 4.7); the emulator WebView is Chrome 83 and Web Speech API support there is unverified, so label it untested until checked.
- Nothing on this page claims a test result: the tests listed in row 4.9 were verified to exist at base `94e6466` (raw HEAD check) and were not run.
