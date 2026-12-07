# 09 Ownership: M11 money sense

Base `94e6466` on `main`. Built only from the "Data it owns", "Files it
owns" and "Files it must not touch" headings of
[../04-sections/M11-money-sense/HANDOFF.md](../04-sections/M11-money-sense/HANDOFF.md)
and the M11 milestone text in
[../../POST_V1_PLAN.md](../../POST_V1_PLAN.md) (4 to 7 days). If the section
file changes, this page is stale: the HANDOFF stays the source. Nothing was
run. Line numbers are not used because they drift.

M11 is forecasts and opportunity scoring on existing data: cost forecasts
from the existing usage and budget tables, plus a simple advisory scoring
sheet for business opportunities under the governance rules in
`01_Projects/A30_AI_Executive/BUSINESS_AND_RESOURCE_GOVERNANCE.md`
(project root, outside the `AI-Platform` code root, so it is cited by path
and not linked). Libraries: none new; SQL plus the existing charts. Prophet
is optional only if trends get sophisticated (`POST_V1_PLAN.md` M11).

## 1. What M11 owns

### Code (exists at base)

- `apps/api/app/cost_forecast.py` — slice 1 exists. `register_cost_forecast`
  registers `GET /api/v1/usage/forecast` and `GET /api/v1/usage/outlook`,
  both behind permission `usage:read`. `compute_forecast` projects the
  month-end from a 7-day window (`WINDOW_DAYS = 7`) against the monthly
  limit (default `DEFAULT_MONTHLY_LIMIT_USD = 200.0`); `_confidence` labels
  confidence from days with spend. `compute_outlook` gives the per
  provider/model outlook. Advisory and read-only; the module docstring says
  the forecast never changes a budget. Registered in
  `apps/api/app/main.py` (`register_cost_forecast(app)`).
- `apps/web/src/components/ForecastCard.tsx` — the existing usage/forecast
  UI card (`Forecast`, `OutlookItem`, `Outlook` types; every number carries
  its `basis` with `window_days`, `days_with_spend` and `confidence`).
  Note: it lives under `components/`, not under `screens/`; the HANDOFF
  assigns new web screen code to `apps/web/src/screens/`.

### Code (new, does not exist at base)

- Opportunity scoring module (name decided in the first docs patch) and its
  tests. The score shape is proposed in the first patch as a docs change,
  for example `{id, title, criteria: [{name, weight, score, note}], total,
  basis, status: "advisory"}`. Criteria come from section 3 of the
  governance document (Business & Revenue Intelligence: discover and score
  opportunities, compare and recommend priorities) and the limits from
  section 5 (Financial Intelligence, "Non-negotiable controls": no purchase
  or financial commitment without explicit approval, an agent cannot raise
  its own budget, unknown price or budget means pause and ask, revenue is
  not available funds until verified in an authorized source). Do not invent
  criteria the document does not support; ask the lead.
- Web screen code for usage and forecast under `apps/web/src/screens/`
  (new screen files; no usage/forecast screen exists there at base).

### Data

