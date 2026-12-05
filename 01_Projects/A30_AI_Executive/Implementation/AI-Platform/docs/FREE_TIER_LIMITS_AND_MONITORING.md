# Free-tier limits and monitoring

Rule: nothing paid. Sources: `render.yaml`, `release/V0_1_KNOWN_LIMITS.md`, `AI_STATE.md`, `DISASTER_RECOVERY.md`. Re-check live values before relying on them.

| Service | Plan | Limit that matters | What to watch |
|---|---|---|---|
| Render API (web service) | free, region virginia | sleeps when idle; first request 10-45 s; the API and the worker share one service | `/api/v1/readyz`, Render Logs |
| Render static web | free | cold request can take 3-15 s | page loads |
| Render Postgres (old) | free | suspended 2026-12-24, deleted soon after; production does not use it | nothing after migration |
| Render Key Value (Redis) | free, persistence off | volatile | treat as cache only |
| Neon Postgres (production data) | free | account cap 360000 s per month; checked on 2026-12-31 per KNOWN_LIMITS | monthly usage in the Neon console |
| Gemini API | free tier, flash-lite models | quota; over it, users see a fallback message; TTS returned 429 last time | fallback messages in chat |
| GitHub Actions | free minutes (public repo) | artifacts kept 14 days; smoke artifacts 1 day | run results |

## Monitoring that exists
- `a30-uptime-monitor.yml` runs daily against the live API (cron `23 5 * * *`).
- `/admin/health` card (owner): deployed commit, tasks 24 h, messages, outbox, worker status, model-key presence.
- Android smoke workflow on an emulator against production with a qa account.
- Automatic alerts (stuck tasks, site down, backup) are OFF: `A30_MONITORS_ENABLED` is not set.

## Not monitored
Neon monthly usage, Gemini quota, Render sleep frequency, backup freshness. These are manual checks today.

## Review notes (2026-12-05)

Checked 2026-12-05 against live repo files on `main` (`render.yaml`,
`apps/api/render_entrypoint.py`, `docs/release/V0_1_KNOWN_LIMITS.md`,
`docs/DISASTER_RECOVERY.md`, `01_Projects/A30_AI_Executive/AI_STATE.md`,
`.github/workflows/a30-uptime-monitor.yml`,
`.github/workflows/a30-android-smoke.yml`) and each provider's public
pricing/docs page. No numbers in the table above were changed by this
review; corrections that need an owner/lead decision are listed here with
their sources.

- Render API (free, virginia, sleeps) - confirmed. `render.yaml` has
  `plan: free`, `region: virginia`, `healthCheckPath: /api/v1/readyz` on
  the API service, and `render_entrypoint.py` starts the worker
  (`worker.main`) as a subprocess inside the same API service, so the
  "API and the worker share one service" line is correct. Render's docs
  say a free web service spins down after 15 minutes without inbound
  traffic and spin-up takes up to about a minute; the 10-45 s in the
  table is the measured range from KNOWN_LIMITS, not a Render figure.
  Source: https://render-web.onrender.com/docs/free
  and https://render.com/articles/platforms-with-a-real-free-tier-for-developers-in-2026
- Render free instance-hours - gap: the table does not mention Render's
  750 free instance hours per workspace per month. One always-on service
  uses about 720-744 hours a month, so the pool covers a single service;
  a second free web service would exhaust it and Render suspends free
  web services until the next month. Source:
  https://render-web.onrender.com/docs/free
- Render static web, cold 3-15 s - kept as a measured figure from
  KNOWN_LIMITS. Render publishes no cold-start figure for static sites
  (they do not spin down; they count against bandwidth and pipeline
  minutes), so 3-15 s is an observation, not a provider limit. Source:
  https://render-web.onrender.com/docs/free
- Render Postgres (old) - confirmed. DISASTER_RECOVERY.md and
  AI_STATE.md both say suspended 2026-12-24, deleted about 2027-01-07;
  the provider rule is 1 GB, expires 30 days after creation, 14-day
  grace period before deletion. Source:
  https://render-web.onrender.com/docs/free
