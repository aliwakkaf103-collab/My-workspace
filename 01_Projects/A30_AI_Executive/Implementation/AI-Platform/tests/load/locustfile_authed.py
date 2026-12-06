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


class AuthedReader(HttpUser):
    wait_time = between(0.5, 2)

    def on_start(self):
        r = self.client.post("/api/v1/auth/session", json={"email": os.environ["LOAD_EMAIL"], "password": os.environ["LOAD_PASSWORD"]}, name="login")
        token = (r.json().get("data") or {}).get("access_token") if r.status_code == 200 else None
        self.hdr = {"Authorization": f"Bearer {token}"} if token else {}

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
