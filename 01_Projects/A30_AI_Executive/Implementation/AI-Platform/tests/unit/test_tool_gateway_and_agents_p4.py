from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

ROOT_DIR = Path(__file__).resolve().parents[2]
for pkg in ("apps/api", "apps/worker", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    p = str(ROOT_DIR / pkg)
    if p not in sys.path:
        sys.path.insert(0, p)

TEST_DB_FILE = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
TEST_DB_FILE.close()
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_FILE.name}"
os.environ["APP_ENV"] = "development"

from fastapi.testclient import TestClient  # noqa: E402
from app.db import db_session, init_db  # noqa: E402
from app.main import app  # noqa: E402
from domain import AutonomyLevel  # noqa: E402
from providers.tool_gateway import ProductionToolGateway  # noqa: E402
from worker.main import _document_reader_tool, _knowledge_search_tool  # noqa: E402
from worker.agents import AGENT_CATALOG, execute_agent_handoff  # noqa: E402


class TestToolGatewayAndAgentsP4(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        init_db(os.environ["DATABASE_URL"])
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls) -> None:
        if os.path.exists(TEST_DB_FILE.name):
            os.remove(TEST_DB_FILE.name)

    def test_01_tool_gateway_schema_allowlist_and_shell_ban(self) -> None:
        gw = ProductionToolGateway()

        # Forbidden/unregistered shell tool
        r_shell = gw.execute("shell", {"cmd": "ls"}, tenant_id="t1", allowed_tools={"shell", "calculator"})
        self.assertFalse(r_shell.ok)

        # Schema validation failure (missing expression, unexpected key)
        r_bad = gw.execute("calculator", {"bad_key": 1}, tenant_id="t1", allowed_tools={"calculator"})
        self.assertFalse(r_bad.ok)

        # Safe arithmetic works; code injection rejected
        r_ok = gw.execute("calculator", {"expression": "2 + 3 * 4"}, tenant_id="t1", allowed_tools={"calculator"})
        self.assertTrue(r_ok.ok)
        self.assertEqual(r_ok.output["result"], 14.0)

        r_inj = gw.execute("calculator", {"expression": "__import__('os').system('id')"}, tenant_id="t1", allowed_tools={"calculator"})
        self.assertFalse(r_inj.ok)

        # Secret guard blocks API key in tool payload
        r_sec = gw.execute("knowledge_search", {"query": "sk-1234567890abcdefghijklmnop"}, tenant_id="t1", allowed_tools={"knowledge_search"})
        self.assertFalse(r_sec.ok)

    def test_02_side_effect_tool_requires_explicit_approval(self) -> None:
        gw = ProductionToolGateway()
        no_app = gw.execute(
            "external_notify",
            {"recipient": "user@example.com", "message": "hello"},
            tenant_id="t1",
            allowed_tools={"external_notify"},
            autonomy_level=AutonomyLevel.L4_DELEGATED,
            approval_valid=False,
        )
        self.assertFalse(no_app.ok)
        self.assertTrue(no_app.requires_approval)

        with_app = gw.execute(
            "external_notify",
            {"recipient": "user@example.com", "message": "hello"},
            tenant_id="t1",
            allowed_tools={"external_notify"},
            autonomy_level=AutonomyLevel.L4_DELEGATED,
            approval_valid=True,
        )
        self.assertTrue(with_app.ok)

    def test_03_all_7_specialized_agents_and_handoff_loop_prevention(self) -> None:
        expected = {"research", "coding", "data_analysis", "communication", "knowledge", "security_audit", "planning_coordination"}
        self.assertEqual(set(AGENT_CATALOG.keys()), expected)

        next_agent = execute_agent_handoff(from_agent="coding", to_agent="security_audit", visited_agents={"coding"})
        self.assertEqual(next_agent.agent_key, "security_audit")

        with self.assertRaises(RuntimeError):
            execute_agent_handoff(from_agent="security_audit", to_agent="coding", visited_agents={"coding", "security_audit"})


    def test_05_knowledge_search_fails_closed_without_project_handler(self) -> None:
        gw = ProductionToolGateway()
        result = gw.execute(
            "knowledge_search",
            {"query": "project knowledge"},
            tenant_id="tenant-1",
            allowed_tools={"knowledge_search"},
        )
        self.assertFalse(result.ok)
        self.assertIn("not configured", result.error or "")

        document_result = gw.execute(
            "document_reader",
            {"document_ref": "doc-1"},
            tenant_id="tenant-1",
            allowed_tools={"document_reader"},
        )
        self.assertFalse(document_result.ok)
        self.assertIn("not configured", document_result.error or "")

    def test_06a_knowledge_search_fails_closed_without_task_owner_scope(self) -> None:
        with self.assertRaisesRegex(ValueError, "task owner"):
            _knowledge_search_tool(
                {"query": "private memory"},
                {"db_connection": object(), "tenant_id": "tenant-1", "project_id": "project-1"},
            )

    def test_06_knowledge_search_is_project_scoped_without_embedding_api(self) -> None:
        now = "2026-12-01T00:00:00Z"
        with db_session() as conn:
            tenant = conn.execute("SELECT id FROM tenants WHERE slug = 'default'").fetchone()
            owner = conn.execute("SELECT id FROM users WHERE email = 'owner@ai-platform.local'").fetchone()
            project = conn.execute("SELECT id FROM projects WHERE tenant_id = ? LIMIT 1", (tenant["id"],)).fetchone()
            other_project_id = str(uuid4())
            conn.execute(
                """
                INSERT INTO projects (id, tenant_id, owner_id, key, name, description, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, 'active', ?, ?)
                """,
                (other_project_id, tenant["id"], owner["id"], f"scope-{other_project_id[:8]}", "Other project", "", now, now),
            )

            expected_document_id = str(uuid4())
            hidden_document_id = str(uuid4())
            for document_id, project_id, filename, content in (
                (expected_document_id, project["id"], "selected.md", "A30 project-scope needle in selected workspace"),
                (hidden_document_id, other_project_id, "other.md", "A30 project-scope needle in another workspace"),
            ):
                conn.execute(
                    """
                    INSERT INTO documents
                        (id, tenant_id, project_id, owner_id, filename, storage_key, mime_type, size_bytes, checksum,
                         status, progress_pct, page_count, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, 'text/markdown', ?, ?, 'indexed', 100, 1, ?, ?)
                    """,
                    (document_id, tenant["id"], project_id, owner["id"], filename, f"test/{document_id}", len(content), f"sha-{document_id}", now, now),
                )
                conn.execute(
                    """
                    INSERT INTO document_chunks
                        (id, tenant_id, document_id, chunk_index, content, page_number, section_title, created_at)
                    VALUES (?, ?, ?, 0, ?, 1, 'Test section', ?)
                    """,
                    (str(uuid4()), tenant["id"], document_id, content, now),
                )

            memory_id = str(uuid4())
            conn.execute(
                """
                INSERT INTO memory_items
                    (id, tenant_id, project_id, subject, memory_type, status, content, source, created_at, updated_at)
                VALUES (?, ?, ?, 'A30 project-scope memory', 'semantic', 'active',
                        'A30 project-scope needle memory content', 'test fixture', ?, ?)
                """,
                (memory_id, tenant["id"], project["id"], now, now),
            )

            private_memory_id = str(uuid4())
            other_user_id = str(uuid4())
            conn.execute(
                """
                INSERT INTO memory_items
                    (id, tenant_id, project_id, owner_user_id, subject, memory_type, status, content, source, created_at, updated_at)
                VALUES (?, ?, ?, ?, 'Private project memory', 'semantic', 'active',
                        'A30 project-scope needle private memory content', 'test fixture', ?, ?)
                """,
                (private_memory_id, tenant["id"], project["id"], other_user_id, now, now),
            )

            restricted_memory_id = str(uuid4())
            conn.execute(
                """
                INSERT INTO memory_items
                    (id, tenant_id, project_id, owner_user_id, subject, memory_type, status, content, sensitivity, source, created_at, updated_at)
                VALUES (?, ?, ?, ?, 'Restricted project memory', 'semantic', 'active',
                        'A30 project-scope needle restricted memory content', 'restricted', 'test fixture', ?, ?)
                """,
                (restricted_memory_id, tenant["id"], project["id"], owner["id"], now, now),
            )

            gateway = ProductionToolGateway(knowledge_search_handler=_knowledge_search_tool)
            with patch("app.services.knowledge.get_embedding_provider", side_effect=AssertionError("embedding provider must not be called")):
                result = gateway.execute(
                    "knowledge_search",
                    {"query": "project-scope needle"},
                    tenant_id=str(tenant["id"]),
                    allowed_tools={"knowledge_search"},
                    context={
                        "db_connection": conn,
                        "tenant_id": str(tenant["id"]),
                        "project_id": str(project["id"]),
                        "memory_owner_user_id": str(owner["id"]),
                    },
                )

        self.assertTrue(result.ok, result.error)
        self.assertEqual(result.output["retrieval_mode"], "project_scoped_keyword")
        matches = result.output["matches"]
        self.assertTrue(any(item.get("document_id") == expected_document_id for item in matches))
        self.assertFalse(any(item.get("document_id") == hidden_document_id for item in matches))
        self.assertTrue(all(item.get("untrusted_content") is True for item in matches))
        memory_matches = [item for item in matches if item.get("source_type") == "memory"]
        self.assertTrue(any(item.get("id") == memory_id for item in memory_matches))
        self.assertFalse(any(item.get("id") == private_memory_id for item in memory_matches))
        self.assertFalse(any(item.get("id") == restricted_memory_id for item in memory_matches))
        self.assertTrue(all(item.get("untrusted_content") is True for item in memory_matches))


    def test_07_document_reader_returns_only_project_authorized_chunks(self) -> None:
        now = "2026-12-01T00:00:00Z"
        with db_session() as conn:
            tenant = conn.execute("SELECT id FROM tenants WHERE slug = 'default'").fetchone()
            owner = conn.execute("SELECT id FROM users WHERE email = 'owner@ai-platform.local'").fetchone()
            project = conn.execute("SELECT id FROM projects WHERE tenant_id = ? LIMIT 1", (tenant["id"],)).fetchone()
            other_project_id = str(uuid4())
            conn.execute(
                """
                INSERT INTO projects (id, tenant_id, owner_id, key, name, description, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, 'active', ?, ?)
                """,
                (other_project_id, tenant["id"], owner["id"], f"reader-{other_project_id[:8]}", "Reader isolation project", "", now, now),
            )

            expected_document_id = str(uuid4())
            hidden_document_id = str(uuid4())
            for document_id, project_id, filename, content in (
                (expected_document_id, project["id"], "authorized.md", "Authorized excerpt for this project"),
                (hidden_document_id, other_project_id, "other-project.md", "This excerpt belongs to another project"),
            ):
                conn.execute(
                    """
                    INSERT INTO documents
                        (id, tenant_id, project_id, owner_id, filename, storage_key, mime_type, size_bytes, checksum,
                         status, progress_pct, page_count, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, 'text/markdown', ?, ?, 'indexed', 100, 1, ?, ?)
                    """,
                    (document_id, tenant["id"], project_id, owner["id"], filename, f"reader/{document_id}", len(content), f"sha-{document_id}", now, now),
                )
                conn.execute(
                    """
                    INSERT INTO document_chunks
                        (id, tenant_id, document_id, chunk_index, content, page_number, section_title, created_at)
                    VALUES (?, ?, ?, 0, ?, 1, 'Authorized section', ?)
                    """,
                    (str(uuid4()), tenant["id"], document_id, content, now),
                )

            gateway = ProductionToolGateway(document_reader_handler=_document_reader_tool)
            context = {
                "db_connection": conn,
                "tenant_id": str(tenant["id"]),
                "project_id": str(project["id"]),
            }
            authorized = gateway.execute(
                "document_reader",
                {"document_ref": expected_document_id},
                tenant_id=str(tenant["id"]),
                allowed_tools={"document_reader"},
                context=context,
            )
            cross_project = gateway.execute(
                "document_reader",
                {"document_ref": hidden_document_id},
                tenant_id=str(tenant["id"]),
                allowed_tools={"document_reader"},
                context=context,
            )

        self.assertTrue(authorized.ok, authorized.error)
        self.assertEqual(authorized.output["document_id"], expected_document_id)
        self.assertEqual(authorized.output["chunks"][0]["content"], "Authorized excerpt for this project")
        self.assertTrue(authorized.output["untrusted_content"])
        self.assertFalse(cross_project.ok)
        self.assertIn("current tenant/project", cross_project.error or "")

    def test_04_tools_and_agents_catalog_api(self) -> None:
        res = self.client.post("/api/v1/auth/session", json={"email": "owner@ai-platform.local", "password": "Admin123!"})
        hdrs = {"Authorization": f"Bearer {res.json()['data']['access_token']}"}
        self.assertGreaterEqual(len(self.client.get("/api/v1/tools", headers=hdrs).json()["data"]["items"]), 4)
        self.assertEqual(len(self.client.get("/api/v1/agents/catalog", headers=hdrs).json()["data"]["items"]), 7)


if __name__ == "__main__":
    unittest.main()
