from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID, uuid4

from app.db import DBConnection
from contracts import CloudEvent


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def utc_after(hours: int = 24) -> str:
    return (datetime.now(timezone.utc) + timedelta(hours=hours)).isoformat().replace("+00:00", "Z")


def dump_model(model: Any) -> dict[str, Any]:
    if hasattr(model, "model_dump"):
        return model.model_dump()
    return model.dict()


def dump_model_json(model: Any) -> str:
    if hasattr(model, "model_dump_json"):
        return model.model_dump_json()
    return model.json()


def parse_json_field(value: Any, default: Any = None) -> Any:
    if value is None:
        return {} if default is None else default
    if isinstance(value, (dict, list)):
        return value
    return json.loads(value)


def hash_payload(payload: Any) -> str:
    serialized = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def record_audit_event(
    conn: DBConnection,
    *,
    tenant_id: str,
    actor_type: str,
    actor_id: str | None,
    action: str,
    resource_type: str,
    resource_id: str | None,
    outcome: str,
    correlation_id: str | None = None,
    trace_id: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> str:
    event_id = str(uuid4())
    if resource_id is not None:
        try:
            resource_id = str(UUID(str(resource_id)))
        except (ValueError, AttributeError):
            # audit_events.resource_id is a UUID column; keep non-UUID identifiers (for example tool names) in metadata.
            metadata = {**(metadata or {}), "resource_ref": str(resource_id)}
            resource_id = None
    conn.execute(
        """
        INSERT INTO audit_events
            (id, tenant_id, actor_type, actor_id, action, resource_type, resource_id, outcome, correlation_id, trace_id, metadata, occurred_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            event_id,
            tenant_id,
            actor_type,
            actor_id,
            action,
            resource_type,
            resource_id,
            outcome,
            correlation_id,
            trace_id,
            json.dumps(metadata or {}, ensure_ascii=False),
            utc_now(),
        ),
    )
    return event_id


def enqueue_outbox_event(
    conn: DBConnection,
    *,
    tenant_id: str,
    source: str,
    event_type: str,
    aggregate_type: str,
    aggregate_id: str,
    correlation_id: str,
    data: dict[str, Any],
    aggregate_version: int = 1,
) -> str:
    event = CloudEvent(
        source=source,
        type=event_type,
        subject=f"{aggregate_type}/{aggregate_id}",
        tenantid=tenant_id,
        correlationid=correlation_id,
        data=data,
    )
    now = utc_now()
    conn.execute(
        """
        INSERT INTO outbox_events
            (id, tenant_id, event_type, aggregate_type, aggregate_id, aggregate_version, correlation_id, payload, attempts, next_attempt_at, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?)
        """,
        (
            event.id,
            tenant_id,
            event_type,
            aggregate_type,
            aggregate_id,
            aggregate_version,
            correlation_id,
            dump_model_json(event),
            now,
            now,
        ),
    )
    return event.id


def acknowledge_outbox_event(conn: DBConnection, *, tenant_id: str, event_id: str) -> bool:
    """Persist a consumer acknowledgement after its idempotent event handler succeeds.

    Outbox delivery is at-least-once. Consumers must deduplicate by the stable event ID
    and call this only after completing their durable handling successfully.
    """
    result = conn.execute(
        """
        UPDATE outbox_events
        SET consumer_acknowledged_at = ?, last_error = NULL
        WHERE id = ? AND tenant_id = ?
          AND consumer_acknowledged_at IS NULL AND dead_lettered_at IS NULL
        """,
        (utc_now(), event_id, tenant_id),
    )
    return result.rowcount == 1


def record_inbox_event(
    conn: DBConnection,
    *,
    consumer_name: str,
    tenant_id: str,
    event_id: str,
    event_type: str,
    source: str,
    subject: str,
    correlation_id: str,
    payload_json: str,
) -> bool:
    """Persist an idempotent tenant-scoped event receipt before acknowledging the broker."""
    result = conn.execute(
        """
        INSERT INTO inbox_events
            (consumer_name, event_id, tenant_id, event_type, source, subject, correlation_id, payload, received_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT (consumer_name, tenant_id, event_id) DO NOTHING
        """,
        (
            consumer_name,
            event_id,
            tenant_id,
            event_type,
            source,
            subject,
            correlation_id,
            payload_json,
            utc_now(),
        ),
    )
    return result.rowcount == 1


def record_dead_letter_event(
    conn: DBConnection,
    *,
    consumer_name: str,
    tenant_id: str,
    dedupe_key: str,
    event_id: str | None,
    event_type: str,
    subject: str,
    payload_text: str,
    payload_sha256: str,
    error_type: str,
    delivery_count: int,
) -> bool:
    """Persist a failed event for privileged review without exposing it to the app role."""
    result = conn.execute(
        """
        INSERT INTO event_dead_letters
            (consumer_name, tenant_id, dedupe_key, event_id, event_type, subject, payload,
             payload_sha256, error_type, delivery_count, dead_lettered_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT (consumer_name, tenant_id, dedupe_key) DO NOTHING
        """,
        (
            consumer_name,
            tenant_id,
            dedupe_key,
            event_id,
            event_type,
            subject,
            payload_text,
            payload_sha256,
            error_type,
            max(1, int(delivery_count)),
            utc_now(),
        ),
    )
    return result.rowcount == 1


def get_idempotency_record(
    conn: DBConnection,
    *,
    tenant_id: str,
    idempotency_key: str,
) -> Any | None:
    return conn.execute(
        "SELECT * FROM idempotency_records WHERE tenant_id = ? AND idempotency_key = ?",
        (tenant_id, idempotency_key),
    ).fetchone()


def save_idempotency_record(
    conn: DBConnection,
    *,
    tenant_id: str,
    idempotency_key: str,
    method: str,
    path: str,
    request_hash: str,
    response_status: int,
    response_body: dict[str, Any],
) -> None:
    conn.execute(
        """
        INSERT INTO idempotency_records
            (id, tenant_id, idempotency_key, method, path, request_hash, response_status, response_body, expires_at, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            str(uuid4()),
            tenant_id,
            idempotency_key,
            method,
            path,
            request_hash,
            response_status,
            json.dumps(response_body, ensure_ascii=False),
            utc_after(24),
            utc_now(),
        ),
    )
