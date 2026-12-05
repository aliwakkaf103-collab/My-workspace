# Disaster Recovery & Backup Runbook (A30 AI Executive)

> **Status update 2026-12-03 (read this first; sections below were written 2026-11-30 and are partly outdated).** Production data lives in **Neon** (main branch; project identifiers are kept out of this public repo and passed to tooling via environment variables); the Render Postgres is an old copy that is suspended on 2026-12-24 and deleted about 2027-01-07. Do not remove `A30_NEON_MIGRATION_URL` or `MIGRATION_DATABASE_URL`. An encrypted `pg_dump` of each database is on the owner's cloud drive and a restore of a dump was proven on 2026-12-03 (47 tables matched, 3 differed only by rows added after the dump). A weekly Neon dump is scheduled as an Instinct backup task running `scripts/neon_backup.py`; verify a new encrypted dump lands on the owner's cloud drive after each run. The uptime-monitor GitHub workflow runs daily. GitHub Actions had been failing account-wide since 2026-11-30, but is healthy again as of 2026-12-04 (main CI and Android builds succeeding, e.g. run 47226802825), so the external monitor runs on schedule. See `01_Projects/A30_AI_Executive/AI_STATE.md` for the verified state.


- **Status:** Scripts and a CI-only restore test exist; a restore of a real dump was proven once (2026-12-03, 50 of 50 tables); a weekly Neon dump is scheduled; scheduled public-endpoint probes are configured; production backup and recovery are not yet verified as a repeating routine.
- **Last reviewed:** 2026-12-05 (Neon status in sections 1-2 reconciled with the 2026-12-03 status update; see Review notes, task 342)

## 1. Recovery objectives and current evidence

> Note (lead, 2026-12-05): the Render-era statements in this section are history. Current state is in the status banner at the top of this page: production data is in Neon, and the Render Postgres is an old copy.

The following are **design targets, not achieved service levels**:

- **Target RPO:** <= 15 minutes.
- **Target RTO:** <= 30 minutes.

No production RPO or RTO has been measured. Do not advertise either target as currently met.

Current hosted prototype constraints:

- Render PostgreSQL 16 is on the Free plan and expires at `2026-12-24T14:15:50Z`.
- Render PostgreSQL has no verified production dump/restore drill, managed backup, or point-in-time recovery on this plan.
- A free Neon PostgreSQL 16 project (`A30 AI Executive`, `aws-us-east-1`) is provisioned. Production data lives in Neon (main branch), in database `a30_ai_platform_migrated`; the project also holds the default database `a30_ai_platform_db`. The Render PostgreSQL is an old copy (see the status update above).
- The Render PostgreSQL external IP allowlist remains empty. Do not open it to `0.0.0.0/0` to run a one-off backup.
- Render Key Value is Free with `persistenceMode=off`; treat it as volatile. The Docker Compose Redis AOF configuration does not apply to this hosted Render instance.
- The worker is co-hosted with the Free API service and is not an independent always-on worker.
- GitHub Actions workflow `.github/workflows/a30-uptime-monitor.yml` performs scheduled daily probes of the Cloudflare Pages frontend, Render API readiness, and the Pages-to-API proxy, with retries for Free-tier cold starts. This is basic endpoint availability checking only; it is not continuous telemetry, queue/worker monitoring, database monitoring, or a guaranteed alert-delivery service. Failed runs are visible in GitHub Actions; notification delivery depends on the repository owner's GitHub notification settings.

## 2. PostgreSQL backup procedure

> Note (lead, 2026-12-05): the migration to Neon is done. The steps below that describe it as pending are history; the banner at the top is current. The weekly encrypted dump is `scripts/neon_backup.py`; see `docs/BACKUP_STATUS.md` for what has actually run.

Scripts:

- `infra/backup/backup_postgres.sh`
- `infra/backup/restore_postgres.sh`

