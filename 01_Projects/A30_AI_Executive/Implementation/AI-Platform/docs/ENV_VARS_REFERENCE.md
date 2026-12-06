# Environment variables reference

Every variable the code reads (apps, packages, scripts, infra, migrations, web build), grouped by area. Defaults are the literal defaults in the code; "(none)" means the code supplies no default and the feature stays off or refuses to start until the variable is set. Names and defaults only: never put real values in this file or in git. Deployed values live in Render/Neon dashboards and the owner's password manager.

Source of truth: the code itself. `scripts/check_env_drift.py` compares code reads against `render.yaml`; this document is the human-readable companion. Last full sweep: 2026-12-05 against main 3fd81b54.

## Core runtime

| Variable | Default | Read by / purpose |
| --- | --- | --- |
| `DATABASE_URL` | `sqlite:///./ai_platform.db` | Runtime database. Must be a PostgreSQL URL in production (SQLite is rejected when `APP_ENV=production`). Set by the entrypoint: migration owner URL for alembic, then the restricted `ai_app_user` URL for API and worker. |
| `APP_ENV` | `production` (changed 2026-12-06; set `APP_ENV=development` for local runs, tests use `test`) | Environment name. `production`/`staging` turn on strict security validation (secret length, CORS, cookies, PG-only database). |
| `APP_SECRET_KEY` | `dev-secret-change-in-production` | Session/token signing key. Production refuses known-insecure or short (<32 chars) values. |
| `PORT` | `10000` | HTTP port uvicorn binds (Render provides it). |
| `RENDER_GIT_COMMIT` | (empty) | Deployed commit SHA, shown in health/version output. Provided by Render. |
| `REDIS_URL` | `redis://redis:6379/0` | Optional cache/queue backend; empty disables. |
| `PUBLIC_APP_URL` | (none) | Public web origin used in outbound emails (password reset links). Required together with SMTP settings for email sending. |
| `A30_WEB_URL` | `https://a30-ai-executive.pages.dev` | Web app origin used for links the API builds (the old Render origin is suspended). |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Comma-separated allowed web origins. `*` is rejected; must be non-empty in production/staging. |

## Deploy entrypoint (Render boot)

| Variable | Default | Read by / purpose |
| --- | --- | --- |
| `MIGRATION_DATABASE_URL` | (none) | Render PostgreSQL owner URL used as migration source and for alembic upgrades before the Neon cutover. Optional once the Neon migration marker is completed. |
| `A30_NEON_MIGRATION_URL` | (none) | Neon destination URL. When set, boot migrates from Render to Neon (idempotently) and then runs from Neon; when the completion marker exists, the Render source is skipped entirely. |
| `POSTGRES_APP_PASSWORD` | (none) | Password for the restricted `ai_app_user` runtime role (min 24 chars). |
| `POSTGRES_ENFORCE_APP_ROLE` | `true` | When true, runtime connections must use the restricted role on PostgreSQL. |
| `DB_HOST` | (none) | Render database host for the runtime URL (pre-Neon path). |
| `DB_PORT` | `5432` | Render database port for the runtime URL. |
| `DB_NAME` | (none) | Render database name for the runtime URL (pre-Neon path). |
| `A30_MAINTENANCE_MODE` | `false` | Runs the API alone with maintenance responses; no background worker. |
| `A30_WORKER_DISABLED` | `false` | Runs the API alone (no worker) WITHOUT the maintenance 503: for small hosts and mirrors. |

## Database pool and connectivity

| Variable | Default | Read by / purpose |
| --- | --- | --- |
| `DB_POOL_ENABLED` | `true` | Per-process psycopg connection pool for PostgreSQL. `false` disables pooling. |
| `DB_POOL_MAX_SIZE` | `5` | Maximum pooled connections per process (allowed range 1-50). |
| `DB_POOL_MIN_SIZE` | `1` | Minimum idle pooled connections (0-50, capped at max size). |
| `DB_POOL_TIMEOUT_SECONDS` | `30` | Wait for a free pooled connection before PoolTimeout (1-300). |
| `DB_POOL_MAX_IDLE_SECONDS` | `300` | Idle lifetime after which pooled connections are recycled (10-3600). |
| `DB_CONNECT_TIMEOUT_SECONDS` | `10` | Fail-fast timeout when opening an unpooled PostgreSQL connection (1-120). |
| `READYZ_DB_CACHE_SECONDS` | `30` | Cache window for the readiness probe's database check. |

## Authentication, registration, lockdown

