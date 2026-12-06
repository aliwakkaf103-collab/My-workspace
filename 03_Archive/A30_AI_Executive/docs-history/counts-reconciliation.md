# Docs counts reconciliation (outside review item 8, counts part)

Date: 2026-12-04, against main 17bdcd03. Verdict: TRUE - the tallies as written cannot add up. Root causes below, with the corrected formulation.

## The three problems

1. **The total is 52, not 51.** `ops_plan.md` wave headers and op lists agree with each other: W1 14 + W2 13 + W3 13 + W4 12 = **52 ops** in waves 1-4. `../../../01_Projects/A30_AI_Executive/AI_STATE.md` and `../../../01_Projects/A30_AI_Executive/Implementation/AI-Platform/docs/FINISH_LINE.md` both say 51 (the "capped 100-op list" premise). One op survived the cap in the plan but not in the prose. Neither doc says which.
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

`../../../01_Projects/A30_AI_Executive/AI_READ_FIRST.md` still says merges need the owner's approval. The owner's own standing grant (his channel, 2026-12-03 ~22:20 +03, plus same-evening confirmations ~20:37/20:47) gives full authority with advance approval and asks only to be kept informed - so lead merges of gated branches are covered, and the stale line in AI_READ_FIRST.md should say so on its next refresh. Not edited here: AI_READ_FIRST is the lead's onboarding doc. Money actions remain outside this grant.
