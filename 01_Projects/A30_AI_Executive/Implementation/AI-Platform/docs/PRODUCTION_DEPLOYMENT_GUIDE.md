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


## 3. Password reset email delivery

The password reset API remains disabled until a transactional mail sender is configured. The code supports two transports:

**HTTPS API (recommended for the current Render Free service):**
- `EMAIL_PROVIDER=resend`
- `RESEND_API_KEY` — secret API key
- `EMAIL_FROM_EMAIL` — verified sender identity
- `PUBLIC_APP_URL=https://a30-ai-executive.pages.dev`

The Resend adapter sends a minimal plain-text message over HTTPS, uses a token-derived idempotency key, and does not log provider response bodies. The reset token is necessarily present in the email body, so the provider processes credential-equivalent reset-link data; review and accept the provider's data-processing terms before enabling it.

**SMTP (only where outbound SMTP is permitted):**
- `EMAIL_PROVIDER=smtp`
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_STARTTLS=true` (or `SMTP_USE_SSL=true`)
- `SMTP_USERNAME` and `SMTP_PASSWORD`, when required
- `SMTP_FROM_EMAIL` (or shared `EMAIL_FROM_EMAIL`)

**Current Render limitation:** Render Free web services block outbound ports 25, 465, and 587. Therefore the existing SMTP route cannot deliver mail from the current Free API service even when credentials are present; use an HTTPS API provider or move to a plan/provider that permits SMTP. See [Render Free instance limitations](https://render.com/docs/free).

Resend advertises a $0 plan with 3,000 emails/month and a 100/day limit; this is only a provider candidate, not an account that has been created or approved. A verified sender domain and owner acceptance of provider terms/data handling are still required. See [Resend pricing](https://resend.com/pricing).

The app creates 30-minute, single-use links and returns a generic response that does not disclose whether an email is registered. After configuring a provider, test delivery and token expiry/replay using a dedicated test account before enabling self-service recovery for production users. Current delivery is a best-effort FastAPI background task; it is not a durable mail queue.


## 4. Durable internal event transport (NATS JetStream)

The worker uses PostgreSQL as the authoritative outbox, NATS JetStream for durable transport, and PostgreSQL inbox receipts for idempotent consumption. Redis is only the task queue/short-lived coordination layer; it is not the durable event store.

### Broker requirements

- Provision a dedicated authenticated NATS endpoint with TLS and certificate verification. The application requires `NATS_URL` to use `tls://` in production.
- Provision the `A30_EVENTS` stream with subject `a30.events.*`, file storage, and limits retention. Production startup does not create a missing stream; provision it before enabling the worker's NATS connection. Configure finite capacity limits: `max_bytes=536870912` (512 MiB), `max_age=604800` (7 days), `max_msgs=1000000`, and `max_msg_size=1048576` (1 MiB). The worker refuses unbounded or over-budget stream settings. The PostgreSQL outbox remains the replay source if JetStream reaches a retention/capacity limit.
- The worker uses a durable explicit-ack pull consumer named `a30-outbox-inbox-v1`, with a 60-second acknowledgement wait. The application applies its five-delivery terminal-failure threshold and stores dead letters before acknowledging the broker.
- Grant the worker identity only the publish and consume permissions required for `a30.events.<tenant UUID>` subjects and the `A30_EVENTS` stream. Do not grant administrative account permissions to the application identity.
- Set exactly one authentication method on the API/worker deployment: `NATS_USER` plus `NATS_PASSWORD`, or `NATS_TOKEN`. Do not set both methods, set a partial username/password pair, or embed credentials in `NATS_URL`.
- Configure `NATS_URL`, `NATS_USER`, `NATS_PASSWORD`, or `NATS_TOKEN` as unsynchronized deployment secrets. Never put secret values in `.env.example`, render manifests, logs, GitHub Actions output, or this guide.

### Safe activation sequence