The backup script creates a PostgreSQL custom-format dump, SHA-256 checksum, and `pg_restore --list` readability check. The restore script verifies the checksum and restores into a separate verification database before checking tenant RLS enforcement.

The scripts and their restore path have been exercised in CI against an ephemeral PostgreSQL service. This is **not** evidence of a production backup, an off-site copy, a scheduled job, or a successful restore of the live Render database.

### Controlled Render-to-Neon migration

The migration utility `infra/backup/migrate_render_to_neon.py` is implemented and wired into `apps/api/render_entrypoint.py`. The API image includes PostgreSQL 16 client tools. When `A30_NEON_MIGRATION_URL` is configured, startup takes a consistent custom-format dump through Render's internal migration connection, restores it into the dedicated Neon database, recreates the restricted `ai_app_user` role, compares normalized schema definitions, table row counts, and Alembic revision, then writes a completion marker. The source Render database is never modified. A dedicated `A30_MAINTENANCE_MODE` switch blocks API traffic and pauses the co-hosted worker during cutover.

The migration utility passed its isolated PostgreSQL 16 integration test in GitHub Actions run [46507910680](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46507910680), including schema, row-count, role, RLS, and Alembic checks. **The production database was copied to Neon; production data lives in Neon (see the 2026-12-03 status update above).** The Render service environment values (`A30_NEON_MIGRATION_URL`, `A30_MAINTENANCE_MODE`) are live service state, not repo-verifiable, so no value for them is stated here; verify them in the Render dashboard before any further migration step.

The credential step for the migration — the Neon owner connection string for database `a30_ai_platform_migrated` as the Render API service environment variable `A30_NEON_MIGRATION_URL` — was completed before the 2026-12-03 status update above; do not remove that variable (or `MIGRATION_DATABASE_URL`). Keep that value in Render's secret environment only; do not commit it or paste it into chat. The encrypted backup and the restore proof the migration was waiting on are done: an encrypted dump is on the owner's cloud drive and a restore was proven on 2026-12-03 (see the status update above). The connected tools cannot safely transfer the privileged Neon connection string into Render's secret store automatically.

Before production acceptance:

1. Complete the controlled Neon migration only after `A30_NEON_MIGRATION_URL` is stored in Render and maintenance mode is enabled. — Done 2026-12-03: production data lives in Neon (db `a30_ai_platform_migrated`); see the status update above.
2. Select an approved durable backup destination and retention policy.
3. Run a least-privilege backup from an authorized network path without broadening the database IP allowlist.
4. Copy the encrypted dump and checksum outside the hosting account.
5. Restore into an isolated database using the documented procedure.
6. Verify schema/migrations, tenant RLS, row counts, ownership, and application connectivity.
7. Record timestamps, dump size, checksum, restore duration, and measured RPO/RTO.
8. Schedule backups and alerts only after the destination, access, retention, and cost are approved.

## 3. Redis / event transport recovery

The current Render Key Value service has persistence disabled. Do not assume AOF replay, durable Redis Streams, or recovery of queued events after a restart.

The application stores outbox rows in PostgreSQL and publishes them to Redis Streams. In production, the publisher must require a reachable broker before marking an outbox row as published; when Redis is unavailable, it must leave the row unpublished and schedule a retry. This protects against loss during a broker outage, but it does **not** make Redis a durable event broker: no durable consumer acknowledgement path is currently evidenced, and volatile Redis data can still disappear after publication.

Do not use the current Redis stream as the only record for business-critical events. The architecture's durable event-transport requirement (NATS JetStream or an equivalent managed durable broker) remains an implementation gate. Redis may remain an ephemeral cache/coordination layer only where data loss is acceptable.

## 4. Recovery acceptance checklist

