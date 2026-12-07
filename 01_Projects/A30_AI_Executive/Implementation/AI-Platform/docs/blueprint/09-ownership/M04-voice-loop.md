# M04 ownership: voice loop

Base `94e6466` on `main`, verified 2026-12-07. Source: the
"Files it owns", "Files it must not touch" and "Data it owns" headings of
[../04-sections/M04-voice-loop/HANDOFF.md](../04-sections/M04-voice-loop/HANDOFF.md)
(the section file stays the source; if it changes, this page is stale).
Milestone text: `docs/POST_V1_PLAN.md` M4 (3 to 6 days). Outcome: hold to
talk in the app, get a spoken answer; the one live TTS call (finish-line
item 10) is proven first. Nothing was run. Every file below was checked
against the repo tree at the base commit; line numbers are given only where
they were read at this base and will drift.

## 1. Files it owns

| File | What it is | Verified at base |
|---|---|---|
| `apps/api/app/services/voice.py` | Service wrapper: `transcribe_voice_note`, `speak_text`, `record_voice_usage` (usage purpose labels `voice_transcribe` and `voice_tts`) | exists |
| `packages/providers/providers/voice.py` | Provider layer: `transcribe_audio`, `ensure_wav`, limits `MAX_AUDIO_BYTES` (10 MiB) and `MAX_TTS_CHARS` (4000) | exists |
| `apps/api/app/chat_api.py` | The two voice routes, registered by `register_chat_media(app)` — see note in section 4, the routes moved out of `main.py` at this base | exists |
| `apps/web/src/voice/` | Web voice UI: `VoiceRecorderButton.tsx`, `TtsPlayButton.tsx`, `voiceApi.ts` (`transcribeAudio`, `synthesizeSpeech`), `TtsPlayButton.test.tsx` | all 4 files exist |
| `apps/android/app/src/main/java/com/a30/executive/MainActivity.kt` (mic-permission code only) | `requestMic` and the `micLauncher` / `pendingMic` permission flow, lines 102-107 and 234-242 at this base | exists |
| Tests (read/listed, not run) | `tests/unit/test_voice.py`, `test_voice_audio_cap.py`, `test_voice_health_isolation_m1.py`, `test_voice_mime_whitespace.py`, `test_voice_timeout_m1.py`, `test_web_chat_voice.py`, `test_web_voice_cancel.py`, `test_web_voice_press.py`, `test_web_voice_timer.py` | all 9 exist |

## 2. Files it must not touch

| File | Why not | Owner |
|---|---|---|
| `apps/android/app/src/main/java/com/a30/executive/WebPolicy.kt`, `apps/android/app/src/main/java/com/a30/executive/oauth/` (`OAuthCustomTabHelper.kt`), `apps/android/app/src/main/java/com/a30/executive/WebHost.kt` | Sign-in and WebView policy | M02 |
| `apps/android/app/src/main/java/com/a30/executive/phonecontrol/` (executor: `SafeCommandExecutor.kt`, `DevicePoller.kt`, `PhoneControlService.kt`, and the rest of the directory) | Phone-control executor | M01 |
| `apps/api/app/services/budget.py` | Budget accounting rules | lead / not M04 |

`WebHost.kt` only forwards the mic permission request to `MainActivity`
(`onPermissionRequest` calls `cb.requestMic`, line 138 at this base); the
permission decision itself is M04's mic code in `MainActivity.kt`, the
WebView policy around it is M02's.

## 3. Data it owns

Usage rows written through `record_voice_usage`
(`apps/api/app/services/voice.py`) into the existing usage tables. No new
tables expected; if M04 needs one, it proposes it in a docs patch first
(section HANDOFF, "Data it owns").

## 4. Shared files: nobody owns them, the lead reviews

M04 touches these only as separate small patches the lead approves, one
change per patch, never bundled with its owned-file work:

| Shared file | M04's use | How to deliver |
|---|---|---|
| `apps/api/app/main.py` | Only the one-line registration `register_chat_media(app)` (line 434 at this base). The voice routes themselves are NOT in this file at this base — they live in `apps/api/app/chat_api.py` (routes registered at lines 28-29, `_voice_slot` semaphore at lines 60-64, `VOICE_MAX_CONCURRENT` default 4). The section HANDOFF still cites `main.py:3646`; that citation is stale at base `94e6466`. | A route change goes as a patch to `chat_api.py`; a registration change, if ever needed, goes as its own one-line patch to `main.py`. |
| `apps/web/src/i18n/translations.ts` | Voice strings only: `voiceRecord`, `voiceStop`, `voiceCancel`, `voiceTranscribing`, `voicePlay`, `voicePause`, `voiceRetry`, `voicePlayLabel`, `voicePauseLabel` (Arabic lines 256-264, English line 1290 at this base). | One small patch, voice keys only, no other strings touched. |
| `openapi.yaml` | The two voice operations: `/api/v1/chat/transcribe` (line 2163) and `/api/v1/chat/tts` (line 2224) at this base. | Patch only those two operations; do not reformat or touch other paths. |
| `apps/web/src/styles/global.css` | Voice styles only: the "Voice chat (multimodal A)" block at lines 1621-1654 at this base (`.voice-mic-btn`, `.voice-play-btn`, `.voice-mic-recording`). | One small patch, that block only. |

Note the corrected paths: the shared files live at
`apps/web/src/i18n/translations.ts` and `apps/web/src/styles/global.css`,
not directly under `apps/web/src/`.

## 5. Env names (names only)

`GEMINI_API_KEY`, `TTS_MODEL`, `TTS_VOICE`, `VOICE_TRANSCRIBE_MODEL`,
`VOICE_MAX_CONCURRENT`, `VOICE_TIMEOUT_SECONDS`. Defaults:
`docs/dev/ENV_VARS_REFERENCE.md`. No values, no keys, no audio content in
any report.

## 6. Overlaps that need a decision before two builders start

1. `MainActivity.kt`: M02 owns its deep-link handling and M04 owns its
   mic-permission code. Same file, different parts. Rule (from
   [README.md](README.md) section 3): each patch changes only its own
   block, and the second patch to land rebases. Not verified: whether the
   two blocks sit close enough to conflict textually.
2. `chat_api.py` vs `main.py`: at this base the voice routes live in
   `chat_api.py`, not `main.py`. Any other milestone that claims a
   `main.py` voice-route edit is working from a stale citation — the
   builder checks the current tree first.

## 7. Rule when a file is not on this page

If a builder needs a file that no section lists, they stop and ask the
lead through the parent. They do not edit it and note it afterwards
([README.md](README.md) section 4).

## Review notes (2026-12-07)

- The same ownership is already covered in substance in
  [README.md](README.md): M04's row in the section 1 table, the `main.py`
  note in section 2, and the `MainActivity.kt` overlap in section 3 item 1.
  This page is the per-milestone expansion of that row; the README stays
  the combined map and the section HANDOFF stays the source.
- Corrections found while verifying at base `94e6466` (all against the
  HANDOFF's citations): the voice routes moved from `main.py` to
  `chat_api.py`; the mic-permission code in `MainActivity.kt` is at lines
  234-242, not 225-233; `translations.ts` is under `apps/web/src/i18n/`
  and `global.css` under `apps/web/src/styles/`.
- Not verified: whether the M02 deep-link block and the M04 mic block in
  `MainActivity.kt` conflict textually; no test was run; no live probe was
  made. The emulator WebView (Chrome 83) Web Speech API support is still
  unverified, per the section HANDOFF.