| Variable | Default | Read by / purpose |
| --- | --- | --- |
| `ACCESS_TOKEN_TTL_SECONDS` | `900` | Access token lifetime. |
| `REFRESH_TOKEN_TTL_SECONDS` | `2592000` | Refresh token lifetime (30 days). |
| `COOKIE_SECURE` | (empty, dev) / `true` (validation) | Secure cookie flag. Production/staging refuse `SameSite=None` without it. |
| `COOKIE_SAMESITE` | `lax` | Cookie SameSite mode: `lax`, `strict`, or `none`. |
| `A30_REQUIRE_REGISTRATION_CODE` | (none) | When set, registration requires an email code. |
| `A30_LOCKDOWN` | (none) | Lockdown mode: only allow-listed emails can register/sign in. |
| `A30_LOCKDOWN_ALLOWED_EMAILS` | (empty) | Comma-separated allow-list for lockdown mode and fresh-database owner seeding (migration 0022). |
| `A30_SEED_PASSWORD` | (none) | Development seed user password; without it no dev seed is created. |
| `TRUST_CLIENT_IP_HEADER` | (none) | Trust the proxy client-IP header for rate limiting (only behind a trusted proxy). |

## Rate limits

| Variable | Default | Read by / purpose |
| --- | --- | --- |
| `RATE_LIMIT_PER_MINUTE` | `120` | General API rate limit per client. |
| `AUTH_RATE_LIMIT_PER_MINUTE` | `20` | Auth endpoints rate limit. |
| `LOGIN_EMAIL_RATE_LIMIT_PER_MINUTE` | `10` | Email-code login request limit. |

## Model providers and embeddings

| Variable | Default | Read by / purpose |
| --- | --- | --- |
| `MODEL_PROVIDER` | `auto` | LLM provider selection (`auto`, `openai`, `gemini`, `dev`). |
| `OPENAI_API_KEY` | (empty) | OpenAI provider key. |
| `GEMINI_API_KEY` | (empty) | Gemini provider key. |
| `MODEL_PRICING_JSON` | (none) | Optional JSON override for per-model token pricing used in cost attribution. |
| `EMBEDDING_PROVIDER` | `MODEL_PROVIDER` or `dev` | Embedding provider selection. |
| `EMBEDDING_MODEL` | (empty) | Embedding model name override. |
| `EMBEDDING_DIMENSIONS` | `1536` | Embedding vector dimensions; must match the `vector(1536)` column. |
| `DEV_EMBEDDING_DIMENSIONS` | `1536` | Dimensions for the deterministic dev embedding provider. |

## Voice

| Variable | Default | Read by / purpose |
| --- | --- | --- |
| `TTS_MODEL` | `gemini-3.8-flash-lite-tts` | Text-to-speech model. |
| `TTS_VOICE` | `Kore` | Text-to-speech voice. |
| `VOICE_TRANSCRIBE_MODEL` | `gemini-3.5-flash-lite` | Speech-to-text transcription model. |
| `VOICE_MAX_CONCURRENT` | `4` | Concurrent voice operations. |
| `VOICE_TIMEOUT_SECONDS` | `20` | Voice operation timeout. |

## Google sign-in and OAuth integrations

| Variable | Default | Read by / purpose |
| --- | --- | --- |
| `GOOGLE_SIGNIN_CLIENT_ID` | (empty) | Google sign-in (account login) client id. |
| `GOOGLE_SIGNIN_CLIENT_SECRET` | (empty) | Google sign-in client secret. |
| `GOOGLE_SIGNIN_REDIRECT_URI` | (empty) | Google sign-in callback URL. |
| `GOOGLE_OAUTH_CLIENT_ID` | (empty) | Gmail integration OAuth client id. |
| `GOOGLE_OAUTH_CLIENT_SECRET` | (empty) | Gmail integration OAuth client secret. |
| `OAUTH_ALLOWED_REDIRECT_URIS` | localhost + app + API callback list | Comma-separated allowed OAuth redirect targets. |
| `OAUTH_TOKEN_ENCRYPTION_KEY` | (none) | Encryption key for stored OAuth tokens; required before tokens are persisted. |

## Outbound email (SMTP)

| Variable | Default | Read by / purpose |
| --- | --- | --- |
| `SMTP_HOST` | (empty) | SMTP server. Required with `SMTP_FROM_EMAIL` and `PUBLIC_APP_URL` to send mail. |
| `SMTP_PORT` | `587` | SMTP port. |
| `SMTP_USERNAME` | (empty) | SMTP login. |
| `SMTP_PASSWORD` | (empty) | SMTP password. |
| `SMTP_FROM_EMAIL` | (empty) | Sender address. |
| `SMTP_STARTTLS` | `true` | Upgrade SMTP with STARTTLS. |
| `SMTP_USE_SSL` | `false` | Use implicit TLS instead of STARTTLS. |
| `A30_MAIL_FROM` | (empty) | From-header override for outbound mail. |
| `A30_MAIL_RETRY_BASE_DELAY` | `1.0` | Base delay (seconds) for the mail retry backoff (P25). |
| `A30_DIGEST_TO` | (none) | Digest recipient for scheduled summary mail. |

