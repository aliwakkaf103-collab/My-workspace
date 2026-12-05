# B039: messages-query index review (PostgreSQL)

Date: 2026-12-05. Reviewer: docs lane (b7). Base: main @ fd9157f3.

Verification environment: throwaway local PostgreSQL (pgserver wheel, PG16 lineage) with a synthetic `messages` table at 150,000 rows, skewed on purpose (20 conversations holding all rows, ~6k-7.5k messages each) to expose worst-case plans. NOT Neon. Anything marked "unverified" still needs a Neon scratch-branch run - never the production branch.

## What the code runs against `messages`

| Query | Source | Current plan |
| --- | --- | --- |
| Per-conversation history page (`WHERE tenant_id AND conversation_id ORDER BY sequence_no`) | main.py history load, auto_title.py | Index Scan Backward on `idx_messages_tenant_conv_seq`, 0.04 ms. Fine. |
| Max sequence per conversation (`COALESCE(MAX(sequence_no),0)`) | main.py:3751 send path | Index-only backward scan. Fine. |
| Batched last-message for the conversations list page | main.py:2799 | Degrades on long conversations - see B040 doc. |
| Tenant-wide 24h count (`WHERE created_at >= cutoff`, tenant via RLS) | main.py:1718 ops status | Parallel seq scan, 21-34 ms at 150k rows. |
| Conversation search (`content LIKE '%term%'`) | conv_search.py:107 | Seq scan. 0.05 ms on a common term (early LIMIT exit), 22.7 ms on a rare term at 150k rows. |

Existing index `idx_messages_tenant_conv_seq (tenant_id, conversation_id, sequence_no)` (migration 0038) covers the per-conversation paths well.

## Finding 1 (verified): 24h ops count lacks a supporting index

Before: Parallel Seq Scan, 34.0 ms. After adding:

```sql
CREATE INDEX IF NOT EXISTS idx_messages_tenant_created ON messages (tenant_id, created_at);
```

After: Index Only Scan, 4.7 ms (7x). The ops endpoint loops this per tenant, so the win multiplies with tenant count. For the production branch use `CREATE INDEX CONCURRENTLY` outside a transaction; the repo's alembic style is plain `CREATE INDEX IF NOT EXISTS` - pick one with the lead, CONCURRENTLY cannot run inside alembic's default transaction.

Priority: medium. The endpoint is ops-facing, not user-facing; add the index when convenient.

## Finding 2 (unverified, needs Neon scratch branch): pg_trgm for conversation search

`content LIKE '%term%'` cannot use the btree index. A rare term costs a full tenant scan (22.7 ms at 150k rows here; grows linearly). pg_trgm GIN is the standard fix:

```sql
CREATE EXTENSION IF NOT EXISTS pg_trgm;  -- Neon supports it
CREATE INDEX CONCURRENTLY idx_messages_content_trgm ON messages USING gin (content gin_trgm_ops);
```

pg_trgm was NOT available in the local verification environment, so this is proposal-grade only. Verify on a Neon scratch branch with realistic Arabic content (trigram behavior on Arabic text needs a sanity check on match quality), then decide. Note conv_search applies `sql_norm` to content; a plain trigram index on raw `content` only helps if the normalized expression is indexed instead - index the exact expression the query filters on.

## Not indexed on purpose

- `messages(created_at)` alone (no tenant prefix): every production query is tenant-scoped via RLS; a global created_at index would serve nothing.