1. Provision the broker and stream outside the application deployment; confirm TLS, authentication, file storage, limits retention, and least-privilege publish/consume permissions.
2. Install the endpoint and one authentication method through the deployment platform's secret manager. Do not change production database URLs or apply application migrations as part of broker setup.
3. Verify connectivity from a staging worker first. Confirm that the worker refuses plaintext URLs, missing authentication, mixed authentication methods, embedded URL credentials, and an unprovisioned production stream.
4. Publish a synthetic tenant-scoped event in staging. Verify the stable CloudEvent ID is used for broker deduplication, the tenant subject matches the payload, the inbox receipt and outbox acknowledgement commit atomically, and JetStream is acknowledged only after the database commit.
5. Verify a forced handler failure is NAKed and retried; after the fifth delivery, confirm a tenant-scoped dead-letter row is committed before broker ACK and that the application database role cannot read or delete its payload.
6. Verify task, approval, agent-state, and memory-candidate notifications appear once for the correct tenant user after duplicate delivery. Confirm no approval reason, task input/output, exception detail, or memory content appears in notification text.
7. Enable production only after the staging acceptance evidence, database migration plan, rollback path, and release approval are recorded.

### Operations and recovery

- Monitor pending outbox age/count, publish failures, consumer lag, redelivery counts, dead-letter counts, and worker heartbeat. Alert without logging event payloads, credentials, or personal data.
- If NATS is unavailable, keep the PostgreSQL outbox intact; do not mark events acknowledged or manually delete outbox rows. Restore broker connectivity and allow the worker's stable-ID replay to recover delivery.
- A dead-letter payload is intentionally not readable by the application role. Review and replay require a separately authorized privileged operator workflow; no end-user API or dashboard for dead-letter payloads is currently provided.
- Do not delete/recreate the stream, reset the durable consumer, or purge messages as a troubleshooting shortcut. Preserve the database outbox and investigate inbox/dead-letter state first.

**Current state:** this section is a deployment runbook only. No production NATS provider, endpoint, stream, or credentials have been provisioned. Production event-path acceptance remains blocked until these requirements are completed and verified.


### No-cost provider candidate reviewed

Synadia Cloud Personal is an advertised $0/month managed NATS option with no credit card requirement. The official pricing table lists 2 accounts, 10 connections, 5 GiB standard storage, 10 GiB network data, and a 1 MiB message limit. It has no support SLA; Synadia's FAQ says GDPR compliance is not guaranteed on the free plan and inactive free accounts may be deleted.

- Official pricing: https://docs.synadia.com/cloud/pricing
- Official FAQ: https://docs.synadia.com/cloud/faq
- Decision: candidate only for synthetic staging validation after the account owner accepts the provider terms. Do not send production task, approval, agent, or memory events to this plan until data residency, data-processing terms, security posture, and account ownership are explicitly reviewed and accepted. It is not approved as the production broker.
- No Synadia account was created, no terms were accepted, no credentials were generated, and no event data was transmitted.


## 5. Render Free runtime constraints and always-on worker

The confirmed Render API service is a Free web service. Its `render_entrypoint.py` starts the API and the queue worker as child processes in the same container; this is not an independently scheduled or independently scaled worker.

- Render documents that Free web services spin down after 15 minutes without inbound HTTP/WebSocket traffic, take about one minute to wake, may restart at any time, and have ephemeral filesystems.
- Render's Free plan does not provide separate Background Worker services, persistent disks, or scaling beyond one instance. A worker process co-hosted inside the web service stops when that service spins down or restarts.
- Render Free blocks outbound SMTP ports 25, 465, and 587. The current PR #49 Render manifest still sets `EMAIL_PROVIDER=smtp`, so adding a Resend key alone will not select the HTTPS adapter. Switch to `resend` only after owner approval, provider terms review, sender/domain verification, and explicit secret provisioning. The existing SMTP sender therefore cannot deliver from the current Free service; the new HTTPS email API adapter is the compatible code path, subject to provider approval and verified sender setup.
- Do not use keep-alive pings as a production reliability substitute. An always-on API and independent durable worker require an explicitly approved runtime that supports those guarantees. Do not upgrade or create paid services without the owner's explicit financial approval.
- Official limitations: https://render.com/docs/free

**Current state:** API and worker are co-hosted on the Free service; no independent always-on worker or production SLA is in place. This is a hard production-readiness gap, not a code-only issue.
