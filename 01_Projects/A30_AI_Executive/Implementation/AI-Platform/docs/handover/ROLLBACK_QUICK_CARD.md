# Rollback quick card — undo a bad deploy

One page for the owner. Full detail: `docs/ROLLBACK_REHEARSAL.md`
(checklist) and `docs/OPERATIONS_RUNBOOK.md` §3 ("Roll back to a previous
deploy"). This card has NOT been rehearsed end to end; do not read it as
proof that rollback works. Source: `docs/ROLLBACK_REHEARSAL.md` header.

## Before you start

- The lead agrees, no deploy is in progress, and you have written down a
  known-good commit id.
  Source: `docs/ROLLBACK_REHEARSAL.md`, preconditions.
- **Stop here if a migration was applied since that commit.** A rollback
  does not undo migrations. Fix forward, or restore from backup
  (`docs/handover/RESTORE_QUICK_CARD.md`) and then redeploy the good build.
  Source: `docs/ROLLBACK_REHEARSAL.md`, preconditions;
  `docs/OPERATIONS_RUNBOOK.md` §3 step 5.
- A push to `main` does not deploy by itself (observed 2026-12-04). The
  agent that merges starts the deploy after the checks pass.
  Source: `docs/OPERATIONS_RUNBOOK.md` §2.1.

## Roll back the API

1. Note the current deployed commit from the owner health card
   (`GET /api/v1/admin/health`, owner session).
   Source: `docs/ROLLBACK_REHEARSAL.md` step 1;
   `docs/OPERATIONS_RUNBOOK.md` §1 step 3.
2. In the hosting dashboard, open the API service deploy list and pick the
   previous deploy. Write down its commit id.
   Source: `docs/ROLLBACK_REHEARSAL.md` step 2;
   `docs/OPERATIONS_RUNBOOK.md` §3 steps 1–2.
3. Use the provider's "redeploy this deploy" action on it. Record the start
   time.
   Source: `docs/ROLLBACK_REHEARSAL.md` step 3;
   `docs/OPERATIONS_RUNBOOK.md` §3 step 3.
4. Poll `/api/v1/readyz` until ready. Cold start can take up to a minute on
   the free plan. Record the time.
   Source: `docs/ROLLBACK_REHEARSAL.md` step 4;
   `docs/OPERATIONS_RUNBOOK.md` §1 step 1.
5. Compare the health card commit with the id from step 2. They must match.
   Source: `docs/ROLLBACK_REHEARSAL.md` step 5.
6. Sign in with the qa account, open the chat, send one message, and confirm
   a reply.
   Source: `docs/ROLLBACK_REHEARSAL.md` step 6.

## Roll back the web app

The static web app has its own deploy list. If the bad change was web-side,
repeat steps 2–5 there.
Source: `docs/ROLLBACK_REHEARSAL.md`;
`docs/OPERATIONS_RUNBOOK.md` §3 step 3.

## Roll forward again

Roll forward the same way (redeploy the good deploy), record the times and
the final commit, and write the result — times, commit ids, problems — in
`01_Projects/A30_AI_Executive/AI_STATE.md` with the date and method.
Source: `docs/ROLLBACK_REHEARSAL.md` steps 7–8.

## Alternative: fix by revert

`git revert` the offending commit on a branch and merge it; the deploy must
then be triggered (a push to `main` alone does not start one). Prefer this
when the previous deploy is too old. Only the lead agent merges.
Source: `docs/OPERATIONS_RUNBOOK.md` §3 step 6;
`01_Projects/A30_AI_Executive/AI_STATE.md` (lead is the only merger).

## Review notes (2026-12-05)

- This card is a summary of the rehearsal checklist, which states it has
  NOT been rehearsed. No rollback has been proven on the live service in
  this task; do not claim otherwise.
- "Owner health card" is the owner-session `GET /api/v1/admin/health`
  check (`docs/OPERATIONS_RUNBOOK.md` §1 step 3); the runbook also calls it
  "the health page" (§2.1).
- The qa account is attested in `01_Projects/A30_AI_Executive/AI_STATE.md`
  ("probed on the deployed build with a qa account"); its credentials live
  in the owner's password manager, not in the repo.
- No Arabic wording in this file; `apps/web/src/i18n/arCopy.test.ts` was
  read first per protocol (tanwin-then-alef, `sfStep2` has no "(manifest)").
