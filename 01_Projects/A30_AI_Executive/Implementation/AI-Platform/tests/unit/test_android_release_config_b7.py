"""Release-build config check for apps/android: HTTPS endpoint, no keys, no cleartext, placeholders only."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
ANDROID = ROOT_DIR / "apps" / "android"
GRADLE = (ANDROID / "app" / "build.gradle.kts").read_text(encoding="utf-8")
MANIFEST = (ANDROID / "app" / "src" / "main" / "AndroidManifest.xml").read_text(encoding="utf-8")
REPO_ROOT = ROOT_DIR.parents[3]


def _block(src: str, name: str) -> str:
    """Return the body of `name { ... }` using brace counting."""
    m = re.search(r"\b%s\s*\{" % re.escape(name), src)
    assert m, name
    i, depth = m.end(), 1
    while depth:
        depth += {"{": 1, "}": -1}.get(src[i], 0)
        i += 1
    return src[m.end():i - 1]


class TestAndroidReleaseConfig(unittest.TestCase):
    def test_release_build_requires_an_https_api_url(self) -> None:
        self.assertIn('startsWith("https://")', GRADLE)
        self.assertIn("GradleException", GRADLE)
        self.assertIn('name.contains("Release"', GRADLE)

    def test_unset_api_url_falls_back_to_an_invalid_placeholder_not_a_real_host(self) -> None:
        self.assertIn("https://api.example.invalid/api/v1/", GRADLE)
        self.assertNotIn("http://", GRADLE.replace("http://schemas", ""))

    def test_endpoints_are_https(self) -> None:
        for url in re.findall(r'https?://[^"\\\s)]+', GRADLE):
            self.assertTrue(url.startswith("https://"), url)
        self.assertIn("https://ai-platform-0f4e.onrender.com/", GRADLE)
        self.assertIn("https://a30-ai-platform-api.onrender.com/api/v1/", GRADLE)

    def test_release_is_minified_and_has_no_hardcoded_signing(self) -> None:
        release = _block(_block(GRADLE, "buildTypes"), "release")
        self.assertIn("isMinifyEnabled = true", release)
        self.assertIn("isShrinkResources = true", release)
        self.assertNotIn("isDebuggable = true", release)
        # v1 ships unsigned (documented in apps/android/README.md). If a signingConfig is added later it
        # may only read from env or gradle properties, never hold a literal password or a keystore path.
        for key in ("storePassword", "keyPassword", "keyAlias", "storeFile"):
            for m in re.finditer(r"%s\s*=\s*(.+)" % key, GRADLE):
                self.assertRegex(m.group(1), r"getenv|gradleProperty|providers\.", f"{key} must not be a literal")

    def test_no_keystores_or_signing_secrets_are_committed(self) -> None:
        bad = []
        for pat in ("*.jks", "*.keystore", "*.p12", "*.pfx", "keystore.properties", "key.properties", "*.pem", "local.properties"):
            bad += [str(p.relative_to(ROOT_DIR)) for p in ANDROID.rglob(pat) if "build" not in p.parts]
        self.assertEqual(bad, [])
        self.assertNotRegex(GRADLE, r'(?i)(password|secret|token)\s*=\s*"[^"\s]{4,}"')

    def test_cleartext_is_off_in_release_and_only_loopback_in_debug(self) -> None:
        base = (ANDROID / "app/src/main/res/xml/network_security_config.xml").read_text(encoding="utf-8")
        self.assertIn('cleartextTrafficPermitted="false"', base)
        self.assertNotIn('cleartextTrafficPermitted="true"', base)
        debug = (ANDROID / "app/src/debug/res/xml/network_security_config.xml").read_text(encoding="utf-8")
        hosts = set(re.findall(r"<domain[^>]*>([^<]+)</domain>", debug))
        self.assertEqual(hosts, {"10.0.2.2", "localhost", "127.0.0.1"})
        self.assertIn('android:networkSecurityConfig="@xml/network_security_config"', MANIFEST)
        self.assertNotIn("usesCleartextTraffic", MANIFEST)

    def test_manifest_is_not_debuggable_and_blocks_backup(self) -> None:
        self.assertNotIn('android:debuggable="true"', MANIFEST)
        self.assertIn('android:allowBackup="false"', MANIFEST)

    def test_ci_release_build_passes_an_https_url(self) -> None:
        wf = REPO_ROOT / ".github" / "workflows" / "a30-source-validation.yml"
        if not wf.exists():
            self.skipTest("workflows not in this checkout")
        text = wf.read_text(encoding="utf-8")
        self.assertRegex(text, r"A30_API_BASE_URL=https://\S+ gradle .*assembleRelease")

    def test_release_proguard_file_exists(self) -> None:
        self.assertTrue((ANDROID / "app" / "proguard-rules.pro").exists())
        self.assertIn("proguard-rules.pro", GRADLE)

    def test_gradle_wrapper_pins_the_ci_version_with_a_checksum(self) -> None:
        props = (ANDROID / "gradle/wrapper/gradle-wrapper.properties").read_text(encoding="utf-8")
        self.assertIn("gradle-8.9-bin.zip", props)
        self.assertRegex(props, r"distributionSha256Sum=[0-9a-f]{64}")
        self.assertIn("distributionUrl=https\\://", props)


if __name__ == "__main__":
    unittest.main()
