# Docs counts reconciliation (outside review item 8, counts part)

Date: 2026-12-04, against main 17bdcd03. Verdict: TRUE - the tallies as written cannot add up. Root causes below, with the corrected formulation.

## The three problems

1. **The total is 52, not 51.** `docs/ops_plan.md` wave headers and op lists agree with each other: W1 14 + W2 13 + W3 13 + W4 12 = **52 ops** in waves 1-4. `AI_STATE.md` and `FINISH_LINE.md` both say 51 (the "capped 100-op list" premise). One op survived the cap in the plan but not in the prose. Neither doc says which.
2. **The tally sums to 52..53, never 51.** AI_STATE: 41 live + 4 partial + "6-7 owner-only or unit-only" + 1 unprovable = 52 at the low end, 53 at the high end. A range inside a tally of a fixed total means the bucketing is unstable.
3. **The buckets mix op-level and sub-path items.** The "6-7" bucket (OPEN_ITEMS item 4) lists S14, S15, S16, S17, P25 retry, P26 owner paths, S13 owner paths, owner POST /admin/invites, op-10 retry. But S13, P25, P26 are already counted as live at op level (their non-owner paths were probed); their owner sub-paths are being counted a second time as not-live. That double-counting is exactly where the range comes from.

## Corrected formulation (op-level, one bucket per op)

Total: **52** (ops_plan.md). Using the lead's probe records as cited in AI_STATE + MATRIX_wave34.md:

- **41 live-probed** (unchanged claim; includes S13, P25, P26 whole-op).
- **4 partial**: W13 (label unification shipped, not fully counted), W14 (code table served, not rendered-verified), P09 (live PASS pending PEM re-probe), W16? - the 4th is not derivable from the docs; the lead's probe log has it. MARKED OPEN below.
- **7 not live-counted** (op level): S21 (unit-only by design), S14 + S15 (not wired - now wired on branch wave7-s14-s15-scope-wiring, probe pending), S16, S17 (owner-only, unit-only), S08 (no route - design doc on branch docs-s08-role-change-route), op 10 reviewer retry path (unit-only). Owner sub-paths of S13/P25/P26 and the invites POST are sub-paths of live-counted ops and drop out of the tally.
- **1 not provable live**: folded into the 7 above as S21 (it was double-listed as its own bucket).

41 + 4 + 7 = **52**. Checks out, provided the 4th partial is confirmed.

## Open items for the lead

1. Name the 4th partial op from the probe log (W13, W14, P09 are 3 of 4).
2. Confirm which op the "51" cap removed from waves 1-4, or adopt 52 everywhere.
3. Then fix the same numbers in AI_STATE.md (Counts section) and FINISH_LINE.md (items 4 and 12) - I did not edit the headline numbers myself because they are the lead's probe claims.

## Merge-policy note (same review item)

`AI_READ_FIRST.md` still says merges need the owner's approval. The owner's own standing grant (his channel, 2026-12-03 ~22:20 +03, plus same-evening confirmations ~20:37/20:47) gives full authority with advance approval and asks only to be kept informed - so lead merges of gated branches are covered, and the stale line in AI_READ_FIRST.md should say so on its next refresh. Not edited here: AI_READ_FIRST is the lead's onboarding doc. Money actions remain outside this grant.

## Review notes (2026-12-05)

Task 76, branch `muse/counts-reconciliation-review`, base main 68c3855. Every
number in this file was checked live on 2026-12-05 against
`docs/ops_plan.md`, `docs/FINISH_LINE.md`, `docs/MATRIX_wave34.md`,
`docs/OPEN_ITEMS.md`, `01_Projects/A30_AI_Executive/AI_STATE.md` and
`01_Projects/A30_AI_Executive/AI_READ_FIRST.md` (all HTTP 200 on main).
No numbers, facts or dates in the body were changed. `apps/web/src/i18n/arCopy.test.ts`
was read first; the notes below add no Arabic wording, so no tanwin/sfStep2
rule is engaged.

### Verified live (dated and sourced — no action)

- 52 total (W1 14 + W2 13 + W3 13 + W4 12): `ops_plan.md` wave headers,
  lines 123-126, arithmetic confirmed. Waves 5-8 (13+13+12+10 = 48) also
  confirmed, so 52 + 48 = 100 matches the "100-op list" total.
