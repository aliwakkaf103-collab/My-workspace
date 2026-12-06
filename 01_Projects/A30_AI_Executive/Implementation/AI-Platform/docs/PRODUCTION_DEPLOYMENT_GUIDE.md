# Production Deployment Guide (A30 AI Executive)

> **Operational Notice:** Do not declare production or 24/7 readiness until all external gates in `../../../../../03_Archive/A30_AI_Executive/docs-history/P9_VALIDATION_REPORT.md` (gVisor host verification, live PostgreSQL RLS & pgvector, Web/Android builds, and backup/restore drill) pass on the target production host.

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

- `PUBLIC_APP_URL=https://a30-ai-executive.pages.dev`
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
`https://a30-ai-executive.pages.dev`, API
reached through the same Pages origin (proxied to the Railway mirror; the old Render addresses are suspended). Sections 1–2 above describe the
self-hosted Docker Compose path; for the live deployment, environment
variables are set in `render.yaml` / the Render dashboard, not in `.env`.
