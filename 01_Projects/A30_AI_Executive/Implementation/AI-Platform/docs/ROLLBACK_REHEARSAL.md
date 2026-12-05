# Rollback rehearsal (checklist, not yet executed)

Purpose: practice `OPERATIONS_RUNBOOK.md` section 3 on a quiet day. This file records the steps and the evidence to capture. It has NOT been rehearsed; do not read it as proof that rollback works.

Preconditions: lead agrees; no deploy in progress; a known-good commit id is written down; no migration was applied since that commit (if one was, stop: fix forward or restore from backup).

1. Note the current deployed commit from the owner health card.
2. In the hosting dashboard open the API service deploy list and pick the previous deploy. Write its commit id.
3. Redeploy that deploy. Record the start time.
4. Poll `/api/v1/readyz` until ready (cold start can take up to a minute). Record the time.
5. Compare the health card commit with the id from step 2.
6. Log in with the qa account, open the chat, send one message, and confirm a reply.
7. Roll forward again the same way. Record the times and the final commit.
8. Write the result (times, commit ids, problems) in `AI_STATE.md` with the date and method.

Static web has its own deploy list; repeat steps 2-5 there if the bad change was web-side.
