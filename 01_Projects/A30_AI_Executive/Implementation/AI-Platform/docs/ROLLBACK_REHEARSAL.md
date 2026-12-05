# Rollback rehearsal (checklist, not yet executed)

Purpose: practice `OPERATIONS_RUNBOOK.md` section 3 ("Roll back to a previous deploy") on a quiet day. This file records the steps and the evidence to capture. It has NOT been rehearsed; do not read it as proof that rollback works.

Preconditions: lead agrees; no deploy in progress; a known-good commit id is written down; no migration was applied since that commit (if one was, stop: fix forward or restore from backup — runbook §3 step 5).

1. Note the current deployed commit from the owner health card (see runbook §1 step 3 for the owner health check).
2. In the hosting dashboard open the API service deploy list and pick the previous deploy. Write its commit id.
3. Redeploy that deploy. Record the start time.
4. Poll `/api/v1/readyz` until ready (cold start can take up to a minute; runbook §1). Record the time.
5. Compare the health card commit with the id from step 2.
6. Log in with the qa account, open the chat, send one message, and confirm a reply.
7. Roll forward again the same way. Record the times and the final commit.
8. Write the result (times, commit ids, problems) in `01_Projects/A30_AI_Executive/AI_STATE.md` with the date and method.

Static web has its own deploy list; repeat steps 2-5 there if the bad change was web-side.

## Review notes (2026-12-05)

- Checked live at base commit 68c3855: `OPERATIONS_RUNBOOK.md` §3 exists ("Roll back to a previous deploy") and matches steps 2-5 and 7; §1 confirms `/api/v1/readyz` expects HTTP 200 with a ready status and that the first request can take up to a minute on the free plan. Live `/api/v1/readyz` returned HTTP 200 on 2026-12-05.
- `AI_STATE.md` verified live at `01_Projects/A30_AI_Executive/AI_STATE.md` (HTTP 200 at 68c3855); no `AI_STATE.md` exists under `Implementation/AI-Platform/` or `Implementation/AI-Platform/docs/` (both HTTP 404) — step 8 now names the repo-relative path.
- "Owner health card": the term does not appear verbatim in the runbook; step 1 now points to runbook §1 step 3 (owner-session snapshot, `GET /api/v1/admin/health`) and §2.1 (the health page shows the deployed version).
- Qa account: the concept is attested in `AI_STATE.md` ("probed on the deployed build with a qa account"); the account/credentials themselves were not checked — private values live in the owner's password manager per the runbook intro, out of scope for this review.
- No Arabic in this file; `apps/web/src/i18n/arCopy.test.ts` was read first per protocol (tanwin-then-alef ًا, never اً; sfStep2 has no "(manifest)") — no Arabic wording decision arose.
- Steps and results unchanged; all facts, numbers and dates left as written. The file is identical at `main` and at 68c3855 (diff checked 2026-12-05).
