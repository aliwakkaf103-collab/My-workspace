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
import importlib.util  # noqa: E402


def load_script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT_DIR / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod
from datetime import datetime, timezone  # noqa: E402

mod = load_script("token_rotation_audit")
NOW = datetime(2026, 6, 1, tzinfo=timezone.utc)


class TestAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db(os.environ["DATABASE_URL"])
        cls.conn = get_connection()
        cls.conn.execute("PRAGMA foreign_keys = OFF")
        t = "t1"
        r = "INSERT INTO refresh_tokens (id, tenant_id, user_id, token_hash, family_id, expires_at, revoked_at, created_at) VALUES (?, ?, 'u', ?, 'f', ?, ?, '2026-01-01T00:00:00Z')"
        cls.conn.execute(r, ("rt-expired", t, "h1", "2026-05-01T00:00:00Z", None))
        cls.conn.execute(r, ("rt-live", t, "h2", "2026-07-01T00:00:00Z", None))
        cls.conn.execute(r, ("rt-revoked", t, "h3", "2026-05-01T00:00:00Z", "2026-05-02T00:00:00Z"))
        o = "INSERT INTO oauth_tokens (id, tenant_id, user_id, connection_id, provider, access_token_enc, rotated_at, revoked_at, created_at) VALUES (?, ?, 'u', 'c', 'google', 'ENC', ?, ?, ?)"
        cls.conn.execute(o, ("ot-old", t, None, None, "2026-01-01T00:00:00Z"))
        cls.conn.execute(o, ("ot-rotated", t, "2026-05-20T00:00:00Z", None, "2026-01-01T00:00:00Z"))
        cls.conn.execute(o, ("ot-revoked", t, None, "2026-02-01T00:00:00Z", "2025-01-01T00:00:00Z"))
        cls.conn.execute(
            "INSERT INTO tool_connections (id, tenant_id, provider, name, credential_ref, status, last_rotated_at, created_at, updated_at) VALUES ('tc-old', ?, 'p', 'n', 'ref', 'active', NULL, '2025-01-01T00:00:00Z', '2025-01-01T00:00:00Z')", (t,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        os.path.exists(TEST_DB_FILE.name) and os.remove(TEST_DB_FILE.name)

    def test_findings(self):
        out = mod.audit(self.conn, now=NOW)
        self.assertEqual(out["ids"]["refresh_expired_not_revoked"], ["rt-expired"])
        self.assertEqual(out["ids"]["oauth_never_rotated_old"], ["ot-old"])
        self.assertEqual(out["ids"]["connections_not_rotated_old"], ["tc-old"])
        self.assertFalse(out["clean"])

    def test_no_secret_material_in_report(self):
        text = str(mod.audit(self.conn, now=NOW))
        self.assertNotIn("ENC", text.replace("ENCOUNTER", ""))
        for h in ("h1", "h2"):
            self.assertNotIn(f"'{h}'", text)

    def test_clean_when_thresholds_wide(self):
        out = mod.audit(self.conn, now=datetime(2025, 1, 2, tzinfo=timezone.utc), oauth_max_age_days=9999, connection_max_age_days=9999)
        self.assertEqual(out["ids"]["oauth_never_rotated_old"], [])


if __name__ == "__main__":
    unittest.main()
