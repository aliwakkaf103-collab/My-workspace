# M11 Handoff: money sense, forecasts and opportunity scoring

Source: `docs/POST_V1_PLAN.md` M11 (4 to 7 days). Code status: slice 1 exists. `apps/api/app/cost_forecast.py` ships `GET /api/v1/usage/forecast` and `GET /api/v1/usage/outlook`, advisory and read-only, with tests in `tests/unit/test_cost_forecast_m11.py`. Opportunity scoring does not exist yet.

## Scope

- Finish the cost side: confirm the forecast and outlook on real usage data, show each number with its basis (window, days with spend, sample size, confidence label) in the web screen.
- Build a simple, advisory opportunity scoring sheet for business ideas, under the governance rules.
- Keep everything plain: moving averages and SQL, no forecasting library.

## Out of scope

- Prophet or any new library (plan: optional only if trends get sophisticated).
- Changing budgets automatically. The forecast never changes a budget (`cost_forecast.py` docstring).
- Spending money or committing resources: scores are advice, approvals stay human.
- Paid data sources.

## Interface contracts

Shared envelope, auth, roles and error codes: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [data-models](../../03-contracts/data-models.md), [events-and-queue](../../03-contracts/events-and-queue.md), [env-names](../../03-contracts/env-names.md), [error-codes](../../03-contracts/error-codes.md).

Existing, `apps/api/app/cost_forecast.py`, permission `usage:read`:

| Route | Role |
|---|---|
| `GET /api/v1/usage/forecast` | month-end projection from a 7-day window (`WINDOW_DAYS = 7`) against the monthly limit (default `DEFAULT_MONTHLY_LIMIT_USD = 200.0`); confidence from days with spend (`_confidence`). |
| `GET /api/v1/usage/outlook` | per provider and model outlook (`compute_outlook`). |

Related existing routes: `GET /api/v1/usage`, `GET /api/v1/usage/series`, `GET/PUT /api/v1/budgets` (`main.py`). Purpose labels come from `apps/api/app/usage_purpose.py` (`purpose:` prefix).

New, to propose in the first patch as a docs change: an opportunity score shape, for example `{id, title, criteria: [{name, weight, score, note}], total, basis, status: "advisory"}`, with the criteria list taken from the governance document. Governance source: `01_Projects/A30_AI_Executive/BUSINESS_AND_RESOURCE_GOVERNANCE.md` (project root, outside the `AI-Platform` code root, so it is cited by path and not linked). Take the scoring criteria from its section 3 (discover and score opportunities, compare and recommend priorities) and the limits from section 5 (non-negotiable controls: no purchase or financial commitment without explicit approval, an agent cannot raise its own budget, unknown price or budget means pause and ask, revenue is not available funds until verified in an authorized source). Do not invent criteria that the document does not support; ask the lead.

## Data it owns

Reads `usage_records` and the budget tables only. The scoring sheet needs one new tenant table if scores are stored (migration required), or is a computed view if not; decide in the first docs patch.

## Env names (names only)

None new. Existing and relevant: none of the forecast code reads an env variable on current main; do not add one without a reason.

## Files it owns

- `apps/api/app/cost_forecast.py`, `tests/unit/test_cost_forecast_m11.py`
- New: opportunity scoring module and its tests
- Web screen code for usage and forecast under `apps/web/src/screens/`
- `docs/dev/api/` page for each module

## Files it must not touch

- `apps/api/app/services/budget.py` and `budget_warnings.py` enforcement logic.
- `apps/api/app/usage_purpose.py` labels already used by `/usage`.
- Approval and governance enforcement code.

## Acceptance criteria

1. Every forecast number in the API and UI carries its basis and confidence; no bare number.
2. With under a week of data the response says low confidence, as `_confidence` does today.
3. The forecast never writes to budgets; a test proves it.
4. Opportunity scores are labelled advisory and cannot trigger any action.
5. The criteria and weights are traceable to sections 3 and 5 of `01_Projects/A30_AI_Executive/BUSINESS_AND_RESOURCE_GOVERNANCE.md`, cited by section.
6. `tests/unit/test_cost_forecast_m11.py` and new tests pass; a live probe of both usage routes is recorded, or marked untested.

## Tests first

Add failing tests before code: empty data, one day of data, a spike day, month boundary, zero limit. For scoring: weights sum, missing criterion, advisory flag.

## Risks

- Forecasts on tiny data look precise and are not, so the basis must stay visible.
- Scoring must stay advisory under the approval rules.
- Criteria drifting from the governance document if it changes; re-read it at the start of the work.

## How to deliver patches back

- Work on a branch named `b7/<section>-<topic>` cut from a named base commit on origin/main (state the base sha in the report).
- Deliver `git format-patch <base>` output as attachments, with branch, commit id, what changed, and the gate result.
- Our gate runs before anything lands: the section's tests, `tests/unit/test_docs_b7.py` for docs, and a live probe where the section asks for one. The patch is applied with `git am` by the lead only.
- The builder never merges and never deploys. Free tier only. Report what was not run, and label every claim live, emulator, code-only or untested.
- Shared contracts live in the sibling Front 2 documents. This section links to them by name and does not redefine them: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [data-models](../../03-contracts/data-models.md), [events-and-queue](../../03-contracts/events-and-queue.md), [env-names](../../03-contracts/env-names.md), [error-codes](../../03-contracts/error-codes.md). If a contract file disagrees with the code cited here, the code wins and the disagreement goes in the cover note.