- AI_STATE.md Counts tally (41 live / 4 partial / 6-7 / 1 unprovable of 51):
  dated 2026-12-03 22:03, detail `docs/MATRIX_wave34.md`, confirmed live.
  41 + 4 + 6 + 1 = 52 and 41 + 4 + 7 + 1 = 53, as stated.
- Partial bucket: W13/W14 partly counted and P09 pending PEM re-probe
  (`MATRIX_wave34.md` lines 6, 11); S14/S15 not wired, S16/S17, P25 retry,
  P26 owner paths, S13 owner paths, owner POST /admin/invites, op-10 retry
  unit-only (`MATRIX_wave34.md` lines 12, 32; `AI_STATE.md` "Failing or not
  verified" section).
- S13/P26 non-owner paths live-probed (`MATRIX_wave34.md` line 6), which
  supports the double-counting diagnosis in problem 3.
- S21 not provable live: dated probe note 2026-12-03 22:02
  (`MATRIX_wave34.md` line 30).
- Merge-policy note: `AI_READ_FIRST.md` line 12 still says "no merge to
  `main` without the owner's explicit OK" — the stale line is confirmed live.

### Numbers that do NOT state a date and/or a source

1. `ops_plan.md` wave counts (W1 14, W2 13, W3 13, W4 12 = 52): sourced to
   `ops_plan.md` but undated in the source — the file contains no 2026 date
   at all (checked live). The 2026-12-04 date in this file's header is the
   review's date, not the source's.
2. `ops_plan.md` line 134, "W1-W3 first (41 ops)": undated, unsourced, and
   contradicts the same file's headers (14 + 13 + 13 = 40, not 41). New
   finding: the "41" also matches the 41-live figure, so the coincidence
   needs the lead's eye; it is not asserted here that either 41 is wrong.
3. `FINISH_LINE.md` item 4 body, "Today 40 live, 3 partial, 8 built but
   not counted": no date of its own (file date 2026-12-03 only), no source
   cited — and it conflicts with the same file's own 2026-12-03 ~23:10
   update banner (41 / 4 / 6-7 / 1). New finding; this file does not
   mention the item-4 body tally. 40 + 3 + 8 = 51, so the body tally sums
   to the stated total while the banner tally does not.
4. `FINISH_LINE.md` update banner tally (2026-12-03 ~23:10: 41 live / 4
   partial / 6-7 / 1 unprovable of 51): dated, but cites no source — no
   matrix or probe-log reference.
5. `OPEN_ITEMS.md` item 4 bucket list (S14, S15, S16, S17, P25 retry,
   P26 owner, S13 owner, owner POST /admin/invites, op 10 retry): the item
   carries no date. Other items in the same file are dated (items 6-7),
   so this one is the undated exception.
6. Corrected formulation's "41 live-probed" as re-presented in this
   2026-12-04 review: no fresh probe date — it reuses the AI_STATE tally
   of 2026-12-03 22:03, a day older than the review, and `AI_STATE.md`'s
   2026-12-05 ~03:30 update does not restate counts.
7. Branch names `wave7-s14-s15-scope-wiring` and
   `docs-s08-role-change-route`: no dates, and existence could not be
   verified live (GitHub branches API returned 403 on 2026-12-05).
   Unverified, not disproven.
8. "W16?" as the 4th partial: unsourced guess, already marked OPEN above —
   and the checked source rules it out: `MATRIX_wave34.md` line 7 lists
   W16 (Tasks, Memory, Documents) under Live PASS. The 4th partial
   remains unidentified; W16 is not it.
9. The "51" cap premise itself: no date or source for the cap decision in
   any checked doc (`ops_plan.md`, `AI_STATE.md`, `FINISH_LINE.md`,
   `MATRIX_wave34.md`) — the cap is asserted, never sourced.
10. Merge-policy grant times (2026-12-03 ~22:20, ~20:37/20:47): dated, but
    the source given is "his channel" with no message reference — not
    checkable from the repo. The stale `AI_READ_FIRST.md` line itself is
    verified (see above); the grant is not disputed, only unverifiable
    from repo sources.

### Open items (carried from the body, plus new)

- Name the 4th partial op from the probe log (W13, W14, P09 are 3 of 4;
  W16 is ruled out — see item 8 above).
- Confirm which op the "51" cap removed from waves 1-4, or adopt 52
  everywhere (body open item 2, unchanged).
- Reconcile `FINISH_LINE.md` item 4 body (40/3/8) with its own update
  banner (41/4/6-7/1) — new, for the lead.
- Date the `ops_plan.md` wave counts or cite a dated source for them
  (items 1-2 above); date `OPEN_ITEMS.md` item 4 (item 5 above).

### Task 215 second pass (branch `muse/p3-counts-reconciliation`, base main 3211453d, checked 2026-12-05)

Re-checked every number and date in the body live on main
(3211453d): `docs/ops_plan.md`, `docs/FINISH_LINE.md`,
`docs/MATRIX_wave34.md`, `docs/OPEN_ITEMS.md`,
`01_Projects/A30_AI_Executive/AI_STATE.md` and
`01_Projects/A30_AI_Executive/AI_READ_FIRST.md` (all HTTP 200 on
raw.githubusercontent.com). No body numbers, facts or dates were
changed. No Arabic wording added, so no tanwin/sfStep2 rule is
engaged.

#### Sums recomputed — all as stated

- W1-W4: 14 + 13 + 13 + 12 = 52 (`ops_plan.md` lines 123-126).
  W5-W8: 13 + 13 + 12 + 10 = 48 (lines 127-130). 52 + 48 = 100,
  matching the "100-op list" total.
- AI_STATE Counts tally (`AI_STATE.md` line 33, dated 2026-12-03
  22:03): 41 + 4 + 6 + 1 = 52 and 41 + 4 + 7 + 1 = 53, as stated.
- Corrected formulation: 41 + 4 + 7 = 52, as stated.
- FINISH_LINE item 4 body: 40 + 3 + 8 = 51, as stated.
- W1-W3 headers: 14 + 13 + 13 = 40, not the 41 in `ops_plan.md`
  line 134 ("W1-W3 first (41 ops)") — conflict from task 76 stands.
- FINISH_LINE item 11 "48 ops" for waves 5-8 matches the
  recomputed 48 above.

#### Dates re-verified live

- AI_STATE tally date 2026-12-03 22:03 (`AI_STATE.md` line 33).
- MATRIX probe note 2026-12-03 22:02 (`MATRIX_wave34.md` line 27).
- FINISH_LINE banner 2026-12-03 ~23:10 (line 3) and file date
  2026-12-03 (line 5). AI_STATE's 2026-12-05 ~03:30 update
  (line 3) still does not restate counts.
- No percentage appears anywhere in this file.

#### New conflicts found (second pass — for the lead, body unchanged)

1. S08 is no longer "no route": `MATRIX_wave34.md` "Update
   2026-12-04 (prod 3150ecc8)" records "PASS live: s08 owner-only
   role route (non-owner 403 ..., logged-out 401)". The corrected
   formulation still lists S08 among the 7 not live-counted. If the
   lead counts that probe as live, the 7-bucket becomes 6 and
   41 + 4 + 7 = 52 no longer holds as written.
2. S21 is no longer wholly unprovable: the same 2026-12-04 MATRIX
   update records "11 bad logins on a fake address give 429 with
   Retry-After ... (S21 now has a live count for the login route
   only)". The "1 not provable live" bucket (folded into the 7 as
   S21) needs the lead's call — S21 may now be partial instead.
