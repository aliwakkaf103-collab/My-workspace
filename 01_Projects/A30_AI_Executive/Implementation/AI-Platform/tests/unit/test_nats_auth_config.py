from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT_DIR = Path(__file__).resolve().parents[2]
worker_path = str(ROOT_DIR / "apps/worker")
if worker_path not in sys.path:
    sys.path.insert(0, worker_path)

from worker.event_bus import NatsJetStreamEventBus


class TestNatsAuthConfiguration(unittest.TestCase):
    def _environment(self, **overrides: str):
        values = {
            "NATS_USER": "",
            "NATS_PASSWORD": "",
            "NATS_TOKEN": "",
        }
        values.update(overrides)
        return patch.dict(os.environ, values, clear=False)

    def test_production_requires_authentication(self) -> None:
        bus = NatsJetStreamEventBus(url="tls://nats.example:4222", require_tls=True)
        with self._environment():
            with self.assertRaisesRegex(RuntimeError, "authentication is required"):
                bus._auth_options()

    def test_username_and_password_are_passed_as_a_pair(self) -> None:
        bus = NatsJetStreamEventBus(url="tls://nats.example:4222", require_tls=True)
        with self._environment(NATS_USER="a30-worker", NATS_PASSWORD="secret with spaces"):
            self.assertEqual(
                bus._auth_options(),
                {"user": "a30-worker", "password": "secret with spaces"},
            )

    def test_token_authentication_is_supported(self) -> None:
        bus = NatsJetStreamEventBus(url="tls://nats.example:4222", require_tls=True)
        with self._environment(NATS_TOKEN="opaque-token"):
            self.assertEqual(bus._auth_options(), {"token": "opaque-token"})

    def test_partial_or_multiple_authentication_methods_fail_closed(self) -> None:
        bus = NatsJetStreamEventBus(url="tls://nats.example:4222", require_tls=True)
        with self._environment(NATS_USER="a30-worker"):
            with self.assertRaisesRegex(RuntimeError, "configured together"):
                bus._auth_options()
        with self._environment(
            NATS_USER="a30-worker",
            NATS_PASSWORD="password",
            NATS_TOKEN="token",
        ):
            with self.assertRaisesRegex(RuntimeError, "only one"):
                bus._auth_options()

    def test_credentials_must_not_be_embedded_in_the_url(self) -> None:
        bus = NatsJetStreamEventBus(url="tls://user:password@nats.example:4222", require_tls=True)
        with self._environment(NATS_TOKEN="opaque-token"):
            with self.assertRaisesRegex(RuntimeError, "Do not embed NATS credentials"):
                bus._auth_options()

    def test_development_can_use_an_unauthenticated_local_server(self) -> None:
        bus = NatsJetStreamEventBus(url="nats://localhost:4222", require_tls=False)
        with self._environment():
            self.assertEqual(bus._auth_options(), {})


if __name__ == "__main__":
    unittest.main()
