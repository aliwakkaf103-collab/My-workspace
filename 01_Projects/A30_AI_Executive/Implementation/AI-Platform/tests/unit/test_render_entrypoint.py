from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT_DIR = Path(__file__).resolve().parents[2]
api_path = str(ROOT_DIR / "apps/api")
if api_path not in sys.path:
    sys.path.insert(0, api_path)

from render_entrypoint import _resolve_database_config  # noqa: E402
from infra.backup import migrate_render_to_neon  # noqa: E402
from infra.backup.migrate_render_to_neon import _assert_source_and_target_are_distinct  # noqa: E402


class TestRenderEntrypointMigrationCutover(unittest.TestCase):
    def test_verified_neon_runtime_does_not_require_render_source_fields(self) -> None:
        neon_url = "postgresql://migration:secret@ep-example.neon.tech:5432/a30_ai_platform_migrated?sslmode=require"
        source, migration_url, host, port, database, password, neon_mode = _resolve_database_config(
            {
                "A30_NEON_MIGRATION_URL": neon_url,
                "POSTGRES_APP_PASSWORD": "runtime-password-that-is-long-enough",
            }
        )
        self.assertEqual(source, "")
        self.assertEqual(migration_url, neon_url)
        self.assertEqual(host, "ep-example.neon.tech")
        self.assertEqual(port, "5432")
        self.assertEqual(database, "a30_ai_platform_migrated")
        self.assertEqual(password, "runtime-password-that-is-long-enough")
        self.assertTrue(neon_mode)

    def test_completed_migration_marker_allows_missing_source_and_syncs_runtime_password(self) -> None:
        target_url = "postgresql://migration:secret@ep-example.neon.tech:5432/a30_ai_platform_migrated?sslmode=require"
        with (
            patch.object(migrate_render_to_neon, "_migration_completed", return_value=True),
            patch.object(migrate_render_to_neon, "_ensure_runtime_role") as ensure_role,
        ):
            migrate_render_to_neon.migrate_render_to_neon(
                "",
                target_url,
                "runtime-password-that-is-long-enough",
            )
        ensure_role.assert_called_once_with(target_url, "runtime-password-that-is-long-enough")

    def test_migration_refuses_source_and_target_on_same_database(self) -> None:
        source_url = "postgresql://render:source-secret@DB.EXAMPLE:5432/a30_ai_platform_db?sslmode=require"
        target_url = "postgres://neon:target-secret@db.example/a30_ai_platform_db?sslmode=verify-full"
        with self.assertRaisesRegex(RuntimeError, "same PostgreSQL database"):
            _assert_source_and_target_are_distinct(source_url, target_url)

    def test_migration_allows_distinct_database_on_same_postgres_host(self) -> None:
        source_url = "postgresql://render:source-secret@db.example:5432/a30_ai_platform_db"
        target_url = "postgresql://neon:target-secret@db.example:5432/a30_ai_platform_migrated?sslmode=require"
        _assert_source_and_target_are_distinct(source_url, target_url)

    def test_uncompleted_migration_still_requires_the_render_source(self) -> None:
        target_url = "postgresql://migration:secret@ep-example.neon.tech:5432/a30_ai_platform_migrated?sslmode=require"
        with (
            patch.object(migrate_render_to_neon, "_migration_completed", return_value=False),
            patch.object(migrate_render_to_neon, "_ensure_runtime_role") as ensure_role,
            self.assertRaisesRegex(RuntimeError, "Render source database URL is missing"),
        ):
            migrate_render_to_neon.migrate_render_to_neon(
                "",
                target_url,
                "runtime-password-that-is-long-enough",
            )
        ensure_role.assert_not_called()


if __name__ == "__main__":
    unittest.main()
