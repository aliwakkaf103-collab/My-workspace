import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
for pkg in ("packages/providers", "packages/domain", "packages/policies"):
    sys.path.insert(0, str(ROOT / pkg))

import httpx  # noqa: E402
from providers import voice  # noqa: E402


class VoiceTimeoutTest(unittest.TestCase):
    def test_provider_timeout_becomes_bounded_voice_unavailable(self):
        with mock.patch.object(voice, "_post_with_retry", side_effect=httpx.ReadTimeout("slow")) as post:
            with self.assertRaises(voice.VoiceUnavailable):
                voice.synthesize_speech(api_key="k", text="hello")
        kw = post.call_args.kwargs
        self.assertLessEqual(kw["timeout_seconds"], 30)
        self.assertLessEqual(kw["max_retries"], 1)

    def test_transcribe_failure_is_voice_unavailable(self):
        with mock.patch.object(voice, "_post_with_retry", side_effect=RuntimeError("boom")):
            with self.assertRaises(voice.VoiceUnavailable):
                voice.transcribe_audio(api_key="k", audio_bytes=b"abc", mime_type="audio/webm")


if __name__ == "__main__":
    unittest.main()
