from __future__ import annotations

import asyncio
import json
import os
import sys
import nats
from nats.js.api import RetentionPolicy, StorageType, StreamConfig
import unittest
from pathlib import Path
from uuid import uuid4

ROOT_DIR = Path(__file__).resolve().parents[2]
for package in ("apps/api", "apps/worker"):
    package_path = str(ROOT_DIR / package)
    if package_path not in sys.path:
        sys.path.insert(0, package_path)

from worker.event_bus import NatsJetStreamEventBus


@unittest.skipUnless(os.getenv("NATS_URL"), "NATS_URL not configured")
class TestNatsJetStreamEventBus(unittest.TestCase):
    def test_durable_pull_consumer_naks_failure_and_acks_after_success(self) -> None:
        async def scenario() -> None:
            suffix = uuid4().hex[:10]
            bus = NatsJetStreamEventBus(
                stream_name=f"A30_TEST_{suffix.upper()}",
                subject_prefix=f"a30.test.{suffix}",
                consumer_name=f"a30-test-{suffix}",
            )
            try:
                await bus.connect(create_stream=True)
                tenant_id = str(uuid4())
                event_id = str(uuid4())
                payload = {
                    "specversion": "1.0",
                    "id": event_id,
                    "source": "a30.test",
                    "type": "test.event.v1",
                    "subject": "test/1",
                    "tenantid": tenant_id,
                    "correlationid": str(uuid4()),
                    "data": {"safe": True},
                }
                await bus.publish_event(
                    tenant_id=tenant_id,
                    event_id=event_id,
                    event_type="test.event.v1",
                    payload_json=json.dumps(payload),
                )

                attempts = 0
                received: list[dict[str, object]] = []

                async def handle(message) -> None:
                    nonlocal attempts
                    attempts += 1
                    if attempts == 1:
                        raise RuntimeError("simulated handler failure")
                    received.append(json.loads(message.data.decode("utf-8")))

                first = await bus.consume_batch(handle, limit=1)
                second = await bus.consume_batch(handle, limit=1)
                third = await bus.consume_batch(handle, limit=1)
                self.assertEqual(first, 0)
                self.assertEqual(second, 1)
                self.assertEqual(third, 0)
                self.assertEqual(attempts, 2)
                self.assertEqual(received[0]["id"], event_id)
            finally:
                await bus.close()

        asyncio.run(scenario())


    def test_permanent_failure_is_dead_lettered_before_ack(self) -> None:
        async def scenario() -> None:
            suffix = uuid4().hex[:10]
            bus = NatsJetStreamEventBus(
                stream_name=f"A30_TEST_{suffix.upper()}",
                subject_prefix=f"a30.test.{suffix}",
                consumer_name=f"a30-test-{suffix}",
            )
            try:
                await bus.connect(create_stream=True)
                tenant_id = str(uuid4())
                event_id = str(uuid4())
                payload = {
                    "specversion": "1.0",
                    "id": event_id,
                    "source": "a30.test",
                    "type": "test.permanent-failure.v1",
                    "subject": "test/poison",
                    "tenantid": tenant_id,
                    "correlationid": str(uuid4()),
                    "data": {"safe": True},
                }
                await bus.publish_event(
                    tenant_id=tenant_id,
                    event_id=event_id,
                    event_type="test.permanent-failure.v1",
                    payload_json=json.dumps(payload),
                )

                attempts = 0
                dead_letters: list[tuple[str, int]] = []

                async def always_fail(message) -> None:
                    nonlocal attempts
                    attempts += 1
                    raise ValueError("simulated permanent handler failure")

                async def persist_dead_letter(message, error, delivery_count: int) -> None:
                    dead_letters.append((type(error).__name__, delivery_count))

                first = await bus.consume_batch(
                    always_fail, limit=1, dead_letter_handler=persist_dead_letter, max_delivery_attempts=2
                )
                second = await bus.consume_batch(
                    always_fail, limit=1, dead_letter_handler=persist_dead_letter, max_delivery_attempts=2
                )
                third = await bus.consume_batch(
                    always_fail, limit=1, dead_letter_handler=persist_dead_letter, max_delivery_attempts=2
                )
                self.assertEqual(first, 0)
                self.assertEqual(second, 1)
                self.assertEqual(third, 0)
                self.assertEqual(attempts, 2)
                self.assertEqual(dead_letters, [("ValueError", 2)])
            finally:
                await bus.close()

        asyncio.run(scenario())


    def test_existing_stream_must_have_finite_capacity_limits(self) -> None:
        async def scenario() -> None:
            suffix = uuid4().hex[:10]
            stream_name = f"A30_UNBOUNDED_{suffix.upper()}"
            subject_prefix = f"a30.unbounded.{suffix}"
            nc = await nats.connect(os.environ["NATS_URL"])
            js = nc.jetstream()
            try:
                await js.add_stream(
                    config=StreamConfig(
                        name=stream_name,
                        subjects=[f"{subject_prefix}.*"],
                        storage=StorageType.FILE,
                        retention=RetentionPolicy.LIMITS,
                    )
                )
                bus = NatsJetStreamEventBus(stream_name=stream_name, subject_prefix=subject_prefix)
                try:
                    with self.assertRaisesRegex(RuntimeError, "finite max_bytes"):
                        await bus.connect(create_stream=False)
                finally:
                    await bus.close()
                    await js.delete_stream(stream_name)
            finally:
                await nc.close()

        asyncio.run(scenario())

    def test_existing_stream_must_use_file_storage_and_limits_retention(self) -> None:
        async def scenario() -> None:
            suffix = uuid4().hex[:10]
            nc = await nats.connect(os.environ["NATS_URL"])
            js = nc.jetstream()
            cases = [
                (f"A30_MEMORY_{suffix.upper()}", StorageType.MEMORY, RetentionPolicy.LIMITS, "file storage"),
                (f"A30_WORKQ_{suffix.upper()}", StorageType.FILE, RetentionPolicy.WORK_QUEUE, "limits retention"),
            ]
            try:
                for stream_name, storage, retention, expected_error in cases:
                    subject_prefix = f"a30.config.{suffix}.{stream_name.lower()}"
                    await js.add_stream(
                        config=StreamConfig(
                            name=stream_name,
                            subjects=[f"{subject_prefix}.*"],
                            storage=storage,
                            retention=retention,
                        )
                    )
                    bus = NatsJetStreamEventBus(
                        stream_name=stream_name,
                        subject_prefix=subject_prefix,
                        consumer_name=f"consumer-{suffix}",
                    )
                    try:
                        with self.assertRaisesRegex(RuntimeError, expected_error):
                            await bus.connect(create_stream=False)
                    finally:
                        await bus.close()
                        await js.delete_stream(stream_name)
            finally:
                await nc.close()

        asyncio.run(scenario())


if __name__ == "__main__":
    unittest.main()
