# Stubs M04: voice loop

Source: `04-sections/M04-voice-loop/HANDOFF.md`.

## Existing tests to keep green
Under `tests/unit/`: `test_voice.py`, `test_voice_audio_cap.py`, `test_voice_health_isolation_m1.py`, `test_voice_mime_whitespace.py`, `test_voice_timeout_m1.py`, `test_web_chat_voice.py`, `test_web_voice_cancel.py`, `test_web_voice_press.py`, `test_web_voice_timer.py`. Plus JVM `gradle testDebugUnitTest`.

## New test stubs
| Name | Asserts | Fakes |
|---|---|---|
| `test_tts_quota_error_maps_to_clear_message` (extend `test_voice.py`) | A quota error from the TTS provider returns the documented error code and a user-readable message, not a 500. | Fake provider raising a quota error. |
| `test_transcribe_busy_error_message` | A busy provider gives a retryable error with a message. | Fake provider. |
| `test_voice_report_has_no_key_or_audio` | The probe report helper (if built) contains status and model name only. | None. |
| `test_web_voice_error_is_visible` (style of `test_web_voice_cancel.py`) | The web component shows an error message for busy and quota, never a silent failure. | Source test on the component text, same style as the existing `test_web_voice_*` files. |
| `test_web_voice_new_timer_rule` | Any new limit or timer rule is asserted before the component changes. | Source test. |

## Fakes and injection points
Fake TTS and transcribe providers, no real key, no audio fixtures with personal speech.

## Not stubbable
One live `chat/tts` and one live `chat/transcribe` call with the real key (status and model name recorded, no key or audio in the report), hold-to-talk on emulator or device, and the Arabic phrase list per device. Web Speech API in the emulator's Chrome 83 WebView is unverified; label it untested until checked.

## Not verified
The assertions in the existing voice tests were not re-read for this page.
