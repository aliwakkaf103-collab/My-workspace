"""S08 default 3: lowering a tier bumps users.token_version (old access tokens die at once); a grant or a no-op does not."""
from __future__ import annotations

import json
import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from uuid import uuid4

ROOT_DIR = Path(__file__).resolve().parents[2]
for pkg in ("apps/api", "apps/worker", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    p = str(ROOT_DIR / pkg)
    if p not in sys.path:
        sys.path.insert(0, p)

TEST_DB_FILE = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
TEST_DB_FILE.close()
_TEST_DB_URL = f"sqlite:///{TEST_DB_FILE.name}"

from app.db import db_session, init_db  # noqa: E402
from app.tiers import set_access_tier  # noqa: E402


class TestTierRevokeBumpsVer(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._old = os.environ.get("DATABASE_URL")
        os.environ["DATABASE_URL"] = _TEST_DB_URL
        init_db(_TEST_DB_URL)
        cls.tenant, cls.user, cls.actor = str(uuid4()), str(uuid4()), str(uuid4())
        c = sqlite3.connect(TEST_DB_FILE.name)
        c.execute("INSERT INTO tenants (id, slug, name, status, created_at, updated_at) VALUES (?, 's08t', 'S08T', 'active', 'n', 'n')", (cls.tenant,))
        for uid, em in ((cls.user, "t08@example.test"), (cls.actor, "a08@example.test")):
            c.execute("INSERT INTO users (id,email,display_name,password_hash,created_at,updated_at) VALUES (?,?,?,?,?,?)", (uid, em, "X", "x", "n", "n"))
        c.commit()
        c.close()

    @classmethod
    def tearDownClass(cls) -> None:
        if cls._old is not None:
            os.environ["DATABASE_URL"] = cls._old
        else:
            os.environ.pop("DATABASE_URL", None)
        if os.path.exists(TEST_DB_FILE.name):
            os.remove(TEST_DB_FILE.name)

    def _ver(self):
        c = sqlite3.connect(TEST_DB_FILE.name)
        v = c.execute("SELECT token_version FROM users WHERE id = ?", (self.user,)).fetchone()[0]
        c.close()
        return int(v)

    def _set(self, tier):
        with db_session(tenant_id=self.tenant) as conn:
            return set_access_tier(conn, tenant_id=self.tenant, actor_user_id=self.actor, target_user_id=self.user, new_tier=tier, source="test")

    def test_revoke_bumps_ver_grant_and_noop_do_not(self):
        v0 = self._ver()
        self.assertIsNotNone(self._set("subscriber"))
        self.assertEqual(self._ver(), v0)  # grant keeps sessions
        self.assertIsNone(self._set("subscriber"))
        self.assertEqual(self._ver(), v0)  # no-op
        self.assertIsNotNone(self._set("chat_user"))
        self.assertEqual(self._ver(), v0 + 1)  # revoke kills old tokens
        self.assertIsNone(self._set("chat_user"))
        self.assertEqual(self._ver(), v0 + 1)

    def test_revoke_only_touches_target(self):
        self._set("subscriber")
        c = sqlite3.connect(TEST_DB_FILE.name)
        other = c.execute("SELECT token_version FROM users WHERE id = ?", (self.actor,)).fetchone()[0]
        c.close()
        self._set("chat_user")
        c = sqlite3.connect(TEST_DB_FILE.name)
        after = c.execute("SELECT token_version FROM users WHERE id = ?", (self.actor,)).fetchone()[0]
        c.close()
        self.assertEqual(other, after)


if __name__ == "__main__":
    unittest.main()
