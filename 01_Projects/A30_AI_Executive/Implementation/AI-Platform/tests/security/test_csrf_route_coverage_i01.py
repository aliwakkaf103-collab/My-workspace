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
from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402

from app.deps import get_current_context  # noqa: E402

# Mutating routes that are intentionally reachable without a session (login, registration,
# password reset, token refresh/logout). Adding a new unauthenticated mutating route must be a
# conscious decision: it has to be added here, otherwise this test fails.
PUBLIC_MUTATING = {
    "/api/v1/auth/register/code",
    "/api/v1/auth/register",
    "/api/v1/auth/session",
    "/api/v1/auth/email-code/request",
    "/api/v1/auth/email-code/verify",
    "/api/v1/auth/google/exchange",
    "/api/v1/auth/google/callback",
    "/api/v1/auth/refresh",
    "/api/v1/auth/logout",
    "/api/v1/auth/password-reset/request",
    "/api/v1/auth/password-reset/confirm",
}
MUTATING = {"POST", "PUT", "PATCH", "DELETE"}


def _dep_names(dependant, acc=None):
    acc = set() if acc is None else acc
    for sub in dependant.dependencies:
        acc.add(getattr(sub.call, "__name__", str(sub.call)))
        _dep_names(sub, acc)
    return acc


def mutating_routes():
    for route in app.routes:
        methods = getattr(route, "methods", None)
        if methods and methods & MUTATING:
            yield route


class TestCsrfCoverage(unittest.TestCase):
    def test_every_mutating_route_requires_a_session_unless_allowlisted(self):
        unguarded = set()
        for route in mutating_routes():
            names = _dep_names(route.dependant)
            guarded = get_current_context.__name__ in names or any(n.startswith("require") for n in names)
            if not guarded:
                unguarded.add(route.path)
        self.assertEqual(unguarded - PUBLIC_MUTATING, set(), "new mutating route without authentication")

    def test_allowlist_has_no_stale_entries(self):
        paths = {r.path for r in mutating_routes()}
        self.assertEqual(PUBLIC_MUTATING - paths, set(), "allowlisted route no longer exists; remove it")

    def test_cookie_session_without_csrf_header_is_rejected(self):
        # The cookie-auth guard itself: cookie present, header missing -> 403 CSRF_FAILED.
        from fastapi import Request
        from app.deps import ApiError, verify_csrf_if_cookie_auth

        scope = {"type": "http", "method": "POST", "headers": [(b"cookie", b"ai_csrf_token=abc")], "query_string": b"", "path": "/"}
        with self.assertRaises(ApiError) as cm:
            verify_csrf_if_cookie_auth(Request(scope), used_cookie=True)
        self.assertEqual(cm.exception.status_code, 403)
        # bearer-token callers are not subject to CSRF
        verify_csrf_if_cookie_auth(Request(scope), used_cookie=False)

    def test_route_count_sanity(self):
        self.assertGreater(len(list(mutating_routes())), 30)


if __name__ == "__main__":
    unittest.main()
