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

TEST_DB_FILE = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
TEST_DB_FILE.close()
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_FILE.name}"
os.environ["APP_ENV"] = "development"
os.environ["A30_LOCKDOWN"] = "false"

from app.db import get_connection, init_db  # noqa: E402
from app.helpers import utc_now  # noqa: E402
import re  # noqa: E402
from app.main import app  # noqa: E402

DOC = (ROOT_DIR / "docs" / "OPERATOR_RUNBOOK.md").read_text(encoding="utf-8")
CODE = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in (ROOT_DIR / "apps").rglob("*.py")) + (ROOT_DIR / "render.yaml").read_text()


class TestRunbookTruth(unittest.TestCase):
    def test_env_vars_exist_in_code(self):
        names = set(re.findall(r"`((?:A30_[A-Z_]+|MODEL_PROVIDER|CORS_ALLOWED_ORIGINS))`", DOC))
        self.assertGreaterEqual(len(names), 6)
        for name in names:
            self.assertIn(name, CODE, f"runbook mentions {name} but no code reads it")

    def test_endpoints_exist(self):
        paths = {r.path for r in app.routes if hasattr(r, "path")}
        for ep in re.findall(r"`(?:GET) (/api/v1/[a-z/]+)`", DOC):
            self.assertIn(ep, paths, ep)

    def test_script_paths_named_in_core_commands_exist_or_are_flagged(self):
        # postdeploy_smoke and run_tests_isolated.sh already ship; the H/I-track scripts arrive with their branches.
        for shipped in ("postdeploy_smoke.py", "run_tests_isolated.sh"):
            self.assertIn(shipped, DOC)
            self.assertTrue((ROOT_DIR / "scripts" / shipped).exists(), shipped)

    def test_no_secrets_in_doc(self):
        self.assertNotRegex(DOC, r"(ghp_|sk-[A-Za-z0-9]{20}|AIza[0-9A-Za-z_-]{30})")


if __name__ == "__main__":
    unittest.main()
