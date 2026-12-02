from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
for pkg in ("apps/api", "apps/worker", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    p = str(ROOT_DIR / pkg)
    if p not in sys.path:
        sys.path.insert(0, p)
import importlib.util  # noqa: E402
import tempfile as _tf  # noqa: E402

spec = importlib.util.spec_from_file_location("check_env_drift", ROOT_DIR / "scripts" / "check_env_drift.py")
drift = importlib.util.module_from_spec(spec)
spec.loader.exec_module(drift)


class TestEnvDrift(unittest.TestCase):
    def test_compare(self):
        out = drift.compare({"A", "B", "PORT"}, {"B", "C"})
        self.assertEqual(out, {"declared_but_unread": ["C"], "read_but_undeclared": ["A"]})

    def test_scan_and_yaml_parse_on_temp_tree(self):
        with _tf.TemporaryDirectory() as d:
            root = Path(d)
            (root / "apps").mkdir()
            (root / "apps" / "m.py").write_text('import os\nx = os.getenv("FOO_ONE")\ny = os.environ["FOO_TWO"]\nz = os.environ.get("FOO_THREE", "d")\n')
            (root / "render.yaml").write_text("services:\n  - type: web\n    envVars:\n      - key: FOO_ONE\n        value: a\n      - key: STALE_KEY\n        value: b\n")
            self.assertEqual(drift.vars_read_by_code(root), {"FOO_ONE", "FOO_TWO", "FOO_THREE"})
            self.assertEqual(drift.vars_declared_in_render(root), {"FOO_ONE", "STALE_KEY"})

    def test_real_repo_render_yaml_has_no_unread_keys(self):
        result = drift.compare(drift.vars_read_by_code(), drift.vars_declared_in_render())
        self.assertEqual(result["declared_but_unread"], [], "render.yaml declares keys that no code reads")


if __name__ == "__main__":
    unittest.main()
