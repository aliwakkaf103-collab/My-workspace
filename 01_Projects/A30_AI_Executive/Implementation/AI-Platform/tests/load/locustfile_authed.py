"""Authenticated read profile (M12). Local or staging only; the guard refuses production hosts.

Needs LOAD_EMAIL and LOAD_PASSWORD in the environment (a seeded throwaway user in CI). Reads only.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from locust import HttpUser, between, events, task

sys.path.insert(0, str(Path(__file__).resolve().parent))
from target_guard import assert_safe_target  # noqa: E402


@events.init.add_listener
def _guard(environment, **_kwargs):
    if environment.host:
        assert_safe_target(environment.host)


_TOKEN: dict[str, str] = {}


@events.test_start.add_listener
def _login_once(environment, **_kwargs):
    """One login for the whole run: the login endpoint is rate limited by design."""
    import json
    import urllib.request

    req = urllib.request.Request(
        environment.host + "/api/v1/auth/session",
        data=json.dumps({"email": os.environ["LOAD_EMAIL"], "password": os.environ["LOAD_PASSWORD"]}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=20) as r:  # noqa: S310 - guarded loopback or staging host
        _TOKEN["t"] = json.loads(r.read())["data"]["access_token"]


class AuthedReader(HttpUser):
    wait_time = between(0.5, 2)

    def on_start(self):
        self.hdr = {"Authorization": f"Bearer {_TOKEN['t']}"}

    @task(4)
    def task_list(self):
        self.client.get("/api/v1/tasks", headers=self.hdr, name="tasks")

    @task(3)
    def soc_playbooks(self):
        self.client.get("/api/v1/soc/playbooks", headers=self.hdr, name="soc_playbooks")

    @task(2)
    def usage(self):
        self.client.get("/api/v1/usage/forecast", headers=self.hdr, name="usage_forecast")

    @task(1)
    def incidents(self):
        self.client.get("/api/v1/soc/incidents", headers=self.hdr, name="soc_incidents")
