from __future__ import annotations

import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
ANDROID_DIR = ROOT_DIR / "apps" / "android"


class TestAndroidP6Structure(unittest.TestCase):
    def test_01_manifest_permissions_and_foreground_service(self) -> None:
        manifest_path = ANDROID_DIR / "app" / "src" / "main" / "AndroidManifest.xml"
        self.assertTrue(manifest_path.exists())
        txt = manifest_path.read_text(encoding="utf-8")
        ET.fromstring(txt)

        # Official permissions only; no covert camera/mic/root/install-packages
        self.assertNotIn("android.permission.CAMERA", txt)
        # RECORD_AUDIO is declared on purpose: the web voice input (voiceApi.ts, MediaRecorder)
        # runs in the WebView, and MainActivity asks the user at runtime before WebHost
        # grants the page's mic request. No background or covert recording service exists.
        self.assertIn("android.permission.RECORD_AUDIO", txt)
        self.assertNotIn("RECORD_AUDIO_BACKGROUND", txt)
        self.assertNotIn("REQUEST_INSTALL_PACKAGES", txt)
        self.assertIn("FOREGROUND_SERVICE_DATA_SYNC", txt)
        self.assertIn('android:foregroundServiceType="dataSync"', txt)
        self.assertIn('android:allowBackup="false"', txt)

    def test_02_network_security_enforces_https_by_default(self) -> None:
        net_cfg = (ANDROID_DIR / "app" / "src" / "main" / "res" / "xml" / "network_security_config.xml").read_text(encoding="utf-8")
        ET.fromstring(net_cfg)
        self.assertIn('cleartextTrafficPermitted="false"', net_cfg)

    def test_03_shizuku_is_optional_and_api_routes_match_openapi(self) -> None:
        shizuku_src = (ANDROID_DIR / "app" / "src" / "main" / "java" / "com" / "a30" / "executive" / "shizuku" / "ShizukuAdapter.kt").read_text(encoding="utf-8")
        self.assertIn("DISABLED_BY_USER", shizuku_src)
        self.assertIn("if (!userOptedIn) return", shizuku_src)

        api_src = (ANDROID_DIR / "app" / "src" / "main" / "java" / "com" / "a30" / "executive" / "data" / "remote" / "A30ApiService.kt").read_text(encoding="utf-8")
        openapi_text = (ROOT_DIR / "openapi.yaml").read_text(encoding="utf-8")
        routes = re.findall(r'@(?:GET|POST|PUT|PATCH|DELETE)\("([^"]+)"\)', api_src)
        self.assertGreaterEqual(len(routes), 20)
        for r in routes:
            pat = re.escape(f"/api/v1/{r}").replace(r"\{id\}", r"\{[^}]+\}")
            self.assertRegex(openapi_text, pat, f"Android route /api/v1/{r} missing from openapi.yaml")


if __name__ == "__main__":
    unittest.main()
