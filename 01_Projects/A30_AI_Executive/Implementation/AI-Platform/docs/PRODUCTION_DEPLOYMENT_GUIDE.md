# Production Deployment Guide (A30 AI Executive)

> **Operational Notice:** Do not declare production or 24/7 readiness until all external gates in `docs/P9_VALIDATION_REPORT.md` (gVisor host verification, live PostgreSQL RLS & pgvector, Web/Android builds, and backup/restore drill) pass on the target production host.

## 1. Prerequisites on Target Host
- Docker Engine + Docker Compose v2
- `gVisor (runsc)` installed and registered in `/etc/docker/daemon.json` (verify via `bash infra/scripts/verify_gvisor.sh`)
- TLS certificates (`fullchain.pem`, `privkey.pem`) mounted at `TLS_CERT_DIR`
- Strong random secrets (`APP_SECRET_KEY` >= 32 bytes, `OAUTH_TOKEN_ENCRYPTION_KEY`, `POSTGRES_ADMIN_PASSWORD`, `POSTGRES_APP_PASSWORD`, `REDIS_PASSWORD`, `GRAFANA_ADMIN_PASSWORD`)

## 2. Deployment Sequence
1. Copy `.env.example` to `.env` and populate all required secrets and explicit `CORS_ALLOWED_ORIGINS` (no `*` wildcard).
2. Verify gVisor on host:
   ```bash
   bash infra/scripts/verify_gvisor.sh
   ```
3. Launch production stack:
   ```bash
   docker compose -f infra/containers/docker-compose.prod.yml up -d --build
   ```
4. Verify health & readiness probes (responses are wrapped in the `{"data": ..., "meta": ...}` envelope):
   - `GET https://<domain>/api/v1/livez` -> `200 {"data":{"status":"alive"}}` (alias `/api/v1/health/live`)
   - `GET https://<domain>/api/v1/readyz` -> `200 {"data":{"status":"ready","db":"ok","worker_heartbeat_age_seconds":<seconds>,"llm_key_present":true,"degraded":[]}}` (alias `/api/v1/health/ready`); returns `503` when the database is not ready.
5. Verify Prometheus & Grafana:
   - Scrape target `/api/v1/metrics/prometheus` on `api:8000` (closed by default since 2026-12-06; set `A30_PROMETHEUS_PUBLIC=1` only on an internal network)
   - Import `infra/monitoring/grafana/dashboards/a30_platform_overview.json`
6. Execute backup & restore drill:
   ```bash
   bash infra/backup/backup_postgres.sh
   bash infra/backup/restore_postgres.sh /backups/postgres/<dump_file>.dump
   ```


## 3. Password reset email delivery

The password reset API remains disabled until a transactional mail sender is configured. Set these API-service environment variables in the deployment platform (never commit credentials):

- `PUBLIC_APP_URL=https://ai-platform-0f4e.onrender.com`
- `SMTP_HOST` — provider SMTP hostname
- `SMTP_PORT=587` and `SMTP_STARTTLS=true` (or configure implicit TLS with `SMTP_USE_SSL=true`)
- `SMTP_USERNAME` and `SMTP_PASSWORD` — provider credentials, when required
- `SMTP_FROM_EMAIL` — verified sender address

Use a verified sender/domain and TLS. The app creates 30-minute, single-use links and returns a generic response that does not disclose whether an email is registered. After configuring credentials, test delivery and token expiry/replay using a dedicated test account before enabling self-service recovery for production users. Current delivery is a best-effort FastAPI background task; it is not a durable mail queue.

## 4. Live Render deployment

The live deployment is defined in `render.yaml`, not by the Docker Compose
path in §2: static web service `AI-Platform`, API service
`a30-ai-platform-api` (Docker, free plan, readiness probe
`/api/v1/readyz`), key-value store `a30-ai-platform-redis`, and database
`a30-ai-platform-db`. Live URLs: web
`https://ai-platform-0f4e.onrender.com`, API
`https://a30-ai-platform-api.onrender.com`. Sections 1–2 above describe the
self-hosted Docker Compose path; for the live deployment, environment
variables are set in `render.yaml` / the Render dashboard, not in `.env`.

