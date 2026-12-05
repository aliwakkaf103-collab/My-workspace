# Contract: environment variable names

Shared contract for M1 to M12. Read at base `origin/main` `b59ecd23`. Names only. Defaults, meanings and the code that reads each name are in `docs/ENV_VARS_REFERENCE.md`, which is the source. This page lists the 129 names documented there, grouped by its sections, so a milestone can say which names it adds or reads.

## Rules

1. Never commit a value, a key, a token or a connection string. Names only, in code, docs, tests and HANDOFFs.
2. A new variable needs a row in `docs/ENV_VARS_REFERENCE.md` and, for deploy-level variables, a matching key in `render.yaml`. `scripts/check_env_drift.py --strict` fails when they disagree.
3. Boolean variables accept `1`, `true` or `yes` (the house rule in `ENV_VARS_REFERENCE.md`).
4. A variable that changes behaviour defaults to the behaviour of the last release, so an unset variable changes nothing.
5. A milestone HANDOFF lists new names under "env names" and does not edit the names of another milestone.
6. Web variables are compile-time (Vite). Do not put a secret in one.
7. `A30_WORKER_DISABLED` turns the worker off; see [events-and-queue.md](events-and-queue.md).

## Names at this base

### Core runtime

`DATABASE_URL`, `APP_ENV`, `APP_SECRET_KEY`, `PORT`, `RENDER_GIT_COMMIT`, `REDIS_URL`, `PUBLIC_APP_URL`, `A30_WEB_URL`, `CORS_ALLOWED_ORIGINS`

### Deploy entrypoint (Render boot)

`MIGRATION_DATABASE_URL`, `A30_NEON_MIGRATION_URL`, `POSTGRES_APP_PASSWORD`, `POSTGRES_ENFORCE_APP_ROLE`, `DB_HOST`, `DB_PORT`, `DB_NAME`, `A30_MAINTENANCE_MODE`, `A30_WORKER_DISABLED`

### Database pool and connectivity

`DB_POOL_ENABLED`, `DB_POOL_MAX_SIZE`, `DB_POOL_MIN_SIZE`, `DB_POOL_TIMEOUT_SECONDS`, `DB_POOL_MAX_IDLE_SECONDS`, `DB_CONNECT_TIMEOUT_SECONDS`, `READYZ_DB_CACHE_SECONDS`

### Authentication, registration, lockdown

`ACCESS_TOKEN_TTL_SECONDS`, `REFRESH_TOKEN_TTL_SECONDS`, `COOKIE_SECURE`, `COOKIE_SAMESITE`, `A30_REQUIRE_REGISTRATION_CODE`, `A30_LOCKDOWN`, `A30_LOCKDOWN_ALLOWED_EMAILS`, `A30_SEED_PASSWORD`, `TRUST_CLIENT_IP_HEADER`

### Rate limits

`RATE_LIMIT_PER_MINUTE`, `AUTH_RATE_LIMIT_PER_MINUTE`, `LOGIN_EMAIL_RATE_LIMIT_PER_MINUTE`

### Model providers and embeddings

`MODEL_PROVIDER`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `MODEL_PRICING_JSON`, `EMBEDDING_PROVIDER`, `EMBEDDING_MODEL`, `EMBEDDING_DIMENSIONS`, `DEV_EMBEDDING_DIMENSIONS`

### Voice

`TTS_MODEL`, `TTS_VOICE`, `VOICE_TRANSCRIBE_MODEL`, `VOICE_MAX_CONCURRENT`, `VOICE_TIMEOUT_SECONDS`

### Google sign-in and OAuth integrations

`GOOGLE_SIGNIN_CLIENT_ID`, `GOOGLE_SIGNIN_CLIENT_SECRET`, `GOOGLE_SIGNIN_REDIRECT_URI`, `GOOGLE_OAUTH_CLIENT_ID`, `GOOGLE_OAUTH_CLIENT_SECRET`, `OAUTH_ALLOWED_REDIRECT_URIS`, `OAUTH_TOKEN_ENCRYPTION_KEY`

