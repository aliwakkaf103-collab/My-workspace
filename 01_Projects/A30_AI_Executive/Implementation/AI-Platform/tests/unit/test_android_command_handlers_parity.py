"""The Kotlin handler test and the Android app must cover exactly the kinds the server allowlist knows."""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
for _pkg in ("apps/api", "apps/worker", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    sys.path.insert(0, str(ROOT_DIR / _pkg))

PC = ROOT_DIR / "apps/android/app/src/main/java/com/a30/executive/phonecontrol"
KT_TEST = ROOT_DIR / "apps/android/app/src/test/java/com/a30/executive/phonecontrol/CommandHandlersAllKindsTest.kt"


def _kotlin_list(src: str, name: str) -> list[str]:
    m = re.search(r"private val %s = listOf\((.*?)\n    \)" % name, src, re.S)
    assert m, name
    return re.findall(r'"([^"]+)"', m.group(1))


class TestAndroidCommandHandlersParity(unittest.TestCase):
    def test_kotlin_test_lists_match_server_allowlist_and_models(self) -> None:
        from app.device_command_policy import COMMAND_ALLOWLIST

        src = KT_TEST.read_text(encoding="utf-8")
        server_kinds = _kotlin_list(src, "serverKinds")
        executed = _kotlin_list(src, "executedKinds")
        self.assertEqual(len(server_kinds), 22)
        self.assertEqual(sorted(server_kinds), sorted(COMMAND_ALLOWLIST), "Kotlin serverKinds drifted from COMMAND_ALLOWLIST")

        models = (PC / "Models.kt").read_text(encoding="utf-8")
        consts = dict(re.findall(r'const val (\w+) = "([^"]+)"', models))
        supported = re.search(r"SUPPORTED: Set<String> = setOf\(([^)]*)\)", models).group(1)
        supported_kinds = [consts[n.strip()] for n in supported.split(",")]
        self.assertEqual(sorted(executed), sorted(supported_kinds), "executedKinds drifted from DeviceKinds.SUPPORTED")
        self.assertTrue(set(executed) <= set(COMMAND_ALLOWLIST))
        ui_const = re.search(r"UI_KINDS: Set<String> = setOf\(([^)]*)\)", models).group(1)
        ui_kinds = [consts[n.strip()] for n in ui_const.split(",")]
        self.assertEqual(sorted(ui_kinds), sorted(k for k in COMMAND_ALLOWLIST if k.startswith("device.ui_")))

    def test_executed_kinds_are_the_safe_low_risk_ones(self) -> None:
        from app.device_command_policy import COMMAND_ALLOWLIST, command_requires_approval

        src = KT_TEST.read_text(encoding="utf-8")
        for kind in _kotlin_list(src, "executedKinds"):
            self.assertEqual(COMMAND_ALLOWLIST[kind]["risk"], "low", kind)
            self.assertFalse(command_requires_approval(kind), kind)
        for kind in COMMAND_ALLOWLIST:
            if kind.startswith(("messages.", "calls.", "payments.", "device.ui_")):
                self.assertNotIn(kind, _kotlin_list(src, "executedKinds"))

    def test_every_supported_kind_has_a_branch_in_the_executor(self) -> None:
        ex = (PC / "SafeCommandExecutor.kt").read_text(encoding="utf-8")
        for name in ("OPEN_APP", "NOTIFY", "TORCH", "VIBRATE", "CLIPBOARD_SET", "OPEN_URL", "RING"):
            self.assertIn(f"DeviceKinds.{name} ->", ex)
        for name in ("UI_READ", "UI_TAP", "UI_TYPE", "UI_KEY", "UI_SCROLL"):
            self.assertIn(f"DeviceKinds.{name} ->", ex)


if __name__ == "__main__":
    unittest.main()