## Review notes (2026-12-05)

Task 47 — prod deploy guide review (branch `muse/prod-deploy-guide-review`, base `68c3855`).
Checked `docs/PRODUCTION_DEPLOYMENT_GUIDE.md` against `render.yaml` (read-only),
`infra/containers/docker-compose.prod.yml`, `.env.example`, `apps/api/app/main.py`,
`apps/api/app/envelope.py` and `infra/monitoring/prometheus.yml`, all fetched live
(HTTP 200) from `main`. Body content was not rewritten; mismatches are listed here.

### Mismatches

1. **§3 `PUBLIC_APP_URL` is wrong.** The guide says
   `PUBLIC_APP_URL=https://a30-ai-executive.pages.dev`, but `render.yaml`
   (live, read-only) sets `PUBLIC_APP_URL` to
   `https://ai-platform-0f4e.onrender.com`, and `.env.example` (live) agrees.
   Source: `render.yaml`, `a30-ai-platform-api` envVars; `.env.example:24`.
2. **§2 step 4 health-probe paths are wrong.** The guide says
   `GET https://<domain>/livez` and `GET https://<domain>/readyz`. The API
   defines no root-level `/livez` or `/readyz` routes; the real routes are
   `GET /api/v1/livez` and `GET /api/v1/readyz` (aliases `/api/v1/health/live`
   and `/api/v1/health/ready`). `render.yaml` confirms the readiness path:
   `healthCheckPath: /api/v1/readyz`. Source: `apps/api/app/main.py:440-458`.
   The response shape `{"data": {"status": "alive"}}` itself is correct —
   `ok_response` wraps payloads in `{"data": ...}` (source:
   `apps/api/app/envelope.py:41-49`) — only the paths are wrong.
3. **§2 step 4 `/readyz` example body is incomplete.** The guide shows
   `200 {"data":{"status":"ready"}}`; the real `/api/v1/readyz` also returns
   `db`, `worker_heartbeat_age_seconds`, `llm_key_present` and `degraded`
   fields, and returns 503 when the database is not ready. Source:
   `apps/api/app/main.py:458-495`.
4. **§2 step 1 names the wrong variable.** The guide says to populate explicit
   `ALLOWED_ORIGINS`; no such variable exists. The actual variable is
   `CORS_ALLOWED_ORIGINS` in `render.yaml`, `docker-compose.prod.yml` and
   `.env.example:18`. Source: `render.yaml`, `a30-ai-platform-api` envVars.
5. **Scope gap: the guide covers only the self-hosted Docker Compose path.**
   It never mentions the Render deployment defined in `render.yaml` — the live
   deployment (services `AI-Platform` static web, `a30-ai-platform-api`,
   `a30-ai-platform-redis`, database `a30-ai-platform-db`) — so a reader
   following this guide alone would not reproduce the live deployment. The
   `docker compose -f infra/containers/docker-compose.prod.yml up -d --build`
   command itself is valid for the self-hosted path (file exists live).

### Verified correct (no change)

- §2 step 5 Prometheus scrape: `/api/v1/metrics/prometheus` on `api:8000` —
  matches `apps/api/app/main.py:4698` and `infra/monitoring/prometheus.yml`
  (job `a30_api`, target `api:8000`); the compose service is named `api`.
- §1 secrets list (`APP_SECRET_KEY`, `OAUTH_TOKEN_ENCRYPTION_KEY`,
  `POSTGRES_ADMIN_PASSWORD`, `POSTGRES_APP_PASSWORD`, `REDIS_PASSWORD`,
  `GRAFANA_ADMIN_PASSWORD`) — all present in `.env.example` (live).
- §3 SMTP settings (`SMTP_PORT=587`, `SMTP_STARTTLS=true`,
  `SMTP_USE_SSL=false`) — match `render.yaml` and `.env.example:26-31`.
