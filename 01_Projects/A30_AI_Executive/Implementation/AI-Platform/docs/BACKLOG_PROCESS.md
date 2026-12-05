# Backlog process (B001 to B110)

Standing order from the owner (voice 61280415, 2026-12-05 02:49): the A30 backlog must keep moving. The list lives in `BACKLOG.md` (owned by the lead).

## Lanes
Front 2 UI (B001-B030), Front 4 Performance (B031-B050), Front 1 Security (B051-B070), Tests and CI (B071-B090, lead), Front 3 Docs (B091-B110). Only the lead merges and deploys.

## Rules for a task
1. Work on a branch named `b7/...` (or the lane's prefix). Never push to main.
2. A task is done only when the patch includes a test and the gate passes (tsc, vitest, pytest). For docs the test is `tests/unit/test_docs_b7.py`.
3. Report: branch, commit, what changed, gate result, live proof if any. Never claim untested success.
4. Free tier only. No secrets in files, logs or messages.

## Counter
`done_total` counts finished tasks. At 25 the lead freezes, reviews, fixes and publishes. When a lane runs low, add real new tasks to the list instead of idling. Standing rule (owner's standing order, 2026-12-05): the backlog keeps 100 or more open items at all times; the proposed B111-B140 batch lives in `BACKLOG.md`.

## Review notes (2026-12-05)

Scope of this review: wording and consistency only. This file contains no
Arabic wording, so the arCopy.test.ts rules (tanwin-then-alef ًا; sfStep2 has
no "(manifest)") required no change. Checked live against main on
2026-12-05; each note names its checked source.

- Lane coverage: the title and lane table cover B001-B110 only; the
  B111-B140 batch in `BACKLOG.md` reuses the same five lanes but has no
  lane mapping here. Lead to confirm the same lanes apply or extend the
  table.
- Rule 1 staleness: "Work on a branch named `b7/...`" does not match
  current coordination, which uses `muse/<topic>` branches (this review's
  branch is `muse/backlog-doc-review`, per the lead's protocol). Lead to
  reconcile; not rewritten here.
- Rule 2 verified: `tests/unit/test_docs_b7.py` exists on live main.
- Consistency question: "The list lives in `BACKLOG.md` (owned by the
  lead)" vs `BACKLOG.md`'s "The master list B001-B110 lives with the lead"
  — `BACKLOG.md` currently carries only the proposed B111-B140 batch, so it
  is unclear whether the master list is in this file or held separately.
  Lead to clarify.
- The 100-plus open-items rule is stated consistently in both files. The
  voice-note reference (voice 61280415, 2026-12-05 02:49) could not be
  checked from a doc fetch; left as written.

Second pass — links and paths only (2026-12-05, base 3211453d):
- `BACKLOG.md` resolves: `docs/BACKLOG.md` exists on live main (HTTP 200);
  there is no `BACKLOG.md` at the `AI-Platform/` root (HTTP 404), so the
  bare name only works as a same-directory reference from `docs/`. Not
  plainly wrong; lead to confirm whether it should be written
  `docs/BACKLOG.md`.
- `tests/unit/test_docs_b7.py` exists on live main (HTTP 200).
- No URLs are named anywhere in this file, so there is nothing to check
  externally.
- No plainly wrong path found; no path changed in this pass.
- Open: the note above names `muse/backlog-doc-review` as "this review's
  branch", but no such branch exists on the remote (no `muse/*` branch
  listed at all) and this task's assigned branch is
  `muse/p3-backlog-process`. Cannot decide whether the name was a planned
  branch that was never pushed or a wrong name; left as written.
