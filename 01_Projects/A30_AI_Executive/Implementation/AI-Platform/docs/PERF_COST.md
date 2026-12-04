# Performance and free-tier cost review (2026-12-04)

Branch `b7/perf`. Measured locally, not on production. Numbers marked "estimate" are not measured.

## N+1 and slow endpoints
Profiled 23 GET endpoints on a seeded DB with 5 and then 60 rows of each kind. Query count per request
is constant (1 to 4) between 5 and 60 rows, so no N+1. Latency is 4 to 8 ms on SQLite.
SQLite does not show Postgres plan problems, so this says nothing about index use at scale.

## Indexes (Postgres 16, migrated to 0037)
Every list endpoint has a `(tenant_id, <time> DESC)` style index. Two were exact duplicates of a UNIQUE
constraint index and are dropped by migration 0038:
- `idx_messages_tenant_conv_seq` (same as the messages unique key)
- `idx_idempotency_tenant_key` (same as the idempotency unique key)
Saves write cost and storage on every message and idempotent request. Downgrade recreates them.
Not done: EXPLAIN on realistic row counts (only small local data was used).

## Worker idle polling (the main cost lever)
The worker runs inside the API service. Each cycle makes per-tenant queries. Measured query count per
cycle (pending tasks + outbox + stale heartbeat), SQLite, with T tenants: T=1: 18, T=20: 113, T=100: 513.
So roughly 5 queries per tenant per cycle plus a few fixed. When idle it sleeps 5 s growing to 60 s.
Effect: while the Render API is awake, the DB is touched at least every 60 s, so Neon never reaches
its 5-minute scale-to-zero. Estimate: 0.25 CU x 24 h = 6 CU-h/day, about 180 CU-h/month if always awake,
against the 100 CU-h free cap. Render Free sleeps after 15 min without traffic, which limits this, but
the daily 05:23 UTC uptime monitor and any traffic wake it. Compute size and real usage were not checked.
Option (not applied, owner/lead decision): raise WORKER_IDLE_MAX_SECONDS to 300+ so Neon can sleep between
bursts. Cost: queued tasks may wait up to that long when idle. Check Neon console "Usage" for real CU-hours first.

## Free-tier limits (sources)
- Neon Free: 100 CU-h per project per month, scale to zero after 5 min idle, 1 GB storage, 5 GB egress,
  6 h restore window. https://neon.com/faqs/free-plan-limits-and-quotas , https://neon.com/docs/introduction/plans
- Render Free web: sleeps after 15 min idle, about 1 min cold start, 750 instance hours per month,
  512 MB RAM, ephemeral disk. https://render.com/docs/free
- Render Free Postgres expires 30 days after creation (old DB, already suspended).

## Remaining items
1. Check Neon "Usage" for real CU-hours and storage before changing polling.
2. EXPLAIN ANALYZE on messages, memory search and audit lists with 100k+ rows.
3. Decide on WORKER_IDLE_MAX_SECONDS (above).
4. Cold start of about 1 min after sleep: the web app should show a "waking up" state (not checked here).