- Render Key Value - confirmed. `render.yaml` has `plan: free` and
  `persistenceMode: off`; Render's docs say a free Key Value instance is
  in-memory only, so "volatile / treat as cache only" is correct.
  Source: https://render-web.onrender.com/docs/free
- Neon Postgres - MOVED (the one limit that changed framing): the table
  says "account cap 360000 s per month". Neon's current Free plan is
  100 CU-hours per project per month - the unit is CU-hours, not
  seconds, and the cap is per project, not per account. 360000 s is
  100 hours of wall-clock, which equals 100 CU-hours only at 1 CU; at
  Neon's 0.25 CU minimum compute the same allowance is about 400 hours
  of runtime. The account-level cap is 20 GB of storage in total across
  projects (1 GB per project, 5 GB egress per project, compute scales
  to zero after 5 idle minutes). The table row was left unchanged
  pending the lead's decision; apply the CU-hours wording with these
  sources. Sources: https://neon.com/docs/introduction/plans and
  https://neon.com/pricing
- Neon "checked on 2026-12-31" - that date is in the future relative to
  this review (2026-12-05). It is a planned check date copied verbatim
  from KNOWN_LIMITS, not a completed check; the check still has to
  happen.
- Gemini API - confirmed as written (the table carries no numbers, so
  nothing to move). Google no longer publishes per-model free-tier
  RPM/TPM/RPD numbers in its docs; the active limits are shown per
  project in AI Studio and Google states they are not guaranteed.
  Third-party readings of AI Studio in October 2026 put Flash-Lite
  3.5/3.1 at 15 RPM and 500 requests/day. Note: Gemini 2.5 Flash-Lite
  access is now limited to developers who previously used the 2.5
  models, and 2.5 requests route to 3.5/3.1 Flash-Lite from 2026-12-01,
  so the exact model IDs pinned in code still need confirming (open
  item below). TTS returning 429 matches KNOWN_LIMITS. Sources:
  https://dev.to/hassann/gemini-api-free-tier-in-2026-limits-models-and-when-you-get-billed-4081
  and https://techpilot.ai/google-ai-studio-free-tier-limits-2026/
- GitHub Actions - confirmed as written for this repo. Public repos run
  on standard runners free (unlimited minutes), and the smoke workflow
  (`a30-android-smoke.yml`) sets `retention-days: 1` on its artifact,
  verified live. GitHub's own default artifact retention is 90 days, so
  the "artifacts kept 14 days" figure is a repo-level setting, not a
  GitHub default - it could not be verified from repo files (open item
  below). Since 2026-10-28 GitHub states the Free plan's included
  compute as $12/month rather than a minute count; public repos are
  unaffected. Sources:
  https://dev.to/kiril_urbonas_a66499a89ad/github-actions-pricing-in-2026-per-minute-rates-and-how-to-cut-the-bill-4ekn
  and https://leanopstech.com/blog/github-actions-storage-billing/
- Monitoring - confirmed. The uptime workflow
  (`.github/workflows/a30-uptime-monitor.yml`, repo root) has cron
  `23 5 * * *` (daily) and its own comment says "Once a day instead of
  every 6 hours". Monitors OFF is confirmed by KNOWN_LIMITS
  (`A30_MONITORS_ENABLED` not set) and the variable is absent from
  `render.yaml`. Note: DISASTER_RECOVERY.md still says "scheduled
  six-hour probes" - that line is stale against the daily workflow, not
  this file's content; flagged for the lead.
- Source-path note: the header cites `AI_STATE.md`, but no
  `AI_STATE.md` exists under the base directory or `docs/`; the live
  file is at `01_Projects/A30_AI_Executive/AI_STATE.md`. The other
  cited sources resolve: `render.yaml` at the base, `release/` and
  `DISASTER_RECOVERY.md` under `docs/`.

