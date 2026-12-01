from __future__ import annotations

import asyncio
import os
from typing import Any, Awaitable, Callable
from urllib.parse import urlparse
from uuid import UUID

import nats
from nats.errors import TimeoutError as NatsTimeoutError
from nats.js.api import AckPolicy, ConsumerConfig, RetentionPolicy, StorageType, StreamConfig

from app.observability import log_event, metrics


class NatsJetStreamEventBus:
    """Durable internal event transport with an explicit-ack pull consumer."""

    def __init__(
        self,
        url: str | None = None,
        *,
        stream_name: str = "A30_EVENTS",
        subject_prefix: str = "a30.events",
        consumer_name: str = "a30-outbox-inbox-v1",
        require_tls: bool = False,
    ) -> None:
        self.url = (url or os.getenv("NATS_URL", "")).strip()
        self.stream_name = stream_name
        self.subject_prefix = subject_prefix
        self.subject_wildcard = f"{subject_prefix}.*"
        self.consumer_name = consumer_name
        self.require_tls = require_tls
        self.stream_max_bytes = int(os.getenv("NATS_STREAM_MAX_BYTES", str(512 * 1024 * 1024)))
        self.stream_max_age = float(os.getenv("NATS_STREAM_MAX_AGE_SECONDS", "604800"))
        self.stream_max_messages = int(os.getenv("NATS_STREAM_MAX_MESSAGES", "1000000"))
        self.stream_max_message_size = int(os.getenv("NATS_STREAM_MAX_MESSAGE_SIZE", str(1024 * 1024)))
        if min(self.stream_max_bytes, self.stream_max_age, self.stream_max_messages, self.stream_max_message_size) <= 0:
            raise ValueError("NATS JetStream capacity limits must all be positive finite values")
        self._nc: Any | None = None
        self._js: Any | None = None
        self._sub: Any | None = None

    @property
    def configured(self) -> bool:
        return bool(self.url)

    @property
    def connected(self) -> bool:
        return bool(self._nc is not None and self._nc.is_connected)

    def _auth_options(self) -> dict[str, str]:
        parsed_url = urlparse(self.url)
        if parsed_url.username is not None or parsed_url.password is not None:
            raise RuntimeError("Do not embed NATS credentials in NATS_URL; use NATS_USER/NATS_PASSWORD or NATS_TOKEN")

        user = os.getenv("NATS_USER", "").strip()
        password_value = os.getenv("NATS_PASSWORD", "")
        password = password_value if password_value.strip() else ""
        token = os.getenv("NATS_TOKEN", "").strip()

        has_user_password = bool(user or password)
        if has_user_password and not (user and password):
            raise RuntimeError("NATS_USER and NATS_PASSWORD must be configured together")
        if has_user_password and token:
            raise RuntimeError("Configure only one NATS authentication method")
        if self.require_tls and not (has_user_password or token):
            raise RuntimeError("Production NATS authentication is required; configure NATS_USER/NATS_PASSWORD or NATS_TOKEN")

        if has_user_password:
            return {"user": user, "password": password}
        if token:
            return {"token": token}
        return {}

    async def connect(self, *, create_stream: bool = False) -> None:
        if not self.configured:
            raise RuntimeError("NATS_URL is not configured")
        if self.require_tls and not self.url.startswith("tls://"):
            raise RuntimeError("Production NATS_URL must use tls://")
        if self.connected:
            return

        try:
            auth_options = self._auth_options()
            self._nc = await nats.connect(
                self.url,
                connect_timeout=2,
                max_reconnect_attempts=1,
                reconnect_time_wait=1,
                **auth_options,
            )
            self._js = self._nc.jetstream()
            try:
                info = await self._js.stream_info(self.stream_name)
            except Exception:
                if not create_stream:
                    raise RuntimeError("Required NATS JetStream stream is not provisioned")
                await self._js.add_stream(
                    config=StreamConfig(
                        name=self.stream_name,
                        subjects=[self.subject_wildcard],
                        retention=RetentionPolicy.LIMITS,
                        storage=StorageType.FILE,
                        max_bytes=self.stream_max_bytes,
                        max_age=self.stream_max_age,
                        max_msgs=self.stream_max_messages,
                        max_msg_size=self.stream_max_message_size,
                        duplicate_window=120,
                    )
                )
            else:
                subjects = list(info.config.subjects or [])
                if self.subject_wildcard not in subjects:
                    raise RuntimeError("NATS JetStream stream does not include the A30 tenant event subject")
                if info.config.storage != StorageType.FILE:
                    raise RuntimeError("NATS JetStream event stream must use file storage")
                if info.config.retention != RetentionPolicy.LIMITS:
                    raise RuntimeError("NATS JetStream event stream must use limits retention")
                if info.config.max_bytes <= 0:
                    raise RuntimeError("NATS JetStream event stream must have a finite max_bytes limit")
                if info.config.max_bytes > self.stream_max_bytes:
                    raise RuntimeError("NATS JetStream event stream max_bytes exceeds the configured budget")
                if info.config.max_age <= 0:
                    raise RuntimeError("NATS JetStream event stream must have a finite max_age limit")
                if info.config.max_age > self.stream_max_age:
                    raise RuntimeError("NATS JetStream event stream max_age exceeds the configured retention window")
                if info.config.max_msgs <= 0:
                    raise RuntimeError("NATS JetStream event stream must have a finite max_msgs limit")
                if info.config.max_msgs > self.stream_max_messages:
                    raise RuntimeError("NATS JetStream event stream max_msgs exceeds the configured budget")
                if info.config.max_msg_size <= 0:
                    raise RuntimeError("NATS JetStream event stream must have a finite max_msg_size limit")
                if info.config.max_msg_size > self.stream_max_message_size:
                    raise RuntimeError("NATS JetStream event stream max_msg_size exceeds the configured limit")
            self._sub = None
        except Exception:
            await self.close()
            raise

    async def publish_event(
        self,
        *,
        tenant_id: str,
        event_id: str,
        event_type: str,
        payload_json: str,
    ) -> str:
        if not self.connected or self._js is None:
            raise RuntimeError("NATS JetStream is not connected")
        tenant_ref = str(UUID(tenant_id))
        event_ref = str(UUID(event_id))
        subject = f"{self.subject_prefix}.{tenant_ref}"
        acknowledgement = await self._js.publish(
            subject,
            payload_json.encode("utf-8"),
            headers={
                "Nats-Msg-Id": event_ref,
                "A30-Event-Type": event_type,
            },
            timeout=3,
        )
        return f"{acknowledgement.stream}:{acknowledgement.seq}"

    async def consume_batch(
        self,
        handler: Callable[[Any], Awaitable[None]],
        *,
        limit: int = 10,
        dead_letter_handler: Callable[[Any, Exception, int], Awaitable[None]] | None = None,
        max_delivery_attempts: int = 5,
    ) -> int:
        if not self.connected or self._js is None:
            return 0
        if self._sub is None:
            self._sub = await self._js.pull_subscribe(
                self.subject_wildcard,
                durable=self.consumer_name,
                stream=self.stream_name,
                config=ConsumerConfig(
                    durable_name=self.consumer_name,
                    filter_subject=self.subject_wildcard,
                    ack_policy=AckPolicy.EXPLICIT,
                    ack_wait=60,
                    max_deliver=-1,
                ),
            )

        try:
            messages = await self._sub.fetch(batch=max(1, min(limit, 100)), timeout=0.5)
        except (asyncio.TimeoutError, NatsTimeoutError):
            return 0

        consumed = 0
        for message in messages:
            try:
                await handler(message)
            except Exception as exc:
                metadata = getattr(message, "metadata", None)
                try:
                    delivery_count = max(1, int(getattr(metadata, "num_delivered", 1) or 1))
                except (TypeError, ValueError):
                    delivery_count = 1

                if dead_letter_handler is not None and delivery_count >= max(1, int(max_delivery_attempts)):
                    try:
                        await dead_letter_handler(message, exc, delivery_count)
                        # The dead-letter record must commit before the source message is acknowledged.
                        await message.ack()
                        consumed += 1
                        metrics.inc("outbox.dead_lettered")
                        log_event(
                            "outbox.dead_lettered",
                            subject=str(message.subject),
                            error_type=type(exc).__name__,
                            delivery_count=delivery_count,
                        )
                    except Exception as dead_letter_exc:
                        log_event(
                            "outbox.dead_letter_failed",
                            subject=str(message.subject),
                            error_type=type(dead_letter_exc).__name__,
                        )
                        metrics.inc("outbox.dead_letter_errors")
                        try:
                            await message.nak()
                        except Exception:
                            # If the NAK cannot reach the broker, JetStream redelivers after ack_wait.
                            pass
                    continue

                log_event(
                    "outbox.consumer_failed",
                    subject=str(message.subject),
                    error_type=type(exc).__name__,
                    delivery_count=delivery_count,
                )
                metrics.inc("outbox.consume_errors")
                try:
                    await message.nak()
                except Exception:
                    # If the NAK cannot reach the broker, JetStream redelivers after ack_wait.
                    pass
                continue

            # The handler commits the tenant-scoped inbox receipt before this broker acknowledgement.
            await message.ack()
            consumed += 1
            metrics.inc("outbox.consumed")
        return consumed

    async def close(self) -> None:
        if self._nc is not None:
            try:
                if self._sub is not None:
                    try:
                        await self._sub.unsubscribe()
                    except Exception:
                        pass
                if self._nc.is_connected:
                    try:
                        await self._nc.drain()
                    except Exception:
                        # A pull subscription can outlive the drain window; force-close after stopping delivery.
                        await self._nc.close()
                else:
                    await self._nc.close()
            finally:
                self._nc = None
                self._js = None
                self._sub = None