- [ ] Production PostgreSQL dump completed and checksum verified.
- [ ] Neon target populated from a verified source dump; schema, row counts, sequences, roles, and tenant RLS compared. (Target populated 2026-12-03 — production data lives in Neon; row counts proven by the 2026-12-03 restore, 47 identical of 50 tables, 3 differing only by rows written after the dump. The full schema/sequences/roles/RLS comparison after restore is still open, so this item stays unchecked.)
- [ ] Encrypted off-site copy stored outside GitHub and the hosting account.
- [ ] Restore completed in an isolated target.
- [ ] Tenant RLS and application-role restrictions verified after restore.
- [ ] Backup schedule, retention, failure alerts, and access controls validated.
- [ ] Durable event broker and consumer acknowledgement/replay tested.
- [ ] API and worker recovery tested after process restart and host interruption.
- [ ] Measured RPO/RTO meet approved objectives.
- [ ] Recovery evidence and rollback steps recorded in the operations record.

A green CI backup test or healthy readiness endpoint does not satisfy these production recovery gates.

## Review notes (2026-12-05)

Task 48 (branch `muse/disaster-recovery-review`): clarity pass on
`docs/DISASTER_RECOVERY.md`; checked whether the doc promises anything the
free tier cannot do. Body text above is unchanged; findings are listed here
only. Facts, numbers and dates stay as written unless a checked source says
otherwise (sources named per item).

- **Free-tier check: no over-promise found.** RPO/RTO are labelled design
  targets, explicitly "not achieved service levels" and "do not advertise
  either target as currently met". The doc states there is no verified
  production dump/restore drill, managed backup, or point-in-time recovery
  on the Render Free plan; Render Key Value is treated as volatile; the
  worker is co-hosted, not independent always-on; the uptime monitor is
  described as basic endpoint availability checking only, not continuous
  telemetry or a guaranteed alert service. Nothing in the body promises a
  free-tier capability that does not exist.
- **Uptime-monitor frequency is stale (checked source:
  `.github/workflows/a30-uptime-monitor.yml` at repo root, live 2026-12-05).**
  Section 1 says "scheduled six-hour probes"; the live workflow runs once a
  day (`cron: '23 5 * * *'`), and its own comment says "Once a day instead
  of every 6 hours". The lead should correct section 1 to daily, or confirm
  if the schedule changed back. Kept as written here per review rules.
- **Neon status contradicts itself (checked source:
  `01_Projects/A30_AI_Executive/AI_STATE.md`, live 2026-12-05).** The
  2026-12-03 status banner and `AI_STATE.md` say production data lives in
  Neon and a restore was proven 2026-12-03 (47 tables identical, 3 differing
  only by rows added after the dump). Section 1 still says Neon "contains
  the default empty database ... Neither contains migrated production rows;
  Neon is a prepared destination, not the live database", and section 2
  still says "The production database has not yet been copied" and
  `A30_NEON_MIGRATION_URL` is empty. The banner does warn the sections
  below are partly outdated (written 2026-11-30), but a reader cannot tell
  which Neon statements are current. Lead to reconcile sections 1-2 with
  the banner; nothing changed here.
- **"See `AI_STATE.md`" path is ambiguous.** The file does not exist under
  `Implementation/AI-Platform/` (`AI_STATE.md` and `docs/AI_STATE.md` both
  404 live); it lives at `01_Projects/A30_AI_Executive/AI_STATE.md`. A
  reader following the reference from `docs/` will not find it. Suggest
  giving the repo-relative path.
- **Weekly Neon dump: design confirmed, actual runs not repo-verifiable.**
  `scripts/neon_backup.py` exists live and matches the banner (encrypted
  `pg_dump -Fc` via the Neon API, AES-256-CBC); `docs/BACKUP_STATUS.md`
  documents the weekly external runner and an 8-day max-age default. Whether
  a new dump actually lands on the owner's cloud drive after each run is an
  operational check outside the repo and was not verified here.
