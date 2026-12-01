from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from uuid import uuid4

ROOT_DIR = Path(__file__).resolve().parents[2]
for pkg in ("apps/api", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    p = str(ROOT_DIR / pkg)
    if p not in sys.path:
        sys.path.insert(0, p)

TEST_PG_URL = os.getenv("TEST_POSTGRES_URL")


@unittest.skipUnless(TEST_PG_URL, "TEST_POSTGRES_URL not set; skipping live PostgreSQL RLS integration test")
class TestPostgresRLSIsolation(unittest.TestCase):
    def test_ai_app_user_and_force_rls_block_cross_tenant_reads_and_writes(self) -> None:
        import psycopg
        from psycopg.rows import dict_row
        from app.db import db_session

        t1 = str(uuid4())
        t2 = str(uuid4())
        u1 = str(uuid4())
        u2 = str(uuid4())
        p1 = str(uuid4())

        with psycopg.connect(TEST_PG_URL, row_factory=dict_row) as admin_conn:
            role_row = admin_conn.execute(
                "SELECT rolsuper, rolbypassrls FROM pg_roles WHERE rolname = 'ai_app_user'"
            ).fetchone()
            self.assertIsNotNone(role_row)
            self.assertFalse(role_row["rolsuper"])
            self.assertFalse(role_row["rolbypassrls"])

            admin_conn.execute(
                "INSERT INTO tenants (id, slug, name) VALUES (%s, %s, %s), (%s, %s, %s)",
                (t1, f"t1-{t1[:8]}", "Tenant 1", t2, f"t2-{t2[:8]}", "Tenant 2"),
            )
            admin_conn.execute(
                "INSERT INTO users (id, email, display_name, password_hash) VALUES (%s, %s, %s, %s), (%s, %s, %s, %s)",
                (u1, f"u-{u1[:8]}@test.local", "Test User", "hash",
                 u2, f"u-{u2[:8]}@test.local", "Other User", "hash"),
            )
            admin_conn.execute(
                "INSERT INTO tenant_memberships (id, tenant_id, user_id, role, status, created_at) VALUES (%s, %s, %s, 'owner', 'active', now()), (%s, %s, %s, 'owner', 'active', now())",
                (str(uuid4()), t1, u1, str(uuid4()), t2, u2),
            )
            admin_conn.commit()

        # Before tenant selection, an authenticated user can discover only their own memberships.
        with db_session(TEST_PG_URL) as conn:
            conn.set_user_context(u1)
            visible_memberships = conn.execute("SELECT tenant_id, user_id FROM tenant_memberships").fetchall()
            self.assertEqual([(str(row["tenant_id"]), str(row["user_id"])) for row in visible_memberships], [(t1, u1)])

        # Tenant 1 creates and reads its own project through db_session (which sets ROLE ai_app_user + app.tenant_id)
        with db_session(TEST_PG_URL, tenant_id=t1) as conn:
            conn.execute(
                "INSERT INTO projects (id, tenant_id, owner_id, key, name) VALUES (?, ?, ?, ?, ?)",
                (p1, t1, u1, f"p-{p1[:8]}", "Tenant 1 Project"),
            )
            own_rows = conn.execute("SELECT * FROM projects WHERE id = ?", (p1,)).fetchall()
            self.assertEqual(len(own_rows), 1)

        # Tenant 2 cannot read, update, delete, or insert into Tenant 1
        with db_session(TEST_PG_URL, tenant_id=t2) as conn:
            self.assertEqual(conn.execute("SELECT * FROM projects WHERE id = ?", (p1,)).fetchall(), [])
            upd = conn.execute("UPDATE projects SET name = 'Hacked' WHERE id = ?", (p1,))
            self.assertEqual(upd.rowcount, 0)
            dlt = conn.execute("DELETE FROM projects WHERE id = ?", (p1,))
            self.assertEqual(dlt.rowcount, 0)
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                conn.execute(
                    "INSERT INTO projects (id, tenant_id, owner_id, key, name) VALUES (?, ?, ?, ?, ?)",
                    (str(uuid4()), t1, u1, "hack", "Should Fail"),
                )



    def test_all_tenant_scoped_tables_enforce_force_rls(self) -> None:
        import psycopg
        from psycopg.rows import dict_row

        tenant_tables = (
            "tenant_memberships", "projects", "agent_definitions", "agent_instances", "tasks",
            "task_dependencies", "conversations", "messages", "memory_items",
            "tool_connections", "approval_requests", "audit_events",
            "outbox_events", "inbox_events", "idempotency_records", "refresh_tokens", "devices",
            "documents", "document_chunks", "skills", "notifications",
            "usage_records", "tenant_budgets", "skill_runs", "oauth_states",
            "oauth_tokens", "authorized_assets", "detection_rules",
            "security_events", "security_incidents", "incident_responses", "event_dead_letters",
        )
        with psycopg.connect(TEST_PG_URL, row_factory=dict_row) as conn:
            rows = conn.execute(
                """
                SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity,
                       EXISTS (
                           SELECT 1 FROM pg_policies p
                           WHERE p.schemaname = 'public'
                             AND p.tablename = c.relname
                             AND p.policyname = 'tenant_isolation'
                       ) AS has_tenant_policy
                FROM pg_class c
                JOIN pg_namespace n ON n.oid = c.relnamespace
                JOIN pg_attribute a
                  ON a.attrelid = c.oid
                 AND a.attname = 'tenant_id'
                 AND a.attnum > 0
                 AND NOT a.attisdropped
                WHERE n.nspname = 'public'
                  AND c.relkind = 'r'
                """,
            ).fetchall()

        by_name = {row["relname"]: row for row in rows}
        self.assertEqual(set(by_name), set(tenant_tables), "A tenant-scoped table is missing from the migrated schema")
        for table_name in tenant_tables:
            with self.subTest(table=table_name):
                row = by_name[table_name]
                self.assertTrue(row["relrowsecurity"], f"{table_name} must have RLS enabled")
                self.assertTrue(row["relforcerowsecurity"], f"{table_name} must FORCE RLS")
                self.assertTrue(row["has_tenant_policy"], f"{table_name} must have tenant_isolation policy")


    def test_project_management_and_knowledge_search_are_project_scoped(self) -> None:
        from fastapi.testclient import TestClient
        from unittest.mock import patch
        from app.main import app
        from providers.embeddings import DeterministicDevEmbeddingProvider

        os.environ["DATABASE_URL"] = os.getenv("TEST_POSTGRES_APP_URL", TEST_PG_URL)
        client = TestClient(app, base_url="https://testserver")
        tenant_slug = f"project-scope-{uuid4().hex[:10]}"
        credentials = {
            "email": f"{tenant_slug}@example.test",
            "password": "Strong-Project-Scope-Password-2026!",
            "display_name": "Project Scope Integration",
            "tenant_name": "Project Scope Integration Workspace",
            "tenant_slug": tenant_slug,
        }
        registered = client.post("/api/v1/auth/register", json=credentials)
        self.assertEqual(registered.status_code, 201, registered.text)
        login = client.post(
            "/api/v1/auth/session",
            json={"email": credentials["email"], "password": credentials["password"]},
        )
        self.assertEqual(login.status_code, 200, login.text)
        csrf = login.json()["data"]["csrf_token"]

        project_a_response = client.post(
            "/api/v1/projects",
            headers={"X-CSRF-Token": csrf, "Idempotency-Key": str(uuid4())},
            json={"key": "project-a", "name": "Project A", "description": "First isolated project"},
        )
        self.assertEqual(project_a_response.status_code, 201, project_a_response.text)
        project_a = project_a_response.json()["data"]["id"]

        project_b_response = client.post(
            "/api/v1/projects",
            headers={"X-CSRF-Token": csrf, "Idempotency-Key": str(uuid4())},
            json={"key": "project-b", "name": "Project B", "description": "Second isolated project"},
        )
        self.assertEqual(project_b_response.status_code, 201, project_b_response.text)
        project_b = project_b_response.json()["data"]["id"]

        renamed = client.patch(
            f"/api/v1/projects/{project_a}",
            headers={"X-CSRF-Token": csrf},
            json={"name": "Project A Renamed", "description": "Updated project description"},
        )
        self.assertEqual(renamed.status_code, 200, renamed.text)
        project_list = client.get("/api/v1/projects")
        self.assertEqual(project_list.status_code, 200, project_list.text)
        listed = {item["id"]: item for item in project_list.json()["data"]["items"]}
        self.assertEqual(listed[project_a]["name"], "Project A Renamed")
        self.assertIn(project_b, listed)

        query_token = f"a30projectscopetoken{uuid4().hex[:8]}"
        provider = DeterministicDevEmbeddingProvider(dimensions=1536)
        with (
            patch("app.main.get_embedding_provider", return_value=provider),
            patch("app.services.knowledge.get_embedding_provider", return_value=provider),
        ):
            memory_ids = {}
            for project_id, suffix in ((project_a, "alpha"), (project_b, "beta")):
                created = client.post(
                    "/api/v1/memory/items",
                    headers={"X-CSRF-Token": csrf},
                    json={
                        "project_id": project_id,
                        "subject": f"{query_token} {suffix}",
                        "memory_type": "semantic",
                        "category": "fact",
                        "content": f"{query_token} belongs to {suffix} only.",
                        "source": "postgres_project_scope_integration",
                    },
                )
                self.assertEqual(created.status_code, 201, created.text)
                memory_id = created.json()["data"]["id"]
                memory_ids[suffix] = memory_id
                approved = client.post(
                    f"/api/v1/memory/items/{memory_id}/approve",
                    headers={"X-CSRF-Token": csrf},
                    json={"decision": "active"},
                )
                self.assertEqual(approved.status_code, 200, approved.text)

            results_a = client.get(
                f"/api/v1/knowledge/search?query={query_token}&project_id={project_a}"
            )
            results_b = client.get(
                f"/api/v1/knowledge/search?query={query_token}&project_id={project_b}"
            )
        self.assertEqual(results_a.status_code, 200, results_a.text)
        self.assertEqual(results_b.status_code, 200, results_b.text)
        ids_a = {item["id"] for item in results_a.json()["data"]["items"]}
        ids_b = {item["id"] for item in results_b.json()["data"]["items"]}
        self.assertIn(memory_ids["alpha"], ids_a)
        self.assertNotIn(memory_ids["beta"], ids_a)
        self.assertIn(memory_ids["beta"], ids_b)
        self.assertNotIn(memory_ids["alpha"], ids_b)

    def test_cookie_session_refresh_works_with_postgres_rls_role(self) -> None:
        app_db_url = os.getenv("TEST_POSTGRES_APP_URL")
        if not app_db_url:
            self.skipTest("TEST_POSTGRES_APP_URL not set")
        os.environ.setdefault("OPENAI_API_KEY", "ci-integration-provider-key-not-used")
        os.environ.setdefault("MODEL_PROVIDER", "auto")
        from fastapi.testclient import TestClient
        from app.main import app

        os.environ["DATABASE_URL"] = app_db_url
        client = TestClient(app, base_url="https://testserver")
        tenant_slug = f"rls-auth-{uuid4().hex[:10]}"
        credentials = {
            "email": f"{tenant_slug}@example.test",
            "password": "Strong-Integration-Password-2026!",
            "display_name": "PostgreSQL Integration",
            "tenant_name": "PostgreSQL Integration Workspace",
            "tenant_slug": tenant_slug,
        }

        registered = client.post("/api/v1/auth/register", json=credentials)
        self.assertEqual(registered.status_code, 201, registered.text)

        login = client.post(
            "/api/v1/auth/session",
            json={"email": credentials["email"], "password": credentials["password"]},
        )
        self.assertEqual(login.status_code, 200, login.text)
        profile = client.get("/api/v1/me")
        self.assertEqual(profile.status_code, 200, profile.text)
        self.assertEqual(profile.json()["data"]["user"]["email"], credentials["email"])
        first_refresh = login.json()["data"]["refresh_token"]
        csrf = login.json()["data"]["csrf_token"]

        refreshed = client.post("/api/v1/auth/refresh", headers={"X-CSRF-Token": csrf})
        self.assertEqual(refreshed.status_code, 200, refreshed.text)
        second_refresh = refreshed.json()["data"]["refresh_token"]
        self.assertNotEqual(first_refresh, second_refresh)

        csrf_after_rotation = refreshed.json()["data"]["csrf_token"]
        logged_out = client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": csrf_after_rotation})
        self.assertEqual(logged_out.status_code, 200, logged_out.text)

        revoked = client.post("/api/v1/auth/refresh", json={"refresh_token": second_refresh})
        self.assertEqual(revoked.status_code, 401)

        # Two concurrent requests using the same refresh token must serialize:
        # exactly one rotates it, while the replay detector revokes that family.
        race_login = client.post(
            "/api/v1/auth/session",
            json={"email": credentials["email"], "password": credentials["password"]},
        )
        self.assertEqual(race_login.status_code, 200, race_login.text)
        race_refresh = race_login.json()["data"]["refresh_token"]

        from concurrent.futures import ThreadPoolExecutor

        def refresh_same_token(_: int):
            with TestClient(app, base_url="https://testserver") as concurrent_client:
                return concurrent_client.post(
                    "/api/v1/auth/refresh",
                    json={"refresh_token": race_refresh},
                )

        with ThreadPoolExecutor(max_workers=2) as executor:
            race_responses = list(executor.map(refresh_same_token, (1, 2)))

        self.assertEqual(sorted(response.status_code for response in race_responses), [200, 401])
        rotated = next(response for response in race_responses if response.status_code == 200)
        raced_descendant = rotated.json()["data"]["refresh_token"]
        family_revoked = client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": raced_descendant},
        )
        self.assertEqual(family_revoked.status_code, 401)

        # Logout and refresh on the same token must also serialize so logout
        # cannot miss a descendant inserted by a concurrent rotation.
        logout_login = client.post(
            "/api/v1/auth/session",
            json={"email": credentials["email"], "password": credentials["password"]},
        )
        self.assertEqual(logout_login.status_code, 200, logout_login.text)
        logout_race_token = logout_login.json()["data"]["refresh_token"]

        def refresh_or_logout(action: str):
            with TestClient(app, base_url="https://testserver") as concurrent_client:
                endpoint = "/api/v1/auth/refresh" if action == "refresh" else "/api/v1/auth/logout"
                return concurrent_client.post(endpoint, json={"refresh_token": logout_race_token})

        with ThreadPoolExecutor(max_workers=2) as executor:
            refresh_response, logout_response = list(executor.map(refresh_or_logout, ("refresh", "logout")))

        self.assertEqual(logout_response.status_code, 200, logout_response.text)
        self.assertIn(refresh_response.status_code, (200, 401))
        if refresh_response.status_code == 200:
            descendant = refresh_response.json()["data"]["refresh_token"]
            self.assertEqual(
                client.post("/api/v1/auth/refresh", json={"refresh_token": descendant}).status_code,
                401,
            )

        # An old token replay must revoke a concurrently rotated descendant in
        # the same family, even though the requests lock different token rows.
        replay_login = client.post(
            "/api/v1/auth/session",
            json={"email": credentials["email"], "password": credentials["password"]},
        )
        self.assertEqual(replay_login.status_code, 200, replay_login.text)
        stale_refresh = replay_login.json()["data"]["refresh_token"]
        current_response = client.post("/api/v1/auth/refresh", json={"refresh_token": stale_refresh})
        self.assertEqual(current_response.status_code, 200, current_response.text)
        current_refresh = current_response.json()["data"]["refresh_token"]

        def refresh_or_replay(action: str):
            with TestClient(app, base_url="https://testserver") as concurrent_client:
                token = stale_refresh if action == "replay" else current_refresh
                return concurrent_client.post("/api/v1/auth/refresh", json={"refresh_token": token})

        with ThreadPoolExecutor(max_workers=2) as executor:
            replay_response, current_rotation = list(executor.map(refresh_or_replay, ("replay", "refresh")))

        self.assertEqual(replay_response.status_code, 401, replay_response.text)
        self.assertIn(current_rotation.status_code, (200, 401), current_rotation.text)
        if current_rotation.status_code == 200:
            latest_descendant = current_rotation.json()["data"]["refresh_token"]
            self.assertEqual(
                client.post("/api/v1/auth/refresh", json={"refresh_token": latest_descendant}).status_code,
                401,
            )

        # Logout with an older token must also serialize against rotation of
        # the current descendant, not just against refresh of the same token.
        logout_family_login = client.post(
            "/api/v1/auth/session",
            json={"email": credentials["email"], "password": credentials["password"]},
        )
        self.assertEqual(logout_family_login.status_code, 200, logout_family_login.text)
        old_logout_token = logout_family_login.json()["data"]["refresh_token"]
        current_login_refresh = client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": old_logout_token},
        )
        self.assertEqual(current_login_refresh.status_code, 200, current_login_refresh.text)
        latest_refresh = current_login_refresh.json()["data"]["refresh_token"]

        def refresh_or_stale_logout(action: str):
            with TestClient(app, base_url="https://testserver") as concurrent_client:
                if action == "logout":
                    return concurrent_client.post("/api/v1/auth/logout", json={"refresh_token": old_logout_token})
                return concurrent_client.post("/api/v1/auth/refresh", json={"refresh_token": latest_refresh})

        with ThreadPoolExecutor(max_workers=2) as executor:
            stale_logout, concurrent_rotation = list(
                executor.map(refresh_or_stale_logout, ("logout", "refresh"))
            )

        self.assertEqual(stale_logout.status_code, 200, stale_logout.text)
        self.assertIn(concurrent_rotation.status_code, (200, 401), concurrent_rotation.text)
        if concurrent_rotation.status_code == 200:
            final_descendant = concurrent_rotation.json()["data"]["refresh_token"]
            self.assertEqual(
                client.post("/api/v1/auth/refresh", json={"refresh_token": final_descendant}).status_code,
                401,
            )

    def test_outbox_acknowledgement_is_tenant_scoped_and_idempotent(self) -> None:
        import psycopg
        from psycopg.rows import dict_row
        from app.db import db_session
        from app.helpers import acknowledge_outbox_event, enqueue_outbox_event

        tenant_a = str(uuid4())
        tenant_b = str(uuid4())
        with psycopg.connect(TEST_PG_URL, row_factory=dict_row) as admin_conn:
            admin_conn.execute(
                "INSERT INTO tenants (id, slug, name) VALUES (%s, %s, %s), (%s, %s, %s)",
                (
                    tenant_a, f"outbox-a-{tenant_a[:8]}", "Outbox Tenant A",
                    tenant_b, f"outbox-b-{tenant_b[:8]}", "Outbox Tenant B",
                ),
            )
            admin_conn.commit()

        with db_session(TEST_PG_URL, tenant_id=tenant_a) as conn:
            event_id = enqueue_outbox_event(
                conn,
                tenant_id=tenant_a,
                source="ai.integration-test",
                event_type="outbox.ack.test.v1",
                aggregate_type="task",
                aggregate_id=str(uuid4()),
                correlation_id=str(uuid4()),
                data={"scope": "tenant-a"},
            )

        with db_session(TEST_PG_URL, tenant_id=tenant_b) as conn:
            self.assertFalse(acknowledge_outbox_event(conn, tenant_id=tenant_b, event_id=event_id))

        with db_session(TEST_PG_URL, tenant_id=tenant_a) as conn:
            self.assertTrue(acknowledge_outbox_event(conn, tenant_id=tenant_a, event_id=event_id))
            self.assertFalse(acknowledge_outbox_event(conn, tenant_id=tenant_a, event_id=event_id))
            acknowledged = conn.execute(
                "SELECT consumer_acknowledged_at FROM outbox_events WHERE id = ?",
                (event_id,),
            ).fetchone()
            self.assertIsNotNone(acknowledged["consumer_acknowledged_at"])


    def test_inbox_events_enforce_tenant_scope(self) -> None:
        import psycopg
        from psycopg.rows import dict_row
        from app.db import db_session

        tenant_a = str(uuid4())
        tenant_b = str(uuid4())
        event_id = str(uuid4())
        correlation_id = str(uuid4())
        consumer_name = f"rls-test-{uuid4().hex[:8]}"

        with psycopg.connect(TEST_PG_URL, row_factory=dict_row) as admin_conn:
            admin_conn.execute(
                "INSERT INTO tenants (id, slug, name) VALUES (%s, %s, %s), (%s, %s, %s)",
                (
                    tenant_a, f"inbox-a-{tenant_a[:8]}", "Inbox Tenant A",
                    tenant_b, f"inbox-b-{tenant_b[:8]}", "Inbox Tenant B",
                ),
            )
            admin_conn.execute(
                """
                INSERT INTO inbox_events
                    (consumer_name, event_id, tenant_id, event_type, source, subject, correlation_id, payload)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s::jsonb)
                """,
                (consumer_name, event_id, tenant_a, "test.inbox.v1", "ai.test", "task/1", correlation_id, '{"safe": true}'),
            )
            admin_conn.commit()

        with db_session(TEST_PG_URL, tenant_id=tenant_a) as conn:
            own_rows = conn.execute(
                "SELECT event_id FROM inbox_events WHERE consumer_name = ? AND event_id = ?",
                (consumer_name, event_id),
            ).fetchall()
            self.assertEqual(len(own_rows), 1)
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            with db_session(TEST_PG_URL, tenant_id=tenant_a) as conn:
                conn.execute(
                    "UPDATE inbox_events SET subject = ? WHERE consumer_name = ? AND event_id = ?",
                    ("tampered", consumer_name, event_id),
                )
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            with db_session(TEST_PG_URL, tenant_id=tenant_a) as conn:
                conn.execute(
                    "DELETE FROM inbox_events WHERE consumer_name = ? AND event_id = ?",
                    (consumer_name, event_id),
                )

        with db_session(TEST_PG_URL, tenant_id=tenant_b) as conn:
            foreign_rows = conn.execute(
                "SELECT event_id FROM inbox_events WHERE consumer_name = ? AND event_id = ?",
                (consumer_name, event_id),
            ).fetchall()
            self.assertEqual(foreign_rows, [])

        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            with db_session(TEST_PG_URL, tenant_id=tenant_b) as conn:
                conn.execute(
                    """
                    INSERT INTO inbox_events
                        (consumer_name, event_id, tenant_id, event_type, source, subject, correlation_id, payload)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (consumer_name, str(uuid4()), tenant_a, "test.inbox.v1", "ai.test", "task/forged", correlation_id, '{"safe": false}'),
                )


    def test_notifications_are_tenant_scoped_and_idempotent_by_event_id(self) -> None:
        import psycopg
        from psycopg.rows import dict_row
        from app.db import db_session

        tenant_a, tenant_b = str(uuid4()), str(uuid4())
        user_a, user_b = str(uuid4()), str(uuid4())
        event_id = str(uuid4())
        with psycopg.connect(TEST_PG_URL, row_factory=dict_row) as admin_conn:
            admin_conn.execute(
                "INSERT INTO tenants (id, slug, name) VALUES (%s, %s, %s), (%s, %s, %s)",
                (tenant_a, f"notification-a-{tenant_a[:8]}", "Notification Tenant A",
                 tenant_b, f"notification-b-{tenant_b[:8]}", "Notification Tenant B"),
            )
            admin_conn.execute(
                "INSERT INTO users (id, email, display_name, password_hash) VALUES (%s, %s, %s, %s), (%s, %s, %s, %s)",
                (user_a, f"n-{user_a[:8]}@test.local", "Notification User A", "hash",
                 user_b, f"n-{user_b[:8]}@test.local", "Notification User B", "hash"),
            )
            admin_conn.execute(
                "INSERT INTO tenant_memberships (id, tenant_id, user_id, role, status, created_at) VALUES (%s, %s, %s, 'owner', 'active', now()), (%s, %s, %s, 'owner', 'active', now())",
                (str(uuid4()), tenant_a, user_a, str(uuid4()), tenant_b, user_b),
            )
            admin_conn.commit()

        with db_session(TEST_PG_URL, tenant_id=tenant_a) as conn:
            notification = (event_id, tenant_a, user_a, "task.completed.v1", "Task completed", "Completed", "{}")
            conn.execute(
                "INSERT INTO notifications (id, tenant_id, user_id, notification_type, title, body, payload) VALUES (?, ?, ?, ?, ?, ?, ?)",
                notification,
            )
            conn.execute(
                "INSERT INTO notifications (id, tenant_id, user_id, notification_type, title, body, payload) VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT (id) DO NOTHING",
                notification,
            )
            own_rows = conn.execute("SELECT id FROM notifications WHERE id = ?", (event_id,)).fetchall()
            self.assertEqual(len(own_rows), 1)

        with db_session(TEST_PG_URL, tenant_id=tenant_b) as conn:
            self.assertEqual(conn.execute("SELECT id FROM notifications WHERE id = ?", (event_id,)).fetchall(), [])
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                conn.execute(
                    "INSERT INTO notifications (id, tenant_id, user_id, notification_type, title, body, payload) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (str(uuid4()), tenant_a, user_a, "task.completed.v1", "Forged", "Cross tenant", "{}"),
                )

    def test_event_dead_letters_are_insert_only_and_tenant_scoped(self) -> None:
        import psycopg
        from psycopg.rows import dict_row
        from app.db import db_session
        from app.helpers import record_dead_letter_event

        tenant_a = str(uuid4())
        tenant_b = str(uuid4())
        with psycopg.connect(TEST_PG_URL, row_factory=dict_row) as admin_conn:
            admin_conn.execute(
                "INSERT INTO tenants (id, slug, name) VALUES (%s, %s, %s), (%s, %s, %s)",
                (
                    tenant_a, f"dlq-a-{tenant_a[:8]}", "DLQ Tenant A",
                    tenant_b, f"dlq-b-{tenant_b[:8]}", "DLQ Tenant B",
                ),
            )
            admin_conn.commit()

        with db_session(TEST_PG_URL, tenant_id=tenant_a) as conn:
            self.assertTrue(record_dead_letter_event(
                conn,
                consumer_name="a30-outbox-inbox-v1",
                tenant_id=tenant_a,
                dedupe_key="event-a",
                event_id=str(uuid4()),
                event_type="test.dead-letter.v1",
                subject=f"a30.events.{tenant_a}",
                payload_text='{"safe": true}',
                payload_sha256="a" * 64,
                error_type="ValueError",
                delivery_count=5,
            ))
            self.assertFalse(record_dead_letter_event(
                conn,
                consumer_name="a30-outbox-inbox-v1",
                tenant_id=tenant_a,
                dedupe_key="event-a",
                event_id=str(uuid4()),
                event_type="test.dead-letter.v1",
                subject=f"a30.events.{tenant_a}",
                payload_text='{"safe": true}',
                payload_sha256="a" * 64,
                error_type="ValueError",
                delivery_count=6,
            ))
        with db_session(TEST_PG_URL, tenant_id=tenant_a) as conn:
            metadata = conn.execute(
                "SELECT dedupe_key FROM event_dead_letters WHERE tenant_id = ? AND dedupe_key = ?",
                (tenant_a, "event-a"),
            ).fetchone()
            self.assertEqual(metadata["dedupe_key"], "event-a")
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            with db_session(TEST_PG_URL, tenant_id=tenant_a) as conn:
                conn.execute(
                    "SELECT payload FROM event_dead_letters WHERE tenant_id = ? AND dedupe_key = ?",
                    (tenant_a, "event-a"),
                )
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            with db_session(TEST_PG_URL, tenant_id=tenant_a) as conn:
                conn.execute(
                    "UPDATE event_dead_letters SET payload = ? WHERE tenant_id = ? AND dedupe_key = ?",
                    ('{"tampered": true}', tenant_a, "event-a"),
                )
        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            with db_session(TEST_PG_URL, tenant_id=tenant_a) as conn:
                conn.execute(
                    "DELETE FROM event_dead_letters WHERE tenant_id = ? AND dedupe_key = ?",
                    (tenant_a, "event-a"),
                )

        with self.assertRaises(psycopg.errors.InsufficientPrivilege):
            with db_session(TEST_PG_URL, tenant_id=tenant_b) as conn:
                record_dead_letter_event(
                    conn,
                    consumer_name="a30-outbox-inbox-v1",
                    tenant_id=tenant_a,
                    dedupe_key="forged-event",
                    event_id=None,
                    event_type="test.dead-letter.v1",
                    subject=f"a30.events.{tenant_a}",
                    payload_text='{"safe": false}',
                    payload_sha256="b" * 64,
                    error_type="ValueError",
                    delivery_count=5,
                )

        with psycopg.connect(TEST_PG_URL, row_factory=dict_row) as admin_conn:
            row = admin_conn.execute(
                "SELECT delivery_count, error_type FROM event_dead_letters WHERE tenant_id = %s AND dedupe_key = %s",
                (tenant_a, "event-a"),
            ).fetchone()
            self.assertIsNotNone(row)
            self.assertEqual(row["delivery_count"], 5)
            self.assertEqual(row["error_type"], "ValueError")


    def test_postgres_outbox_dispatch_uses_row_lock_and_persists_stream_id(self) -> None:
        import psycopg
        from psycopg.rows import dict_row
        from unittest.mock import patch
        from app.db import db_session
        from app.helpers import enqueue_outbox_event

        sys.path.insert(0, str(ROOT_DIR / "apps/worker"))
        from worker.main import dispatch_outbox_events

        tenant_id = str(uuid4())
        with psycopg.connect(TEST_PG_URL, row_factory=dict_row) as admin_conn:
            admin_conn.execute(
                "INSERT INTO tenants (id, slug, name) VALUES (%s, %s, %s)",
                (tenant_id, f"outbox-dispatch-{tenant_id[:8]}", "Outbox Dispatch Test"),
            )
            admin_conn.commit()

        with db_session(TEST_PG_URL, tenant_id=tenant_id) as conn:
            event_id = enqueue_outbox_event(
                conn,
                tenant_id=tenant_id,
                source="ai.integration-test",
                event_type="outbox.dispatch.test.v1",
                aggregate_type="task",
                aggregate_id=str(uuid4()),
                correlation_id=str(uuid4()),
                data={"scope": "postgres-dispatch"},
            )

        class FakeBroker:
            connected = True

            def __init__(self) -> None:
                self.events: list[dict[str, str]] = []

            async def publish_event(self, **kwargs: str) -> str:
                self.events.append(dict(kwargs))
                return "A30_EVENTS:1"

        broker = FakeBroker()
        with patch.dict(os.environ, {"DATABASE_URL": TEST_PG_URL}), patch(
            "worker.main._active_tenant_ids", return_value=[tenant_id]
        ):
            dispatched = dispatch_outbox_events(event_bus=broker, require_broker=True)

        self.assertEqual(dispatched, 1)
        self.assertEqual(broker.events[0]["event_id"], event_id)
        with db_session(TEST_PG_URL, tenant_id=tenant_id) as conn:
            row = conn.execute(
                "SELECT published_at, stream_message_id, attempts, consumer_acknowledged_at "
                "FROM outbox_events WHERE id = ?",
                (event_id,),
            ).fetchone()
            self.assertIsNotNone(row["published_at"])
            self.assertEqual(row["stream_message_id"], "A30_EVENTS:1")
            self.assertEqual(row["attempts"], 1)
            self.assertIsNone(row["consumer_acknowledged_at"])


if __name__ == "__main__":
    unittest.main()