## Memory and knowledge tuning

| Variable | Default | Read by / purpose |
| --- | --- | --- |
| `MEMORY_PIN_LIMIT` | `10` | Maximum pinned memories per user. |
| `MEMORY_CURATION_ACTIVE_LIMIT` | `500` | Active memories scanned per curation pass. |
| `MEMORY_NEARDUPE_SCAN_LIMIT` | `500` | Rows scanned for near-duplicate detection. |
| `KNOWLEDGE_ANN_CANDIDATES` | `200` | Approximate-nearest-neighbor candidate count. |
| `KNOWLEDGE_FULL_SCAN_MAX` | `2000` | Cap before falling back from full scan. |
| `A30_MEMORY_AUTOCURATE` | `true` | Automatic memory curation on writes. |
| `A30_MEMORY_AUTOCURATE_MIN_CONFIDENCE` | `0.65` | Minimum confidence for auto-curated memories. |

## Background worker and scheduled jobs

| Variable | Default | Read by / purpose |
| --- | --- | --- |
| `WORKER_POLL_INTERVAL_SECONDS` | `2` | Queue poll interval. |
| `WORKER_IDLE_MIN_SECONDS` | `5` | Minimum backoff when the queue is idle. |
| `WORKER_IDLE_MAX_SECONDS` | `60` | Maximum backoff when the queue is idle. |
| `AGENT_HEARTBEAT_STALE_SECONDS` | `90` | Heartbeat age after which an agent instance counts as stale. |
| `A30_BUDGET_WARN_INTERVAL_SECONDS` | `3600` | Interval between budget warning checks. |
| `A30_BUDGET_WARN_PCT` | `80` | Spend percentage that triggers a budget warning. |
| `A30_CREDENTIAL_SWEEP_INTERVAL_SECONDS` | `86400` | Interval between credential expiry sweeps. |
| `A30_CREDENTIAL_SWEEP_MARGIN_DAYS` | `14` | Warn this many days before a credential expires. |
| `A30_RETENTION_SWEEP_INTERVAL_SECONDS` | `21600` | Interval between retention sweeps. |
| `A30_CONVERSATION_RETENTION_DAYS` | `30` | Conversation soft-delete retention window. |
| `A30_GMAIL_MAINTENANCE_INTERVAL_SECONDS` | `21600` | Interval between Gmail token maintenance runs. |
| `A30_GMAIL_EXPIRY_WARN_DAYS` | (empty) | Warn window for Gmail token expiry; empty disables. |
| `A30_MONITORS_ENABLED` | `false` | Enable the HTTP uptime monitors. |
| `A30_MONITORS_INTERVAL_SECONDS` | `900` | Interval between monitor checks. |
| `A30_MONITOR_URLS` | (empty) | Comma-separated URLs to monitor. Public hosts only (SSRF guard). |
| `A30_MONITOR_ALLOW_PRIVATE` | (unset) | `1` lets monitors fetch private or loopback hosts (operator only; the local dry run sets it). Redirects are never followed either way. |
| `A30_MONITOR_STUCK_HOURS` | `6` | Age after which a stuck monitor run is flagged. |
| `A30_SUPERVISOR_SCAN_ENABLED` | `false` | Enable the supervisor scan loop. |
| `A30_SUPERVISOR_SCAN_INTERVAL_SECONDS` | `300` | Interval between supervisor scans. |
| `A30_BACKUP_MAX_AGE_DAYS` | `8` | Alert when the newest backup is older than this. |
| `A30_BACKUP_REPORT_TENANT_ID` | (empty) | Tenant that receives backup-status reports. |
| `A30_BACKUP_REPORT_TOKEN` | (empty) | Auth token for posting backup reports. |

## Skills and task tree

| Variable | Default | Read by / purpose |
| --- | --- | --- |
| `SKILL_RUNNER_TOKEN` | (empty) | Shared secret for the skill runner service (`X-Runner-Token` header, constant-time compared). Unset means the runner refuses requests. |
| `SKILL_DAILY_RUN_LIMIT` | (empty) | Per-day skill execution cap; empty means no cap. |
| `A30_MAX_CHILD_TASKS` | `8` | Maximum subtasks a task can fan out to. |

## Analytics and metrics

| Variable | Default | Read by / purpose |
| --- | --- | --- |
| `POSTHOG_PROJECT_TOKEN` | (empty) | PostHog project token; empty disables analytics capture. |
| `POSTHOG_HOST` | `https://us.i.posthog.com` | PostHog ingestion host. |
| `A30_PROMETHEUS_PUBLIC` | `0` | Metrics endpoint is closed by default (since 2026-12-06); it requires a session with `usage:read`. `1` opens it for an internal scraper. |