- Reads `usage_records` only (`cost_forecast.py` selects `cost_usd`,
  `created_at`, and `provider, model` from `usage_records` where
  `is_actual`) and the budget tables (the monthly limit read in
  `compute_forecast`'s caller). No table owned.
- One new tenant table only if scores are stored, decided in the first docs
  patch; if scores are a computed view, no table and no migration. If a
  table is needed it needs a migration, and the lead assigns the number
  (migrations head is `0042` per the combined M07–M12 ownership page; never
  two migrations with the same number).

### Docs

- `docs/dev/api/cost_forecast.md` — already exists at base; M11 owns it and
  keeps it matching the two routes.
- A `docs/dev/api/` page for the new scoring module, when the module lands.

### Tests (listed, not run)

- `tests/unit/test_cost_forecast_m11.py` (exists at base).
- New tests for scoring: weights sum, missing criterion, advisory flag.
- Existing web tests `apps/web/src/components/ForecastCard.test.tsx` and
  `apps/web/tests/unit/forecast-card-m11.test.tsx` (exist at base).
- No test result is claimed here; tests are read and listed, not run.

## 2. Shared files: nobody owns them, the lead reviews

M11 may change these only as separate small patches, one file per patch,
so the lead can apply or drop each independently. Never bundle a shared-file
change into a feature patch.

- `apps/api/app/main.py` — one registration line only, the lead asks for it.
  The forecast registration (`register_cost_forecast(app)`) already exists;
  a new scoring route, if it needs one, is registered the same way, as its
  own one-line patch. No other edit.
- `apps/web/src/i18n/translations.ts` — new UI strings for the forecast
  screen and the scoring sheet only, as one small patch. No renaming or
  reordering of existing keys; other milestones' strings are not M11's.
- `openapi.yaml` (repo root of the AI-Platform tree) — M11 does not edit it
  directly. New or changed routes are delivered as a proposed `openapi.yaml`
  patch for the lead to apply, separate from the code patch. This is the
  open gap from the combined M07–M12 page: M07 and M08 are also barred from
  `openapi.yaml`, and someone must own its updates; needs a lead decision.
  (`openapi.yaml` is checked against the docs by
  `scripts/check_api_reference.py` and against the app by the drift
  scripts.)
- `apps/web/src/styles/global.css` — shared styles only. M11 styling for
  the forecast/scoring screens goes in the screens' own files where
  possible; any change to `global.css` is a separate small patch and must
  not restyle other screens.

## 3. Files it must not touch

- `apps/api/app/services/budget.py` and
  `apps/api/app/services/budget_warnings.py` enforcement logic. The
  forecast reads the monthly limit; it never writes a budget, and a test
  proves it (HANDOFF acceptance criterion 3). Note:
  `budget_warnings.py` is owned by M08 (combined M07–M12 page), so M11's
  screens read the same budget data but no write path crosses.
- `apps/api/app/usage_purpose.py` labels already used by `/usage`
  (`purpose:` prefix). Related existing routes `GET /api/v1/usage`,
  `GET /api/v1/usage/series`, `GET/PUT /api/v1/budgets` live in `main.py`
  via their own registration modules; M11 reads their data, it does not
  change them.
- Approval and governance enforcement code. Opportunity scores are labelled
  advisory and cannot trigger any action; spending money or committing
  resources stays human-approved.
- Everything outside the lists above: if a builder needs a file no section
  lists, they stop and ask the lead through the parent. They do not edit
  it and note it afterwards.

## 4. Env names (names only)

None new. No forecast code reads an env variable on current main; do not
add one without a reason. Paid data sources are out of scope.

## 5. Overlaps that need a decision before two builders start

1. `openapi.yaml`: M11, M07 and M08 all add routes and none may edit it
   (combined M07–M12 page, gap 1). Lead decision pending; until then M11
   delivers its `openapi.yaml` change as a proposed patch only.
2. `apps/web/src/screens/`: M11's new screen code shares the directory with
   every other milestone's screens. New files only; no edits to another
   milestone's screen file.
3. `budget_warnings.py`: M08 owns it, M11 must not touch its enforcement
   logic. Consistent — M11 reads budget data, M08 enforces it.

## Review notes (2026-12-07)

- The same ownership is already covered in substance in
  [../09-ownership-m07-m12.md](../09-ownership-m07-m12.md) (M11 section:
  no tables owned, reads `usage_records` and the budget tables, owns
  `cost_forecast.py`, its test, the new scoring module, screen code under
  `apps/web/src/screens/` and `docs/dev/api/` pages; must not touch
  `services/budget.py` / `budget_warnings.py`, `usage_purpose.py` labels,
  approval and governance enforcement code; no new env names). This page
  is the per-milestone expansion of that entry, with the shared files
  (`main.py`, `translations.ts`, `openapi.yaml`, `global.css`) spelled out
  and the delivery rule for them. The section HANDOFF stays the source; if
  this page and the HANDOFF disagree, the HANDOFF wins.
- The combined page's "Not verified" note still applies: paths were copied
  from the HANDOFFs. For this page, every existing code path listed above
  was checked against the repo tree at base `94e6466` (GitHub API tree,
  recursive) and each one exists; paths marked "New" do not exist yet by
  design. The governance document sections 3 and 5 were re-read at this
  base and their headings match what the HANDOFF cites.
- Whether the HANDOFF's "must not touch" list conflicts with its own
  "build" list beyond the `openapi.yaml` gap was not checked line by line.

## Not verified

- No test was run and no live probe was made for this page; it is docs
  only. The forecast routes' live behaviour is recorded in the section
  HANDOFF's acceptance criteria, not here.
- The scoring module name, the stored-vs-computed decision for scores, and
  the migration number (if any) are open until the first docs patch.
