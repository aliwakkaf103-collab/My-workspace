# B040: N+1 check on the conversations list endpoint

Date: 2026-12-05. Reviewer: docs lane (b7). Base: main @ fd9157f3. Same scratch-PG verification setup as `PG_INDEX_REVIEW_B039.md` (150k messages, deliberately skewed).

## Verdict: the N+1 is already fixed, one residual hot spot found

`GET /api/v1/conversations` (main.py around 2790) already batches: one page query plus two batched queries for the whole page (last message, unread count). The code comment documents the fix: "Three batched queries for the whole page instead of up to three per conversation (N+1: ~75 round trips at limit=100 against PostgreSQL)." No per-conversation Python-loop queries remain. Round trips: 3 per request regardless of page size. Good.

## Residual hot spot (verified): the last-message batch degrades on long conversations

The batched last-message query uses a correlated `MAX(sequence_no)` subquery per conversation. On a page of conversations that hold most of a tenant's messages (120k rows in 20 conversations):

- Current correlated-MAX form: Bitmap Heap Scan over 120,000 rows, filter removes 119,968, SubPlan loops 120,000 times. 421 ms.
- `DISTINCT ON` rewrite: Seq Scan + external merge sort. 95 ms. Better but still scans the tenant.
- LATERAL rewrite (per-conversation index-only descent): 0.265 ms - about 1500x faster than the current form, and its cost tracks the page size, not the tenant's message count.

```sql
SELECT x.conversation_id, x.content
FROM unnest(ARRAY[...]::uuid[]) AS page(conversation_id)
CROSS JOIN LATERAL (
  SELECT m.conversation_id, m.content
  FROM messages m
  WHERE m.tenant_id = %(tenant)s AND m.conversation_id = page.conversation_id
  ORDER BY m.sequence_no DESC
  LIMIT 1
) x;
```

Single-conversation probe shows why: the correlated MAX does a Bitmap Heap Scan of the whole conversation (26.8 ms at 6k rows, filter removes 5,960) while `ORDER BY sequence_no DESC LIMIT 1` is a plain Index Scan Backward (0.05 ms).

Caveats for whoever implements (API code, not this lane):

1. `unnest(...::uuid[])` and LATERAL are PostgreSQL-only. db.py is dual-dialect (SQLite for dev/tests), so the rewrite needs a dialect branch - keep the current form for SQLite.
2. Real tenants have more, shorter conversations than the synthetic worst case, so production impact today is likely far below 421 ms. The fix is still worthwhile: the current plan's cost grows with total tenant messages, the LATERAL plan's does not.

## Unread-count batch: acceptable as-is

The grouped unread join (`conversation_reads` + COUNT) scans each paged conversation's rows via `idx_messages_tenant_conv_seq`. Cost is O(total messages in the page's conversations) with no per-row subplan; fine at realistic sizes. Revisit only if conversations routinely exceed tens of thousands of messages.
