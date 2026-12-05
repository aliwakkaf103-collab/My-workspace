"""B071/B072: postdeploy_smoke write checks (A30_SMOKE_WRITE_TASKS=1 and
A30_SMOKE_WRITE_DOCS=1) - task create/get/cancel and document upload/delete,
with best-effort cleanup."""
from __future__ import annotations

import importlib.util
import io
import json
import os
import unittest.mock
import sys
import unittest
import urllib.error
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
for pkg in ("apps/api", "apps/worker", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    p = str(ROOT_DIR / pkg)
    if p not in sys.path:
        sys.path.insert(0, p)


def load_script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT_DIR / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


mod = load_script("postdeploy_smoke")
mod.TOKEN = "smoke-token"


class _Resp(io.BytesIO):
    def __init__(self, payload: dict, status: int = 200):
        super().__init__(json.dumps(payload).encode())
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _http_error(status: int, payload: dict | None = None):
    body = json.dumps(payload or {"detail": "err"}).encode()
    return urllib.error.HTTPError("https://x", status, "err", {}, io.BytesIO(body))


class _Router:
    """Fake urlopen routing by (method, path tail). Records every call."""

    def __init__(self, routes: dict, calls: list):
        self.routes = routes
        self.calls = calls

    def __call__(self, req, timeout):
        method = req.get_method()
        path = req.full_url.replace(mod.API, "")
        self.calls.append((method, path, dict(req.header_items())))
        entry = self.routes.get((method, path))
        if entry is None:
            raise AssertionError(f"unexpected call {method} {path}")
        if isinstance(entry, Exception):
            raise entry
        return entry


class WriteChecksCase(unittest.TestCase):
    def setUp(self):
        mod.failures.clear()
        self.calls: list = []

    def router(self, routes):
        return _Router(routes, self.calls)

    def happy_routes(self):
        return {
            ("GET", "/api/v1/projects"): _Resp({"data": {"items": [{"id": "proj-1"}]}}),
            ("POST", "/api/v1/tasks"): _Resp({"data": {"id": "task-1", "status": "pending"}}, 202),
            ("GET", "/api/v1/tasks/task-1"): _Resp({"data": {"id": "task-1", "status": "pending"}}),
            ("POST", "/api/v1/tasks/task-1/cancel"): _Resp({"data": {"id": "task-1", "status": "cancelled"}}, 202),
            ("POST", "/api/v1/documents/upload"): _Resp({"data": {"document_id": "doc-1", "status": "indexed"}}, 201),
            ("DELETE", "/api/v1/documents/doc-1"): _Resp({"data": {"deleted": True}}),
        }

    def test_happy_path_full_lifecycle(self):
        mod.run_task_checks(opener=self.router(self.happy_routes()))
        mod.run_doc_checks(opener=self.router(self.happy_routes()))
        self.assertEqual(mod.failures, [])
        seq = [(m, p) for m, p, _ in self.calls]
        self.assertEqual(
            seq,
            [
                ("GET", "/api/v1/projects"),
                ("POST", "/api/v1/tasks"),
                ("GET", "/api/v1/tasks/task-1"),
                ("POST", "/api/v1/tasks/task-1/cancel"),
                ("POST", "/api/v1/documents/upload"),
                ("DELETE", "/api/v1/documents/doc-1"),
            ],
        )

    def test_create_sends_auth_and_idempotency_key(self):
        mod.run_task_checks(opener=self.router(self.happy_routes()))
        create = next(h for m, p, h in self.calls if p == "/api/v1/tasks")
        self.assertEqual(create.get("Authorization"), "Bearer smoke-token")
        self.assertTrue(create.get("Idempotency-key", "").startswith("smoke-"))

    def test_no_project_fails_without_creating(self):
        routes = {("GET", "/api/v1/projects"): _Resp({"data": {"items": []}}),
                  ("POST", "/api/v1/documents/upload"): _Resp({"data": {"document_id": "doc-1"}}, 201),
                  ("DELETE", "/api/v1/documents/doc-1"): _Resp({"data": {"deleted": True}})}
        mod.run_task_checks(opener=self.router(routes))
        self.assertIn("write.task.create", mod.failures)
        self.assertNotIn(("POST", "/api/v1/tasks"), [(m, p) for m, p, _ in self.calls])

    def test_failed_get_still_cancels(self):
        routes = self.happy_routes()
        routes[("GET", "/api/v1/tasks/task-1")] = _http_error(500)
        mod.run_task_checks(opener=self.router(routes))
        self.assertIn("write.task.get", mod.failures)
        self.assertIn(("POST", "/api/v1/tasks/task-1/cancel"), [(m, p) for m, p, _ in self.calls])
        self.assertNotIn("write.task.cancel", mod.failures)

    def test_failed_upload_skips_delete(self):
        routes = self.happy_routes()
        routes[("POST", "/api/v1/documents/upload")] = _http_error(400, {"error": {"code": "VALIDATION_ERROR"}})
        mod.run_doc_checks(opener=self.router(routes))
        self.assertIn("write.doc.upload", mod.failures)
        self.assertNotIn(("DELETE", "/api/v1/documents/doc-1"), [(m, p) for m, p, _ in self.calls])

    def test_failed_delete_is_reported(self):
        routes = self.happy_routes()
        routes[("DELETE", "/api/v1/documents/doc-1")] = _http_error(500)
        mod.run_doc_checks(opener=self.router(routes))
        self.assertIn("write.doc.delete", mod.failures)


class FlagDispatchCase(unittest.TestCase):
    """main() runs each write check only behind its own flag."""

    BODY = 'assets/index-abc123.js "data" git_commit ' + "x" * 100500

    def setUp(self):
        mod.failures.clear()
        os.environ.pop("A30_SMOKE_WRITE_DOCS", None)
        os.environ.pop("A30_SMOKE_WRITE_TASKS", None)

    @staticmethod
    def _fake_get(url, auth=False, opener=None):
        # Liveness endpoints are public; other anonymous API calls are denied.
        if not auth and "/api/v1/" in url and not url.endswith(("/livez", "/health/live")):
            return 401, ""
        return 200, FlagDispatchCase.BODY

    def _main(self, env):
        with unittest.mock.patch.object(mod, "get", side_effect=self._fake_get), \
             unittest.mock.patch.dict(os.environ, env), \
             unittest.mock.patch.object(mod, "run_doc_checks") as docs, \
             unittest.mock.patch.object(mod, "run_task_checks") as tasks:
            rc = mod.main()
        return rc, docs, tasks

    def test_no_flags_no_write_checks(self):
        rc, docs, tasks = self._main({})
        self.assertEqual(rc, 0)
        docs.assert_not_called()
        tasks.assert_not_called()

    def test_docs_flag_runs_docs_only(self):
        rc, docs, tasks = self._main({"A30_SMOKE_WRITE_DOCS": "1"})
        self.assertEqual(rc, 0)
        docs.assert_called_once_with()
        tasks.assert_not_called()

    def test_tasks_flag_runs_tasks_only(self):
        rc, docs, tasks = self._main({"A30_SMOKE_WRITE_TASKS": "1"})
        self.assertEqual(rc, 0)
        tasks.assert_called_once_with()
        docs.assert_not_called()


if __name__ == "__main__":
    unittest.main()
