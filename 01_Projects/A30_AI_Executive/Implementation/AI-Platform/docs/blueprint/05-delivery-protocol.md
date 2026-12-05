# 05 Delivery protocol

How a patch gets from a builder to `main`. Matches section 11 of the M12 HANDOFF and the gate in `scripts/pre_push_gate.sh`.

## Roles

- **Builder:** writes a patch. Never merges, never deploys.
- **Parent (main agent):** forwards the patch and the report to the lead.
- **Lead:** gates, restructures if needed (for example migration numbers), merges, deploys.

## Steps

1. `git fetch`, then branch from the base the lead names. Default is current `origin/main`. Use a branch under your own prefix (for example `b7/<topic>`).
2. Commit in small steps. A migration is its own commit with no other change (03-contracts/data-models.md section 2). Tests may be a separate commit before the code.
3. Run the gate from `AI-Platform`: `bash scripts/pre_push_gate.sh`. It runs, in order (`scripts/pre_push_gate.sh`): `tsc --noEmit` and `vitest run` in `apps/web`, then `pytest tests/unit` in two halves, then prints `GATE_OK`. Docs-only patches still run it. Allow about four minutes.
4. Docs patches also pass `tests/unit/test_docs_b7.py` (it runs inside the gate): no email addresses, no secret-looking tokens, relative links resolve.
5. If you add a migration, run `python scripts/migration_dryrun_check.py` after rebasing.
6. Make the patch file first: `git format-patch <base>..HEAD -o <dir>`. Then check it applies with `git am` on a clean checkout of the base.
7. Send the patch as a file attachment with a short report (below). A path in text is not a delivery.
8. If the base moves, rebase and re-run the gate before resending. A patch gated on an old base is not gated.

## Report contents

- Base commit and patch file name.
- Gate result: pass or fail, and the failing test names if any.
- What changed, in two to five lines.
- Proof level per claim: unit test, emulator, live probe, real device, or none.
- A "not verified" list.
- Shared files touched and why (see [06-independence-matrix.md](06-independence-matrix.md)).
- Any migration number or registration line you need from the lead.

## Rules

- One patch per piece. Do not bundle unrelated pieces.
- A failing gate is fixed or reported with the cause. Do not weaken a test to pass.
- No secrets, tokens or personal data in the patch or the report ([00-ground-rules.md](00-ground-rules.md)).
- Anything that needs the owner (phone, domain, Telegram, quotas) is listed as a blocker, not simulated.

## Not verified

- The patch-forwarding path through the parent is described from how current patches travel, not from a written spec in the repo. `docs/BACKLOG_PROCESS.md` describes batches of 25 and 50 and a rollback point; this page does not restate them.
