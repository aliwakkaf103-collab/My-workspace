# Acceptance tests M11: money sense

Source: `04-sections/M11-money-sense/HANDOFF.md`, "Acceptance criteria" 1 to 6.

| # | Criterion | Proof | Test file | How it is checked |
|---|---|---|---|---|
| 1 | Every forecast number carries basis and confidence | unit | Existing: `tests/unit/test_cost_forecast_m11.py`. Proposed additions in the same file | Walk the response; every numeric field has a sibling basis and confidence. For the UI, a source test that no forecast value renders without them. |
| 2 | Under a week of data says low confidence | unit | Existing file (`_confidence`) | Cases: empty data, one day, six days, seven days. |
| 3 | Forecast never writes to budgets | unit | Proposed: case in the same file | Recording fake DB; run the forecast; assert zero INSERT, UPDATE or DELETE on budget tables. |
| 4 | Opportunity scores labelled advisory, trigger no action | unit | Proposed: `tests/unit/test_opportunity_score_m11.py` | `advisory` flag always true; the scorer imports no action or approval function (source test). |
| 5 | Criteria and weights trace to sections 3 and 5 of `01_Projects/A30_AI_Executive/BUSINESS_AND_RESOURCE_GOVERNANCE.md` | source | Proposed: same new file | Each criterion carries a section reference; weights sum to 1; a missing criterion is handled. |
| 6 | Live probe of both usage routes recorded | live | none | Lead's probe, or marked untested. |

Edge cases from "Tests first": spike day, month boundary, zero limit.

Not verified: the contents of `test_cost_forecast_m11.py` were not re-read for this page.
