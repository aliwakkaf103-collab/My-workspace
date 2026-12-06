#!/usr/bin/env python3
"""Post-deploy smoke pack (T46): hit the LIVE deployment after every deploy.

Read-only by default. Verifies the artifact actually serving traffic, not the
push. Run:

    API=https://a30-ai-executive.pages.dev \
    WEB=https://a30-ai-executive.pages.dev \
    TOKEN=<a30_access_token> \
    python scripts/postdeploy_smoke.py

Write checks (B071/B072) are opt-in, one flag each, both off by default:

    A30_SMOKE_WRITE_DOCS=1  upload -> delete a tiny txt document.
    A30_SMOKE_WRITE_TASKS=1 create -> get -> cancel a task. WARNING: between
                            create and cancel the live worker may pick the
                            task up and start a model run (LLM spend on the
                            QA tenant). Enable knowingly.

    Both run against the tenant the TOKEN belongs to (use the QA tenant's
    smoke account only). Everything created is cleaned up best-effort (a
    running task that can no longer be cancelled, or a failed delete, is
    reported, not hidden).

Exit 0 = all checks pass. Prints one line per check.
"""
from __future__ import annotations

import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request

API = os.environ.get("API", "https://a30-ai-executive.pages.dev").rstrip("/")
WEB = os.environ.get("WEB", "https://a30-ai-executive.pages.dev").rstrip("/")
TOKEN = os.environ.get("TOKEN", "")
TIMEOUT = 60
UA = "Mozilla/5.0 (compatible; A30-smoke/1.0)"  # Cloudflare Pages answers 403 to the default urllib agent

failures: list[str] = []


def request(method: str, url: str, auth: bool = False, payload: dict | None = None, headers: dict | None = None, opener=None) -> tuple[int, str]:
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"User-Agent": UA})
    if data is not None:
        req.add_header("Content-Type", "application/json")
    if auth and TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    open_fn = opener or urllib.request.urlopen
    try:
        with open_fn(req, timeout=TIMEOUT) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:  # type: ignore[attr-defined]
        return e.code, e.read().decode("utf-8", "replace")


def get(url: str, auth: bool = False, opener=None) -> tuple[int, str]:
    return request("GET", url, auth=auth, opener=opener)


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")
    if not ok:
        failures.append(name)


def run_task_checks(opener=None) -> None:
    """B071: task lifecycle - create, read back, cancel (the only cleanup a
    task supports; there is no task delete endpoint). Between create and
    cancel the live worker may pick the task up and start a model run; this
    check is behind A30_SMOKE_WRITE_TASKS=1 for that reason."""
    tag = f"smoke-{int(time.time())}"
    task_id = ""
    try:
        st, body = get(f"{API}/api/v1/projects", auth=True, opener=opener)
        project_id = ""
        if st == 200:
            try:
                items = json.loads(body).get("data", {}).get("items", [])
                project_id = str(items[0]["id"]) if items else ""
            except (ValueError, KeyError, IndexError, TypeError):
                project_id = ""
        if not project_id:
            check("write.task.create", False, f"no usable project in tenant (projects status={st})")
        else:
            st, body = request(
                "POST",
                f"{API}/api/v1/tasks",
                auth=True,
                payload={"project_id": project_id, "title": f"{tag} task", "task_type": "general", "input": {"smoke": True}},
                headers={"Idempotency-Key": tag},
                opener=opener,
            )
            try:
                task_id = str(json.loads(body).get("data", {}).get("id", "")) if st in (200, 202) else ""
            except ValueError:
                task_id = ""
            check("write.task.create", st == 202 and bool(task_id), f"status={st}")
            if task_id:
                st, body = get(f"{API}/api/v1/tasks/{task_id}", auth=True, opener=opener)
                check("write.task.get", st == 200 and task_id in body, f"status={st}")
    finally:
        if task_id:
            st, body = request("POST", f"{API}/api/v1/tasks/{task_id}/cancel", auth=True, payload={}, opener=opener)
            check("write.task.cancel", st == 202 and '"cancel' in body, f"status={st}")

