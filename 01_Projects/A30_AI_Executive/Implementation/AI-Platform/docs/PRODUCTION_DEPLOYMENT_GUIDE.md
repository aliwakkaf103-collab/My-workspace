# Production Deployment Guide (A30 AI Executive)

> **Operational Notice:** Do not declare production or 24/7 readiness until all external gates in `docs/P9_VALIDATION_REPORT.md` (gVisor host verification, live PostgreSQL RLS & pgvector, Web/Android builds, and backup/restore drill) pass on the target production host.

## 1. Prerequisites on Target Host
- Docker Engine + Docker Compose v2
- `gVisor (runsc)` installed and registered in `/etc/docker/daemon.json` (verify via `bash infra/scripts/verify_gvisor.sh`)
- TLS certificates (`fullchain.pem`, `privkey.pem`) mounted at `TLS_CERT_DIR`
- Strong random secrets (`APP_SECRET_KEY` >= 32 bytes, `OAUTH_TOKEN_ENCRYPTION_KEY`, `POSTGRES_ADMIN_PASSWORD`, `POSTGRES_APP_PASSWORD`, `REDIS_PASSWORD`, `GRAFANA_ADMIN_PASSWORD`)

## 2. Deployment Sequence
1. Copy `.env.example` to `.env` and populate all required secrets and explicit `ALLOWED_ORIGINS` (no `*` wildcard).
2. Verify gVisor on host:
   ```bash
   bash infra/scripts/verify_gvisor.sh
   ```
3. Launch production stack:
   ```bash
   docker compose -f infra/containers/docker-compose.prod.yml up -d --build
   ```
4. Verify health & readiness probes:
   - `GET https://<domain>/livez` -> `200 {"data":{"status":"alive"}}`
   - `GET https://<domain>/readyz` -> `200 {"data":{"status":"ready"}}`
5. Verify Prometheus & Grafana:
   - Scrape target `/api/v1/metrics/prometheus` on `api:8000`
   - Import `infra/monitoring/grafana/dashboards/a30_platform_overview.json`
6. Execute backup & restore drill:
   ```bash
   bash infra/backup/backup_postgres.sh
   bash infra/backup/restore_postgres.sh /backups/postgres/<dump_file>.dump
   ```