3. W14 rendered check: MATRIX "Update 2026-12-04 13:32 (prod
   b814d162)" records "W14 login error rendered in AR and EN".
   The file still describes W14 as "code table served, not
   rendered-verified" (one of the 3 named partials). OPEN_ITEMS.md
   item 6 already records this as DONE 2026-12-04 on b814d162;
   AI_STATE.md's 2026-12-04 ~01:55 block still calls W14 partial
   (it predates the 13:32 update) and its 2026-12-05 ~03:30 block
   does not mention W14. Whether W14 stays partial is the lead's
   call; the 4th partial is still unidentified and W16 is still
   ruled out (MATRIX line 7 lists W16 under Live PASS).

#### Still open / unverified (carried)

- Branch names `wave7-s14-s15-scope-wiring` and
  `docs-s08-role-change-route`: existence still not verified live
  (GitHub API rate-limited on 2026-12-05). Unverified, not
  disproven. Note: finding 1 above makes the S08 branch claim
  partly moot — the route now exists on main.
- The "51" cap premise: still no date or source in any checked doc.
- Merge-policy grant times (2026-12-03 ~22:20, ~20:37/20:47):
  still unverifiable from repo sources; the stale
  `AI_READ_FIRST.md` line 12 is still confirmed live.
- `OPEN_ITEMS.md` item 4 still carries no date; items 6-7 in the
  same file are dated.