- **Scripts and wiring verified live (all HTTP 200, 2026-12-05):**
  `infra/backup/backup_postgres.sh` (custom-format dump, SHA-256,
  `pg_restore --list` check), `infra/backup/restore_postgres.sh`
  (checksum verify, restore into a verification database, RLS check),
  `infra/backup/migrate_render_to_neon.py` (`ai_app_user` role, completion
  marker, Alembic check), `apps/api/render_entrypoint.py`
  (`A30_NEON_MIGRATION_URL` / `A30_MAINTENANCE_MODE` wiring). The
  migration-test run number cited in section 2 (46507910680) was not
  re-verified; the GitHub API returned rate-limited during this check.
- **Not verified, kept as written:** the Render Postgres expiry timestamp
  `2026-12-24T14:15:50Z` (suspension 2026-12-24 / deletion about
  2027-01-07 is corroborated by `AI_STATE.md`, the exact timestamp is not);
  the 2026-12-04 GitHub Actions health claim and run 47226802825 (GitHub
  API rate-limited, could not confirm); the "47 tables matched" wording in
  the banner vs "47 identical row counts" in `AI_STATE.md` (same fact,
  different phrasing — no change).
- **Arabic copy:** no Arabic wording in this file; `arCopy.test.ts` was read
  first per task rules (tanwin-then-alef ًا, `sfStep2` has no "(manifest)")
  and no Arabic decision arose.
- **Open items for the lead:** (1) correct the six-hour probe claim to
  daily; (2) reconcile sections 1-2 Neon/migration status with the
  2026-12-03 banner; (3) fix the `AI_STATE.md` reference path.

Task 192 (branch `muse/p3-disaster-recovery`): second pass, claims against
code or live source. Base: main `3211453d` (live 2026-12-05). Two body fixes
below; everything else is listed here, not silently rewritten. Facts,
numbers and dates stay as written unless a checked source says otherwise.

- **Six-hour probes fixed in the body (verified live:
  `.github/workflows/a30-uptime-monitor.yml` at repo root, 2026-12-05).**
  Section 1 said "scheduled six-hour probes"; the live workflow runs once a
  day (`cron: '23 5 * * *'`) and its own comment says "Once a day instead
  of every 6 hours". Body now says "scheduled daily probes". This closes
  open item (1) from the task-48 note above. The rest of the sentence is
  accurate: the workflow probes the Cloudflare Pages frontend, the Render
  API readiness endpoint and the Pages-to-API proxy, with retries (20x wake
  call, 12x per check) for Free-tier cold starts.
- **`AI_STATE.md` reference fixed in the banner (verified live,
  2026-12-05).** The banner said "See `AI_STATE.md`"; that path 404s under
  `Implementation/AI-Platform/` and under `docs/`. The file lives at
  `01_Projects/A30_AI_Executive/AI_STATE.md` (HTTP 200) and the banner now
  gives that repo-relative path.
- **Neon contradiction still open — not rewritten (checked source:
  `01_Projects/A30_AI_Executive/AI_STATE.md`, refreshed 2026-12-03 ~22:45,
  re-checked by the lead 2026-12-03 ~23:10).** The 2026-12-03 banner and
  `AI_STATE.md` say production data lives in Neon (db
  `a30_ai_platform_migrated`) and a restore was proven 2026-12-03 (50 of 50
  tables, 47 identical row counts, 3 differing only by rows written after
  the dump). Sections 1-2 (written 2026-11-30) still say Neon "contains the
  default empty database ... Neither contains migrated production rows",
  "The production database has not yet been copied" and
  `A30_NEON_MIGRATION_URL` is empty. The banner warns the sections below
  are partly outdated, so the contradiction is flagged, not silently
  rewritten: the current Render env values (`A30_NEON_MIGRATION_URL`,
  `A30_MAINTENANCE_MODE`) are live service state, not repo-verifiable.
  Lead to reconcile sections 1-2 with the banner (task-48 open item 2).
