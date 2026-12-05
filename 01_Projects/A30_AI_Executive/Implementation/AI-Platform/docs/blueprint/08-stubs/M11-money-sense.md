# Stubs for M11 money sense

Base `origin/main` `2b65507a`. See [README](README.md) for what a stub is. Section: [M11 HANDOFF](../04-sections/M11-money-sense/HANDOFF.md).

| Missing dependency | Stub | Replaced by | Tested in |
|---|---|---|---|
| Usage history | rows inserted by the test into the usage table with fixed dates, including a week with zero spend and a one-day spike | the real `usage_records` | `tests/unit/test_cost_forecast_m11.py` (exists) |
| Today's date | pass a fixed date to the forecast helpers where they accept one; otherwise freeze time in the test | the clock | same |
| Opportunity criteria | two or three made-up criteria with weights summing to 1 | the criteria list read from `BUSINESS_AND_RESOURCE_GOVERNANCE.md` | new scoring test (proposed) |
| Scores storage | compute in memory | one tenant table, only if the first docs patch decides to store scores | needs the lead's migration number |

## Not verified

The governance document's criteria list was not read here, so the scoring stub has no criteria. Whether usage data volume is enough for any real forecast is unknown.
