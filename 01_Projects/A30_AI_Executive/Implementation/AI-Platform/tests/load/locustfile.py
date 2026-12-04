"""Read-only load profile for A30 (M12). Staging or local only.

Run (locust is MIT, install with `pip install locust`; it is not in requirements.txt):
  locust -f tests/load/locustfile.py --headless -u 10 -r 2 -t 60s --host http://127.0.0.1:8000

Only unauthenticated GETs on public endpoints. No accounts, no writes, no model calls.
The guard aborts the run if the host is a production host.
"""
from __future__ import annotations

import sys
from pathlib import Path

from locust import HttpUser, between, events, task

sys.path.insert(0, str(Path(__file__).resolve().parent))
from target_guard import assert_safe_target  # noqa: E402


@events.init.add_listener
def _guard(environment, **_kwargs):
    if environment.host:
        assert_safe_target(environment.host)


class PublicReader(HttpUser):
    wait_time = between(1, 3)

    @task(5)
    def livez(self):
        self.client.get("/api/v1/livez", name="livez")

    @task(3)
    def readyz(self):
        self.client.get("/api/v1/readyz", name="readyz")

    @task(2)
    def public_status(self):
        self.client.get("/api/v1/public/status", name="public_status")

    @task(1)
    def session_state(self):
        self.client.get("/api/v1/auth/session-state", name="session_state")