## Support contact

| Variable | Default | Read by / purpose |
| --- | --- | --- |
| `SUPPORT_EMAIL` | (none) | Support email shown in the app (P17). |
| `SUPPORT_WHATSAPP` | (none) | Support WhatsApp number shown in the app (P17). |

## Ops and maintenance scripts only

These are read by scripts and infra tooling, never by the running API or worker.

| Variable | Default | Read by / purpose |
| --- | --- | --- |
| `ADMIN_URL` | (required) | `infra/backup/restore_rehearsal.py`: admin libpq URI; its database name is replaced per rehearsal. |
| `SOURCE_DB` | `a30_test` | Restore rehearsal source database name. |
| `TARGET_DB` | `a30_restore_rehearsal` | Restore rehearsal target database name. |
| `PG_BIN` | (empty) | Directory containing pg_dump/pg_restore when not on PATH. |
| `NEON_API_KEY` | (empty) | Neon console API key (compute-usage tracking). |
| `NEON_PROJECT_ID` | (empty) | Neon project id for the console API. |
| `NEON_API_BASE` | `https://console.neon.tech/api/v2` | Neon console API base URL. |
| `NEON_CU_LOG` | `neon_cu_daily.csv` | Output CSV for the Neon compute-usage log. |
| `RENDER_API_KEY` | (empty) | Render API key for deploy/ops scripts. |
| `A30_API` | `https://a30-ai-executive.pages.dev/api/v1` | API base URL for smoke/control scripts (Pages proxy to the API mirror). |
| `API` | `https://a30-ai-executive.pages.dev` | API origin for older smoke scripts (through the Pages proxy). |
| `WEB` | `https://a30-ai-executive.pages.dev` | Web origin for smoke scripts. |
| `TOKEN` | (empty) | Bearer token for one-off API scripts. |
| `A30_EMAIL` | (required) | `scripts/phone_control_smoke.py` login email. |
| `A30_PASSWORD` | (required) | `scripts/phone_control_smoke.py` login password. |
| `A30_TENANT_SLUG` | (empty) | Tenant slug for smoke scripts. |
| `A30_SMOKE_EMAIL` | (empty) | Smoke-test account email. |
| `A30_SMOKE_PASSWORD` | (empty) | Smoke-test account password. |
| `A30_SMOKE_WRITE_TASKS` | (none) | Enable write-path task creation in smoke tests. |
| `A30_SMOKE_WRITE_DOCS` | (none) | Enable write-path document creation in smoke tests. |
| `A30_IMPORT_MODEL` | `gemini-3.5-flash-lite` | Model used by the ChatGPT export importer. |
| `A30_IMPORT_PASSWORD` | (none) | Passphrase protecting an import run. |
| `A30_IMPORT_STATE` | `/tmp/w/chatgpt_import_state.json` | Import progress state file. |

## Web build (Vite, compile-time)

Read by the frontend at build time via `import.meta.env`; they are baked into the bundle.

| Variable | Default | Purpose |
| --- | --- | --- |
| `VITE_API_URL` | (none) | API base URL the web app calls. |
| `VITE_POSTHOG_HOST` | (none) | PostHog host for web analytics. |
| `VITE_POSTHOG_PROJECT_TOKEN` | (none) | PostHog token for web analytics. |

## House rules

1. Never commit values. A variable named here is documentation; its value lives in the deploy platform.
2. Adding a variable to code means adding a row here and (for deploy-level ones) a `render.yaml` key, or `scripts/check_env_drift.py --strict` complains.
3. Boolean flags accept `1/true/yes` (case-insensitive) unless a row says otherwise.

## Web research (M5)

| Variable | Default | Meaning |
|---|---|---|
| `A30_SEARCH_PROVIDER` | `off` | `off`, `brave` or `tavily` |
| `A30_SEARCH_API_KEY` | unset | Provider key (secret, free tier) |
| `A30_SEARCH_DAILY_LIMIT` | `20` | Searches per tenant per UTC day |
| `A30_FETCH_MAX_BYTES` | tool default | Max bytes per fetched page |
| `A30_FETCH_TIMEOUT_SECONDS` | tool default | Fetch timeout |

## Monitors (M8)

| Variable | Default | Meaning |
|---|---|---|
| `A30_MONITORS_MAX_PER_TENANT` | `10` | Authorized site monitors per tenant |
| `A30_MONITORS_MIN_INTERVAL_MINUTES` | `15` | Floor documented for the API (also enforced by the request schema) |
