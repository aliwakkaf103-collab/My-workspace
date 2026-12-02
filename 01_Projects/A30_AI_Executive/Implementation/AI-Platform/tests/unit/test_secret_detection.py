from __future__ import annotations

import unittest

from policies import contains_secret


class TestSecretDetection(unittest.TestCase):
    def test_common_credential_formats_are_detected(self) -> None:
        samples = [
            "sk-proj-" + "A" * 32,
            "ghp_" + "A" * 32,
            "github_pat_" + "A" * 32,
            "gho_" + "A" * 32,
            "xoxb-" + "A" * 24,
            "AKIA" + "A" * 16,
            "AIza" + "A" * 35,
            "Authorization: Bearer " + "A" * 24,
            "-----BEGIN OPENSSH PRIVATE KEY-----",
            "password=not-a-real-secret",
            "api_key: not-a-real-secret",
        ]
        for sample in samples:
            with self.subTest(sample=sample[:18]):
                self.assertTrue(contains_secret(sample))

    def test_benign_security_discussion_is_not_flagged(self) -> None:
        self.assertFalse(contains_secret("Use a password manager and rotate API keys regularly."))
        self.assertFalse(contains_secret("The authorization bearer workflow is described in the design."))


if __name__ == "__main__":
    unittest.main()