Open items (not verified in this review): (1) confirm the "artifacts
kept 14 days" figure in repo Settings > Actions > General (GitHub's
default is 90 days); (2) confirm the exact Gemini model IDs pinned in
code against Google's current free-tier list (2.5 Flash-Lite is
restricted for new projects); (3) run the Neon check planned for
2026-12-31 and record the actual CU-hours used; (4) decide whether to
apply the Neon CU-hours wording and the 750 Render instance-hours gap
to the table above.

### Second pass (2026-12-05) - numbers and dates only

Re-verified 2026-12-05 against live `main`, the live API, and the
providers' public docs. No number in the table above was changed by
this pass; findings are listed here.

- Recomputed sums: 360000 s / 3600 = 100 h (exact); 100 CU-hours at
  Neon's 0.25 CU minimum compute = about 400 h of runtime; one
  always-on Render service uses 720 h in a 30-day month and 744 h in
  a 31-day month, inside Render's 750 free instance-hours per
  workspace per month. Arithmetic confirmed.
- Neon 100 CU-hours per project per month re-verified live on
  https://neon.com/docs/introduction/plans (checked 2026-12-05). The
  table row still frames the cap as "account cap 360000 s per month";
  the CU-hours correction from the first review is still pending a
  lead decision - not restated in the table here.
- Render 750 free instance-hours per workspace per month re-verified
  live on https://render.com/docs/free (checked 2026-12-05); the gap
  (table does not mention the pool) is still open.
- Dates: suspension 2026-12-24 is 19 days after this review; the
  exact timestamp is 2026-12-24T14:15:50Z and deletion is about
  2027-01-07 (14 days later), per DISASTER_RECOVERY.md - the table's
  "deleted soon after" is consistent but undated. The Neon check
  planned for 2026-12-31 is 26 days after this review; it is a
  planned check, not a completed one.
- "10-45 s" (Render API first request) and "3-15 s" (static web cold
  request): NEW - neither range appears in the live
  `release/V0_1_KNOWN_LIMITS.md` (61 lines), DISASTER_RECOVERY.md, or
  `01_Projects/A30_AI_Executive/AI_STATE.md` on `main` today, so the
  first review's attribution of both ranges to KNOWN_LIMITS does not
  verify. Both ranges are kept as measured figures; the source
  document (or a fresh measurement) still needs naming. Listed as
  unverified, not changed.
- "tasks 24 h" in the `/admin/health` card: could not be verified
  from the cited sources or public repo docs; listed as unverified,
  not changed.
- "artifacts kept 14 days": still unverified - it is a repo Settings
  value, and GitHub's default is 90 days. "Smoke artifacts 1 day"
  re-verified live in `.github/workflows/a30-android-smoke.yml`
  (line 62, `retention-days: 1`).
- Uptime cron `23 5 * * *` (daily) re-verified live in
  `.github/workflows/a30-uptime-monitor.yml` (line 12, repo root).
- Live API check 2026-12-05 (`/api/v1/readyz`): status ready, db ok,
  worker_heartbeat_age_seconds 191, llm_key_present true,
  degraded [] - the worker was alive at check time.
- Conflict (unchanged since first review): DISASTER_RECOVERY.md
  line 26 still says "scheduled six-hour probes" while this file
  correctly says daily per the live workflow. DISASTER_RECOVERY.md's
  own 2026-12-03 status update says the monitor runs daily, so that
  file contradicts itself; this file is correct.
- No conflict: KNOWN_LIMITS counts three external providers (Render,
  Neon, GitHub) while this file lists seven service rows - providers
  versus services (Render alone is four rows), plus Gemini.
- No Arabic text in this file, so the tanwin rule does not apply.
- Numeric claims in this file: nine (10-45 s; 3-15 s; 2026-12-24;
  360000 s; 2026-12-31; 14 days; 1 day; cron 23 5 * * *; 24 h). Of
  these, 10-45 s, 3-15 s, 24 h and 14 days are unverified as to
  source; the rest are verified above.