- **Render Free-plan claims verified live (`render.yaml` at
  `Implementation/AI-Platform/`, 2026-12-05):** API service
  `a30-ai-platform-api`, `plan: free`, Docker, runs
  `render_entrypoint.py`; Key Value `a30-ai-platform-redis`, `plan: free`,
  `persistenceMode: off` (section 1 Redis-volatility claim correct);
  database `a30-ai-platform-db`, `plan: free`, `postgresMajorVersion: 16`,
  `ipAllowList: []` (empty allowlist and PG16 claims correct). No separate
  worker service exists in `render.yaml`.
- **Worker co-hosting verified live (`apps/api/render_entrypoint.py`,
  2026-12-05):** the entrypoint spawns the worker as a subprocess
  (`subprocess.Popen([sys.executable, "-m", "worker.main"])`, lines 75-76;
  restarted if it exits, lines 110-112) and skips it in maintenance mode
  (`A30_MAINTENANCE_MODE`, line 74). Section 1 "co-hosted with the Free
  API service and is not an independent always-on worker" is correct.
  The same file reads `A30_NEON_MIGRATION_URL` (line 28, validated as a
  PostgreSQL URL with a database name, lines 43-49) — the wiring claim in
  section 2 is correct.
- **Backup/restore/migration scripts verified live (all HTTP 200,
  2026-12-05):** `infra/backup/backup_postgres.sh` (`pg_dump
  --format=custom`, `sha256sum`, `pg_restore --list` readability check);
  `infra/backup/restore_postgres.sh` (SHA-256 verify, restore into
  verification database `ai_platform_restore_verify`, RLS forced-table
  count check); `infra/backup/migrate_render_to_neon.py` (recreates
  `ai_app_user` with restricted grants, completion marker tied to the
  configured source database, Alembic version comparison, lines 58, 199-219,
  316-322). Section 2's description of all three matches the code.
- **Weekly Neon dump verified as designed, runs not repo-verifiable
  (`scripts/neon_backup.py`, `docs/BACKUP_STATUS.md`, live 2026-12-05):**
  the script does an encrypted `pg_dump -Fc` via the Neon API
  (AES-256-CBC, pbkdf2) and optionally reports to the app;
  `BACKUP_STATUS.md` documents the weekly external runner and an 8-day
  max-age default (`A30_BACKUP_MAX_AGE_DAYS`, default 8) and states the
  cadence lives in the external Instinct backup task, not the repo. Whether
  a new dump actually lands on the owner's cloud drive after each run is
  an operational check outside the repo and was not verified here. Same
  finding as task 48; unchanged.
- **Cited Actions runs exist and show success (run pages, HTTP 200,
  2026-12-05):** migration-test run 46507910680 (section 2) and the
  2026-12-04 health run 47226802825 (banner) both load and show a Success
  status. The GitHub API was rate-limited during this check, so run
  conclusions were read from the run pages, not the API.
