# Contract: events, outbox and task queue

Shared contract for M1 to M12. Read at base `origin/main` `b59ecd23`. Function names are the anchor; line numbers drift.

## 1. Outbox: how an event is emitted

`enqueue_outbox_event` (`apps/api/app/helpers.py`) inserts a row into `outbox_events` with a CloudEvent payload. The model is `CloudEvent` in `packages/contracts/contracts/__init__.py`:

| Field | Meaning |
|---|---|
| `specversion` | `1.0` |
| `id` | unique event id |
| `source` | emitting area, for example `ai.tasks` |
| `type` | `<noun>.<verb>.v1` |
| `subject` | the entity id |
| `time` | event time |
| `tenantid` | owning tenant |
| `correlationid` | links events of one flow |
| `datacontenttype` | content type of `data` |
| `data` | event body |

Contract: emit the event in the same database transaction as the state change it describes, so both commit or neither does.

## 2. Event types in code at this base

| Type | Source |
|---|---|
| `agent.state_changed.v1` | `ai.agents` |
| `task.created.v1`, `task.planned.v1` | `ai.tasks` |
| `task.completed.v1` | task completion path |
| `task.<aborted_status>.v1` | task abort path, one type per aborted status |
| `approval.requested.v1` | `ai.policies` |
| `approval.decided.v1` | `ai.approvals` |
| `memory.candidate_created.v1`, `memory.auto_curated.v1` | `ai.memory` |

Rules for a new event: name `<noun>.<verb>.v1`; never change the `data` shape of a published version, add `.v2` instead (confirmed by the lead); list it in the milestone HANDOFF under interface contracts; carry no secrets or message text beyond what the consumer needs.

## 3. Dispatch

`dispatch_outbox_events` (`apps/worker/worker/main.py`) takes up to 50 unpublished rows per tenant (`published_at IS NULL` and `next_attempt_at <= now`).

- Broker publish succeeds: sets `published_at`.
- No broker and the broker is not required: marks rows published locally.
- Otherwise: schedules a retry with backoff and records `last_error` as `redis_broker_unavailable`.

Backoff is `compute_backoff_seconds` in `apps/worker/worker/queue.py` (base 2 seconds, cap 120, plus jitter).

## 4. Redis task queue

`RedisTaskQueue` in `apps/worker/worker/queue.py`. All keys are per tenant:

| Key | Use |
|---|---|
| `ai:queue:{tenant}:tasks` | sorted set of queued tasks, priority as score (`enqueue_task`, `dequeue_task`) |
| `ai:dedup:{tenant}:{task}` | dedup marker with a 3600 second TTL |
| `ai:queue:tenants` | set of tenants that have queued work |
| `ai:dlq:{tenant}:tasks` | dead-letter list (`push_dlq`, `list_dlq`) |
| `ai:events:{tenant}` | event stream (`publish_event`) |
| `ai:worker:heartbeat` | worker liveness (`record_worker_heartbeat`) |

Contract: a new key keeps the `ai:<area>:{tenant}:...` shape, and no code reads or writes another tenant's key.

## 5. Worker loop

`run_forever` (`apps/worker/worker/main.py`) repeatedly runs `process_pending_tasks`, `dispatch_outbox_events`, `check_stale_agent_heartbeats`, and the retention and credential sweeps. Work that must run in the background joins this loop; it does not start its own process.

## 6. When the worker is off

With `A30_WORKER_DISABLED` set, the API runs alone (`docs/ENV_VARS_REFERENCE.md`, `docs/PROJECT_STATUS.md`). Nothing consumes the outbox or the queue, so events stay unpublished and queued tasks do not run. Any feature built on events must say what the user sees in that mode, and its tests must not assume dispatch happened.

## 7. Related tables and modules

`outbox_events`, `agent_messages` and `supervisor_findings` (see [data-models.md](data-models.md)). `docs/dev/worker/stale_recovery.md` documents a stale-recovery module that is not wired in at this base (per that page; not re-checked).

## Not verified

Not run against Redis or Postgres. The task-completion and abort emitters and the `task.<aborted_status>` set were not enumerated. The `datacontenttype` and `data` semantics beyond the model fields were not read. The versioning rule in section 2 was confirmed by the lead on 2026-12-05.