- Referenced paths all exist live (HTTP 200): `infra/scripts/verify_gvisor.sh`,
  `infra/containers/docker-compose.prod.yml`,
  `infra/monitoring/grafana/dashboards/a30_platform_overview.json`,
  `infra/backup/backup_postgres.sh`, `infra/backup/restore_postgres.sh`
  (takes `<backup_file.dump>` as `$1`, as the guide shows), `.env.example`,
  `docs/P9_VALIDATION_REPORT.md`.
- `TLS_CERT_DIR` is defined in `.env.example:46`; the backup script writes to
  `/backups/postgres` by default, as the guide shows.

Task 205 — second pass, claims against code/live source (branch
`muse/p3-production-deployment-guide`, base `3211453d`). Re-verified all 5
task-47 mismatches against current main and fixed them in the body:

1. **§3 `PUBLIC_APP_URL` fixed** to `https://ai-platform-0f4e.onrender.com`.
   Source: `render.yaml:66-67` (`a30-ai-platform-api` envVars);
   `.env.example:24` agrees. Live check: the web returns HTTP 200 at that URL.
2. **§2 step 4 probe paths fixed** to `/api/v1/livez` and `/api/v1/readyz`
   (aliases `/api/v1/health/live`, `/api/v1/health/ready`). Source:
   `apps/api/app/main.py:440-441,458-459`; `render.yaml:47`
   (`healthCheckPath: /api/v1/readyz`). Live check:
   `https://a30-ai-platform-api.onrender.com/livez` and `/readyz` return 404;
   `/api/v1/livez` and `/api/v1/readyz` return 200.
3. **§2 step 4 `/readyz` example completed** with `db`,
   `worker_heartbeat_age_seconds`, `llm_key_present`, `degraded`, and the
   503-when-the-database-is-down behaviour. Source:
   `apps/api/app/main.py:458-459,484-495`. Live check:
   `{"data":{"status":"ready","db":"ok","worker_heartbeat_age_seconds":265,"llm_key_present":true,"degraded":[]}}`.
4. **§2 step 1 variable fixed** to `CORS_ALLOWED_ORIGINS`. Source:
   `render.yaml:62-63`, `infra/containers/docker-compose.prod.yml:21,113`,
   `.env.example:18`; no `ALLOWED_ORIGINS` variable exists in any checked
   source. The no-`*` advice is guide guidance, not code-enforced
   (`apps/api/app/main.py:258-259` passes `settings.cors_origins_list` through).
5. **Scope gap closed**: new §4 names the live Render deployment. Source:
   `render.yaml` (services `AI-Platform`, `a30-ai-platform-api`,
   `a30-ai-platform-redis`, `a30-ai-platform-db`).

Also verified in this pass (no change):

- §3 reset claims — 30-minute single-use tokens
  (`apps/api/app/main.py:1441`; `apps/api/app/email.py:54`: "within 30 minutes.
  It can only be used once"); generic 202 response that does not disclose
  registration (`main.py:1413`); 503 while delivery is unconfigured
  (`main.py:1422-1423`); delivery via FastAPI `BackgroundTasks`
  (`main.py:1452`); SMTP defaults (`apps/api/app/email.py`: port 587,
  `SMTP_USE_SSL` false, `SMTP_STARTTLS` true).
- §2 step 5 metrics — `/api/v1/metrics/prometheus` on `api:8000`
  (`main.py:4698`; `infra/monitoring/prometheus.yml`, job `a30_api`).
- §1 secrets list and `TLS_CERT_DIR` — all present in `.env.example` (live).
- All referenced paths return HTTP 200 from `main` at this base:
  `infra/scripts/verify_gvisor.sh`,
  `infra/containers/docker-compose.prod.yml`,
  `infra/monitoring/grafana/dashboards/a30_platform_overview.json`,
  `infra/backup/backup_postgres.sh`, `infra/backup/restore_postgres.sh`
  (takes `<backup_file.dump>` as `$1`), `docs/P9_VALIDATION_REPORT.md`.
- No live UI string was removed or altered.
