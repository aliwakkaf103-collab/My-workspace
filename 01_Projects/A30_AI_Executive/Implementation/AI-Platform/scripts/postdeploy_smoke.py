#!/usr/bin/env python3
"""Post-deploy smoke pack (T46): hit the LIVE deployment after every Render deploy.

Read-only by default. Verifies the artifact actually serving traffic, not the
push. Run:

    API=https://a30-ai-platform-api.onrender.com \
    WEB=https://ai-platform-0f4e.onrender.com \
    TOKEN=<a30_access_token> \
    python scripts/postdeploy_smoke.py

Exit 0 = all checks pass. Prints one line per check.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

API = os.environ.get("API", "https://a30-ai-platform-api.onrender.com").rstrip("/")
WEB = os.environ.get("WEB", "https://ai-platform-0f4e.onrender.com").rstrip("/")
TOKEN = os.environ.get("TOKEN", "")
TIMEOUT = 60  # Render free cold starts are slow

failures: list[str] = []


def get(url: str, auth: bool = False) -> tuple[int, str]:
    req = urllib.request.Request(url)
    if auth and TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:  # type: ignore[attr-defined]
        return e.code, e.read().decode("utf-8", "replace")


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")
    if not ok:
        failures.append(name)


# 1. liveness
st, body = get(f"{API}/api/v1/livez")
check("api.liveness", st == 200, f"status={st}")

st, body = get(f"{API}/api/v1/health/live")
check("api.v1.liveness", st == 200, f"status={st}")

# 2. web serves a bundle and the bundle is fetchable
st, body = get(WEB)
check("web.index", st == 200 and "index-" in body, f"status={st}")
bundle = ""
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

print(f"\n{'ALL PASS' if not failures else 'FAILURES: ' + ', '.join(failures)} (api={API} web={WEB} bundle={bundle or '?'})")
sys.exit(0 if not failures else 1)