- **Section 3 outbox claim not verified against code.** The publisher
  sentence is phrased as a requirement ("the publisher must require a
  reachable broker before marking an outbox row as published"), not as a
  statement of current behaviour, and the section itself says no durable
  consumer-acknowledgement path is currently evidenced. The publisher
  source file was not located from the raw repo (candidate paths under
  `apps/api/` 404; no directory listing available; GitHub API
  rate-limited), so no behaviour claim is made here either way. Lead or a
  code search can pin the file (`worker.main` is spawned by
  `render_entrypoint.py`).
- **Not verified, kept as written:** the Render Postgres expiry timestamp
  `2026-12-24T14:15:50Z` (suspension 2026-12-24 / deletion about
  2027-01-07 is corroborated by `AI_STATE.md`, the exact timestamp is
  not); the banner's "47 tables matched" vs `AI_STATE.md`'s "47 identical
  row counts" (same fact, different phrasing — no change).
- **Arabic copy:** no Arabic wording in this file; no Arabic decision arose.
- **Open items for the lead:** (1) reconcile sections 1-2 Neon/migration
  status with the 2026-12-03 banner (see above); (2) pin the outbox
  publisher source file for the section 3 requirement; (3) nothing else —
  the six-hour claim and the `AI_STATE.md` path are fixed in the body by
  this task.

Task 342 (branch `muse/p10-dr-neon`): Neon contradictions — listed with line
numbers, then fixed in the body. Base: commit `39aaf91` (live 2026-12-05).
Sources checked live at 39aaf91 (all HTTP 200): `docs/BACKUP_STATUS.md`,
`scripts/neon_backup.py`, `01_Projects/A30_AI_Executive/AI_STATE.md`
(refreshed 2026-12-03 ~22:45, re-checked by the lead 2026-12-03 ~23:10),
`.github/workflows/a30-uptime-monitor.yml`, `MASTER_PLAN_FULL_VERSION.md`
(section 5). Line numbers below are the lines at base 39aaf91.

- **Six-hour probes: already fixed in the body, re-verified (not a live
  contradiction any more).** Task 192 changed section 1 to "scheduled daily
  probes" (line 26) and the banner (line 3) says the uptime-monitor workflow
  "runs daily". The live workflow confirms it: `cron: '23 5 * * *'` with the
  comment "Once a day instead of every 6 hours". "Six-hour" now appears only
  in the historical review notes above (tasks 48/192), which record what was
  found and fixed — not live claims. No body change for this item.
- **C1 — Section 1 Neon bullet (line 22) vs the banner (line 3).** Line 22
  said Neon "contains the default empty database ... Neither contains
  migrated production rows; Neon is a prepared destination, not the live
  database". The banner says "Production data lives in Neon (main
  branch)"; `AI_STATE.md` says "Production database is Neon (project A30
  AI Executive, db a30_ai_platform_migrated)"; `scripts/neon_backup.py`
  calls itself an "Encrypted pg_dump of the live Neon database" and dumps
  `NEON_DATABASE` (default `a30_ai_platform_migrated`). Fixed in the body:
  the bullet now states production data lives in Neon in
  `a30_ai_platform_migrated`. The word "empty" for the default database
  was dropped, not re-asserted — no source at this base states whether
  `a30_ai_platform_db` is still empty. Project name, region, PostgreSQL 16
  and both database names kept as written.
- **C2 — Section 2 migration status (line 43) vs the banner (line 3).**
  Line 43 said "The production database has not yet been copied", the
  Render service was "back online against its original Render database",
  "`A30_NEON_MIGRATION_URL` is empty" and "No production rows were moved
  or changed". The banner says production data lives in Neon, a restore
  was proven 2026-12-03 (47 tables matched, 3 differed only by rows added
  after the dump) and "Do not remove `A30_NEON_MIGRATION_URL`" — which
  only makes sense if the variable is set. `AI_STATE.md` agrees:
  "Production database is Neon ... db a30_ai_platform_migrated" and
  "Restore proven 2026-12-03 ... 50 of 50 tables, 47 identical row
  counts, 3 differ only by rows written after the dump". Fixed in the
  body: the paragraph now states the production database was copied to
  Neon. The Render env values are live service state, not repo-verifiable,
  so the body no longer states any value for them and points at the Render
  dashboard instead (same caution task 192 applied).
- **C3 — Section 2 "remaining credential step" (line 45) vs the banner
  (line 3).** Line 45 presented setting `A30_NEON_MIGRATION_URL` as still
  remaining, with "enable maintenance mode, deploy, verify the migration
  marker and counts" still to do, and the Render database to be kept
  "until a separate encrypted backup and restore have been proven". The
  banner says the migration is done (production data lives in Neon),
  "Do not remove `A30_NEON_MIGRATION_URL`", an encrypted dump is on the
  owner's cloud drive and a restore was proven 2026-12-03 — so the step
  and the condition it waited on are both met. Fixed in the body: the
  paragraph now states the step was completed before the 2026-12-03
  status update (inferred from the banner + `AI_STATE.md`: production
  data could only live in Neon via that step) and keeps the
  secret-handling guard ("in Render's secret environment only; do not
  commit it or paste it into chat").
- **C4 — Acceptance item 1 (line 49) and the section 4 checkbox (line 69)
  vs the banner (line 3).** Line 49 listed completing the controlled
  Neon migration as still to do; line 69 left "Neon target populated from
  a verified source dump; schema, row counts, sequences, roles, and
  tenant RLS compared" unchecked. The banner + `AI_STATE.md` say the
  migration is done and the restore proof compared row counts (47
  identical of 50). Fixed in the body: item 1 is marked done
  (2026-12-03); the section 4 checkbox stays unchecked with an
  annotation — the 2026-12-03 proof covers row counts only, so the full
  schema/sequences/roles/RLS comparison after restore is still open.
  No untested success is claimed.
- **C5 — Status line (line 6) vs the banner (line 3).** The status line
  (written 2026-11-30) said only "a CI-only restore test" exists and
  "production backup and recovery are not operationally verified", while
  the banner says a restore of a real dump was proven 2026-12-03 and a
  weekly Neon dump is scheduled. Fixed in the body: the status line now
  records the one proven restore (2026-12-03, 50 of 50 tables) and the
  scheduled weekly dump, and keeps the caution as "not yet verified as a
  repeating routine" — the weekly runs are not repo-verifiable
  (`BACKUP_STATUS.md`: the schedule lives in the external Instinct backup
  task; its D2 check needs a second report after the next weekly run plus
  a decrypting dump). Status words follow `MASTER_PLAN_FULL_VERSION.md`
  section 9: Neon migration **built**; weekly dump **in progress**
  (scheduled, runs not repo-verifiable); the restore is a one-off proof
  (2026-12-03), not a verified routine.
- **"Last reviewed" (line 7)** updated from 2026-11-30 to 2026-12-05 —
  this task reviewed the page against the live sources above.
- **Backup sources re-checked (`docs/BACKUP_STATUS.md`,
  `scripts/neon_backup.py`, live at 39aaf91):** the script dumps the live
  Neon database (`NEON_DATABASE` default `a30_ai_platform_migrated`,
  role default `a30_app`) via the Neon API, `pg_dump -Fc`, AES-256-CBC
  (pbkdf2, 200000 iterations), rejects dumps under 30 table data entries
  (`A30_BACKUP_MIN_TABLES`, default 30), prints `{file, bytes,
  table_data_entries, sha256}` and optionally reports to the app;
  `BACKUP_STATUS.md` documents the weekly external runner, the report
  route (201/401/404) and the 8-day max-age default
  (`A30_BACKUP_MAX_AGE_DAYS`, default 8). No numbers were invented; every
  number in the body fixes above comes from the banner, `AI_STATE.md` or
  these two files. The "47 tables matched" wording in the banner vs "47
  identical row counts" in `AI_STATE.md` is the same fact in different
  phrasing — no change.
- **Not verified, kept as written:** the Render Postgres expiry timestamp
  `2026-12-24T14:15:50Z`; the 2026-12-04 GitHub Actions health claim and
  run 47226802825 (task 192 re-verified both from the run pages; not
  re-checked here); whether a new dump actually lands on the owner's
  cloud drive after each weekly run (operational check outside the repo).
- **Arabic copy:** no Arabic wording in this file; no Arabic decision arose.
- **Open items for the lead:** (1) confirm the Render service env values
  (`A30_NEON_MIGRATION_URL`, `A30_MAINTENANCE_MODE`) in the Render
  dashboard — the body no longer states them; (2) the section 4 Neon
  checkbox stays open until the full schema/sequences/roles/RLS
  comparison after restore is evidenced; (3) the weekly dump's D2 check
  (second report after the next weekly run, dump decrypts) is still
  pending.