### Outbound email (SMTP)

`SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM_EMAIL`, `SMTP_STARTTLS`, `SMTP_USE_SSL`, `A30_MAIL_FROM`, `A30_MAIL_RETRY_BASE_DELAY`, `A30_DIGEST_TO`

### Memory and knowledge tuning

`MEMORY_PIN_LIMIT`, `MEMORY_CURATION_ACTIVE_LIMIT`, `MEMORY_NEARDUPE_SCAN_LIMIT`, `KNOWLEDGE_ANN_CANDIDATES`, `KNOWLEDGE_FULL_SCAN_MAX`, `A30_MEMORY_AUTOCURATE`, `A30_MEMORY_AUTOCURATE_MIN_CONFIDENCE`

### Background worker and scheduled jobs

`WORKER_POLL_INTERVAL_SECONDS`, `WORKER_IDLE_MIN_SECONDS`, `WORKER_IDLE_MAX_SECONDS`, `AGENT_HEARTBEAT_STALE_SECONDS`, `A30_BUDGET_WARN_INTERVAL_SECONDS`, `A30_BUDGET_WARN_PCT`, `A30_CREDENTIAL_SWEEP_INTERVAL_SECONDS`, `A30_CREDENTIAL_SWEEP_MARGIN_DAYS`, `A30_RETENTION_SWEEP_INTERVAL_SECONDS`, `A30_CONVERSATION_RETENTION_DAYS`, `A30_GMAIL_MAINTENANCE_INTERVAL_SECONDS`, `A30_GMAIL_EXPIRY_WARN_DAYS`, `A30_MONITORS_ENABLED`, `A30_MONITORS_INTERVAL_SECONDS`, `A30_MONITOR_URLS`, `A30_MONITOR_STUCK_HOURS`, `A30_SUPERVISOR_SCAN_ENABLED`, `A30_SUPERVISOR_SCAN_INTERVAL_SECONDS`, `A30_BACKUP_MAX_AGE_DAYS`, `A30_BACKUP_REPORT_TENANT_ID`, `A30_BACKUP_REPORT_TOKEN`

### Skills and task tree

`SKILL_RUNNER_TOKEN`, `SKILL_DAILY_RUN_LIMIT`, `A30_MAX_CHILD_TASKS`

### Analytics and metrics

`POSTHOG_PROJECT_TOKEN`, `POSTHOG_HOST`, `A30_PROMETHEUS_PUBLIC`

### Support contact

`SUPPORT_EMAIL`, `SUPPORT_WHATSAPP`

### Ops and maintenance scripts only

`ADMIN_URL`, `SOURCE_DB`, `TARGET_DB`, `PG_BIN`, `NEON_API_KEY`, `NEON_PROJECT_ID`, `NEON_API_BASE`, `NEON_CU_LOG`, `RENDER_API_KEY`, `A30_API`, `API`, `WEB`, `TOKEN`, `A30_EMAIL`, `A30_PASSWORD`, `A30_TENANT_SLUG`, `A30_SMOKE_EMAIL`, `A30_SMOKE_PASSWORD`, `A30_SMOKE_WRITE_TASKS`, `A30_SMOKE_WRITE_DOCS`, `A30_IMPORT_MODEL`, `A30_IMPORT_PASSWORD`, `A30_IMPORT_STATE`

### Web build (Vite, compile-time)

`VITE_API_URL`, `VITE_POSTHOG_HOST`, `VITE_POSTHOG_PROJECT_TOKEN`

## Not verified

The list was extracted by script from the first column of each table in `docs/ENV_VARS_REFERENCE.md`. Rules 1 to 3 are the "House rules" of that page; the script was not run. Variables read in code but missing from the reference page are not listed. Rule 4 is a proposal, not an existing repo rule.