def run_doc_checks(opener=None) -> None:
    """B072: tiny txt document - upload (validates + indexes), then delete.
    Behind A30_SMOKE_WRITE_DOCS=1."""
    tag = f"smoke-{int(time.time())}"
    doc_id = ""
    try:
        content = base64.b64encode(f"{tag} tiny txt\n".encode()).decode()
        st, body = request(
            "POST",
            f"{API}/api/v1/documents/upload",
            auth=True,
            payload={"filename": f"{tag}.txt", "mime_type": "text/plain", "content_base64": content},
            opener=opener,
        )
        try:
            doc_id = str(json.loads(body).get("data", {}).get("document_id", "")) if st == 201 else ""
        except ValueError:
            doc_id = ""
        check("write.doc.upload", st == 201 and bool(doc_id), f"status={st}")
    finally:
        if doc_id:
            st, body = request("DELETE", f"{API}/api/v1/documents/{doc_id}", auth=True, opener=opener)
            check("write.doc.delete", st == 200, f"status={st}")


def main() -> int:
    bundle = ""

    # 1. liveness
    st, body = get(f"{API}/api/v1/livez")
    check("api.liveness", st == 200, f"status={st}")

    st, body = get(f"{API}/api/v1/health/live")
    check("api.v1.liveness", st == 200, f"status={st}")

    # 2. web serves a bundle and the bundle is fetchable
    st, body = get(WEB)
    check("web.index", st == 200 and "index-" in body, f"status={st}")
    if "index-" in body:
        import re

        m = re.search(r"assets/(index-[A-Za-z0-9_-]+\.js)", body)
        if m:
            bundle = m.group(1)
            st2, js = get(f"{WEB}/assets/{bundle}")
            check("web.bundle", st2 == 200 and len(js) > 100000, f"{bundle} {len(js)}b")

    # 3. auth-gated endpoints reject anonymous callers (security invariant)
    for path in ("/api/v1/tasks", "/api/v1/contacts", "/api/v1/budgets", "/api/v1/admin/health"):
        st, _ = get(f"{API}{path}")
        check(f"anon.denied{path}", st in (401, 403), f"status={st}")

    # 4. owner endpoints reachable with a token (when TOKEN supplied)
    if TOKEN:
        st, body = get(f"{API}/api/v1/tasks", auth=True)
        check("auth.tasks", st == 200 and '"data"' in body, f"status={st}")
        st, body = get(f"{API}/api/v1/budgets", auth=True)
        check("auth.budgets", st == 200, f"status={st}")
        st, body = get(f"{API}/api/v1/contacts", auth=True)
        check("auth.contacts", st == 200, f"status={st}")
        st, body = get(f"{API}/api/v1/integrations", auth=True)
        check("auth.integrations", st == 200, f"status={st}")
        st, body = get(f"{API}/api/v1/admin/health", auth=True)
        check("auth.admin.health", st == 200 and "git_commit" in body, f"status={st}")
    else:
        print("SKIP auth.* (no TOKEN)")

    # 5. opt-in write checks against the QA tenant (B071/B072), one flag
    # each so the task check - which may trigger a model run - is never
    # enabled by accident alongside the harmless document check.
    want_docs = os.environ.get("A30_SMOKE_WRITE_DOCS") == "1"
    want_tasks = os.environ.get("A30_SMOKE_WRITE_TASKS") == "1"
    if want_docs or want_tasks:
        if TOKEN:
            if want_docs:
                run_doc_checks()
            if want_tasks:
                run_task_checks()
        else:
            print("SKIP write.* (write flags set but no TOKEN)")

    print(f"\n{'ALL PASS' if not failures else 'FAILURES: ' + ', '.join(failures)} (api={API} web={WEB} bundle={bundle or '?'})")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
