# Environment variables reference

Base commit: `64bee44`. All entries were read from the code at that commit
(see "Sources" at the bottom). This page lists **only** variables the code
actually reads — `os.getenv` / `os.environ.get` in Python, `import.meta.env`
in the web client, `process.env` in the Vite dev server, and Cloudflare Pages
`context.env` bindings. Values that only appear in example files or compose
files but are never read by the app are listed separately under
"Declared but not read by app code".

Conventions used below:

- **Default** is the value the code uses when the variable is unset. An empty
  default (`""`) usually means the feature is off or the value is required.
- **Where set** names the place that provides the value in each deployment:
  `render.yaml` (Render service), `.env` (local Docker Compose), or the
  Render / Cloudflare dashboard where no file sets it.
- Boolean-style flags accept `1` / `true` / `yes` (and `on` where noted);
  anything else counts as off, unless the row says otherwise.
- `not verified` means the source could not be read from the fetched copy at
  base `64bee44`; it is not a guess.

## Core — API settings (`apps/api/app/config.py`)

`Settings` is built once at import time; `validate_security_config()` in the
same file re-reads the same variables at startup and fails closed in
`production` / `staging`.

| Variable | Default | Where set | Read at |
|---|---|---|---|
| `APP_ENV` | `production` (changed 2026-12-06; was `development`) | `render.yaml` API service: `production`; `.env.example`: `development`; Compose: `development` (dev) / `production` (prod) | `config.py:18` (`Settings`), `config.py:55` (`validate_security_config()`), and throughout the API/worker (see rows below) |
| `APP_SECRET_KEY` | `dev-secret-change-in-production` (insecure dev default; production requires a random secret of at least 32 chars) | `render.yaml`: `generateValue: true`; `.env.example` (placeholder) | `config.py:19`, `config.py:56`; also `security.py:85,97,136,156` (token sign/verify) and `services/crypto_vault.py:13` (fallback when `OAUTH_TOKEN_ENCRYPTION_KEY` is unset) |
| `ACCESS_TOKEN_TTL_SECONDS` | `900` | `.env.example`: `900` | `config.py:20` |
| `REFRESH_TOKEN_TTL_SECONDS` | `2592000` (30 days) | `.env.example`: `2592000` | `config.py:21` |
| `DATABASE_URL` | Local SQLite file URL — exact path **not verified** (see "Not verified") | Built at startup by `apps/api/render_entrypoint.py` (see "Database — startup" below); Compose sets it explicitly for `api` / `worker` / `migrate` | `config.py:22`; `db.py:671` (`_active_db_url()`); `migrations/env.py:11` (Alembic) |
| `REDIS_URL` | `redis://redis:6379/0` | `render.yaml`: `fromService` `a30-ai-platform-redis`; Compose: `redis://:${REDIS_PASSWORD}@redis:6379/0` | `config.py:23`; `worker/queue.py:29`; `worker/main.py:993` (`run_forever()`); `readiness.py:44` (`_read_stamp()`) |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | `render.yaml`: `https://ai-platform-0f4e.onrender.com`; prod Compose requires an explicit HTTPS origin | `config.py:24`, `config.py:57` |
| `COOKIE_SECURE` | unset (off) | `render.yaml`: `"true"`; prod Compose: `"true"` | `config.py:25`, `config.py:68` |
| `COOKIE_SAMESITE` | `lax` | `.env.example`: `lax` | `config.py:26`, `config.py:63` |
| `MODEL_PROVIDER` | `auto` | `render.yaml`: `gemini`; `.env.example` not set | `config.py:27`, `config.py:85`; `worker/main.py:168` (`_default_model_provider()`), `worker/main.py:988` (`run_forever()`); `providers/router.py:70`; `providers/embeddings.py:178` (fallback) |
| `WORKER_POLL_INTERVAL_SECONDS` | `2` | `.env.example`: `2` | `config.py:28` |
| `AGENT_HEARTBEAT_STALE_SECONDS` | `90` | `.env.example`: `90` | `config.py:29` |
| `OPENAI_API_KEY` | `""` (none) | `render.yaml`: not set; `.env.example` (empty); prod Compose passes it through, preflight requires it or `GEMINI_API_KEY` | `config.py:87` (`validate_security_config()` — required when provider is `openai`, or when provider is `auto` and no key exists); `readiness.py:12` (`llm_key_present()`); `providers/router.py:79`; `providers/embeddings.py:182` |
| `GEMINI_API_KEY` | `""` (none) | `render.yaml`: `sync: false` (dashboard-managed); `.env.example` (empty) | `config.py:88`; `readiness.py:12`; `providers/router.py:80`; `providers/embeddings.py:188`; `services/voice.py:16` (`_gemini_key()`) |
| `OAUTH_TOKEN_ENCRYPTION_KEY` | none — falls back to `APP_SECRET_KEY` | `render.yaml`: `generateValue: true`; `.env.example` (placeholder) | `services/crypto_vault.py:13` (`_derive_fernet_key()`) |

## Database — startup (`apps/api/render_entrypoint.py`, `main()`)

The entrypoint builds `DATABASE_URL` before starting the API and writes it
back into `os.environ`. It prefers `MIGRATION_DATABASE_URL`, then
`A30_NEON_MIGRATION_URL`, then a URL assembled from `DB_HOST` / `DB_PORT` /
`DB_NAME` / `POSTGRES_APP_PASSWORD`.

| Variable | Default | Where set | Read at |
|---|---|---|---|
| `MIGRATION_DATABASE_URL` | `""` | `render.yaml`: `fromDatabase` `a30-ai-platform-db` `connectionString` | `render_entrypoint.py:23` |
| `A30_NEON_MIGRATION_URL` | `""` | `render.yaml`: `sync: false` (dashboard-managed) | `render_entrypoint.py:28` |
| `DB_HOST` | `""` | `render.yaml`: `fromDatabase` `host` | `render_entrypoint.py:25` |
| `DB_PORT` | `5432` | `render.yaml`: `fromDatabase` `port` | `render_entrypoint.py:26` |
| `DB_NAME` | `""` | `render.yaml`: `fromDatabase` `database` | `render_entrypoint.py:27` |
| `POSTGRES_APP_PASSWORD` | `""` | `render.yaml`: `generateValue: true` | `render_entrypoint.py:24` |
| `PORT` | `10000` | Provided by the Render platform (not in `render.yaml`) | `render_entrypoint.py:90` |
| `RENDER_GIT_COMMIT` | `""` | Provided by the Render platform | `main.py:1725` (`admin_health()` — first 8 chars reported) |

## Database — pool and behaviour (`apps/api/app/db.py`)

| Variable | Default | Where set | Read at |
|---|---|---|---|
| `DB_CONNECT_TIMEOUT_SECONDS` | `10` (clamped 1–120) | Not set anywhere in the repo | `db.py:680` (`_pg_connect_timeout()`) |
| `DB_POOL_ENABLED` | `true` | Not set anywhere in the repo | `db.py:705` (`_get_pool()`) |
| `DB_POOL_MAX_SIZE` | `5` (clamped 1–50) | Not set anywhere in the repo | `db.py:715` via `_env_int("DB_POOL_MAX_SIZE", 5, 1, 50)` |
| `DB_POOL_MIN_SIZE` | `1` (clamped 0–50, capped at max size) | Not set anywhere in the repo | `db.py:716` via `_env_int("DB_POOL_MIN_SIZE", 1, 0, 50)` |
| `DB_POOL_TIMEOUT_SECONDS` | `30` (clamped 1–300) | Not set anywhere in the repo | `db.py:724` via `_env_int("DB_POOL_TIMEOUT_SECONDS", 30, 1, 300)` |
| `DB_POOL_MAX_IDLE_SECONDS` | `300` (clamped 10–3600) | Not set anywhere in the repo | `db.py:725` via `_env_int("DB_POOL_MAX_IDLE_SECONDS", 300, 10, 3600)` |
| `POSTGRES_ENFORCE_APP_ROLE` | `true` | `render.yaml`: `"true"` | `db.py:802,809` (`_translate_qmark_to_pyformat()`) |

## Analytics (`apps/api/app/analytics.py`, module level)

| Variable | Default | Where set | Read at |
|---|---|---|---|
| `POSTHOG_PROJECT_TOKEN` | `""` (analytics disabled; a warning is logged unless `APP_ENV` is `production`) | `.env.example` (empty) | `analytics.py:9` |
| `POSTHOG_HOST` | `https://us.i.posthog.com` | `.env.example`: `https://us.i.posthog.com` | `analytics.py:10` |

## Email — SMTP (`apps/api/app/email.py`, `_required_config()`)

| Variable | Default | Where set | Read at |
|---|---|---|---|
| `SMTP_HOST` | `""` | `render.yaml`: `sync: false` (dashboard-managed); `.env.example` (empty) | `email.py:11` |
| `SMTP_PORT` | `587` | `render.yaml`: `"587"`; `.env.example`: `587` | `email.py:16` |
| `SMTP_USERNAME` | `""` | `render.yaml`: `sync: false`; `.env.example` (empty) | `email.py:14` |
| `SMTP_PASSWORD` | `""` | `render.yaml`: `sync: false`; `.env.example` (empty) | `email.py:15` |
| `SMTP_FROM_EMAIL` | `""` | `render.yaml`: `sync: false`; `.env.example` (empty) | `email.py:12` |
| `SMTP_USE_SSL` | `false` | `render.yaml`: `"false"`; `.env.example`: `false` | `email.py:17` |
| `SMTP_STARTTLS` | `true` | `render.yaml`: `"true"`; `.env.example`: `true` | `email.py:18` |
| `PUBLIC_APP_URL` | `""` in `email.py` | `render.yaml`: `https://ai-platform-0f4e.onrender.com`; `.env.example` same URL | `email.py:13`; `services/transactional_mail.py:376` (`public_app_url()`) |

## Email — transactional mail (`apps/api/app/services/transactional_mail.py`)

| Variable | Default | Where set | Read at |
|---|---|---|---|
| `A30_MAIL_FROM` | `""` | Not set anywhere in the repo | `transactional_mail.py:144` (`owner_gmail_token()`), `:302` (`_send_with_channels()`); `services/security_digest.py:107` (`send_weekly_digest()` — fallback recipient when `A30_DIGEST_TO` is unset) |
| `A30_MAIL_RETRY_ATTEMPTS` | `3` total tries | Not set anywhere in the repo | `transactional_mail.py:223` via `_env_int("A30_MAIL_RETRY_ATTEMPTS", 3)` in `_retry_delays()` |
| `A30_MAIL_RETRY_BASE_DELAY` | `1.0` seconds (doubles per retry) | Not set anywhere in the repo | `transactional_mail.py:225` (`_retry_delays()`) |
| `A30_MAIL_RATE_PER_RECIPIENT_HOUR` | `10` sends per rolling hour across all kinds (`0` disables this dimension) | Not set anywhere in the repo | `transactional_mail.py:266` via `_env_int("A30_MAIL_RATE_PER_RECIPIENT_HOUR", 10)` in `check_mail_rate_guard()` |
| `A30_MAIL_RATE_PER_KIND_HOUR` | `5` sends per rolling hour for one kind to one recipient (`0` disables this dimension) | Not set anywhere in the repo | `transactional_mail.py:267` via `_env_int("A30_MAIL_RATE_PER_KIND_HOUR", 5)` in `check_mail_rate_guard()` |
| `GOOGLE_OAUTH_CLIENT_ID` | `""` | Not set anywhere in the repo (see OAuth section) | `transactional_mail.py:54` (`_refresh_gmail_token()`); `main.py:5323` (`google_oauth_browser_callback()`) |
| `GOOGLE_OAUTH_CLIENT_SECRET` | `""` | Not set anywhere in the repo | `transactional_mail.py:55` (`_refresh_gmail_token()`); `main.py:5324` (`google_oauth_browser_callback()`) |

## OAuth (`apps/api/app/main.py`, `packages/providers/providers/oauth.py`)

`main.py` builds the names dynamically — `{provider}_OAUTH_CLIENT_ID` and
`{provider}_OAUTH_CLIENT_SECRET` (`start_oauth_connect()`, `main.py:5239`;
`finish_oauth_callback()`, `main.py:5418`). The only providers registered in
`oauth.py` (`OAUTH_PROVIDERS`) are `google` and `microsoft`, so in practice
the names are `GOOGLE_OAUTH_CLIENT_ID` / `GOOGLE_OAUTH_CLIENT_SECRET` and
`MICROSOFT_OAUTH_CLIENT_ID` / `MICROSOFT_OAUTH_CLIENT_SECRET`.

| Variable | Default | Where set | Read at |
|---|---|---|---|
| `GOOGLE_OAUTH_CLIENT_ID` | `""` | Not set anywhere in the repo | `main.py:5239,5418` (dynamic); `main.py:5323`; `transactional_mail.py:54` |
| `GOOGLE_OAUTH_CLIENT_SECRET` | `""` | Not set anywhere in the repo | `main.py:5239,5418` (dynamic); `main.py:5324`; `transactional_mail.py:55` |
| `MICROSOFT_OAUTH_CLIENT_ID` | `""` | Not set anywhere in the repo — **not verified** whether it is set anywhere at all (see "Not verified") | `main.py:5239,5418` (dynamic only; the name never appears literally in the code) |
| `MICROSOFT_OAUTH_CLIENT_SECRET` | `""` | Not set anywhere in the repo — **not verified** | `main.py:5239,5418` (dynamic only) |
| `GOOGLE_SIGNIN_CLIENT_ID` | `""` | Not set anywhere in the repo | `services/google_signin.py:30` (`google_signin_config()`) |
| `GOOGLE_SIGNIN_CLIENT_SECRET` | `""` | Not set anywhere in the repo | `services/google_signin.py:31` |
| `GOOGLE_SIGNIN_REDIRECT_URI` | `""` | Not set anywhere in the repo | `services/google_signin.py:32` |
| `OAUTH_ALLOWED_REDIRECT_URIS` | `http://localhost:5173/oauth/callback,https://app.a30-executive.local/oauth/callback,com.a30.executive://oauth/callback,https://a30-ai-platform-api.onrender.com/api/v1/integrations/google/callback` | Not set anywhere in the repo | `providers/oauth.py:67` (`get_allowed_redirect_uris()`) |

Note: `GOOGLE_SIGNIN_CLIENT_ID` / `GOOGLE_SIGNIN_CLIENT_SECRET` are a separate
pair from `GOOGLE_OAUTH_CLIENT_ID` / `GOOGLE_OAUTH_CLIENT_SECRET`; the code
reads both pairs in different flows.

## Rate limits (`apps/api/app/rate_limit.py`, `apps/api/app/route_limits.py`)

| Variable | Default | Where set | Read at |
|---|---|---|---|
| `RATE_LIMIT_PER_MINUTE` | `120` | Not set anywhere in the repo | `rate_limit.py:44` |
| `AUTH_RATE_LIMIT_PER_MINUTE` | `20` | Not set anywhere in the repo | `rate_limit.py:49` |
| `LOGIN_EMAIL_RATE_LIMIT_PER_MINUTE` | `10` | Not set anywhere in the repo | `rate_limit.py:58` |
| `ROUTE_LIMIT_<NAME>_PER_MINUTE` | Per-route built-in (see below); an env value only wins if it is a positive integer | Not set anywhere in the repo | `route_limits.py:25` (`_rl()`) |

Built-in per-route limits for `ROUTE_LIMIT_<NAME>_PER_MINUTE`:

| `<NAME>` | Default | Route |
|---|---|---|
| `AUTH_LOGIN` | 20 | `POST /api/v1/auth/session` |
| `EMAIL_CODE_REQUEST` | 10 | `POST /api/v1/auth/email-code/request` |
| `EMAIL_CODE_VERIFY` | 20 | `POST /api/v1/auth/email-code/verify` |
| `UPLOAD_DOCUMENT` | 30 | `POST /api/v1/documents/upload` |
| `UPLOAD_CHAT_IMAGE` | 30 | `POST /api/v1/chat/attachments` |
| `VOICE_TRANSCRIBE` | 30 | `POST /api/v1/chat/transcribe` |
| `VOICE_TTS` | 60 | `POST /api/v1/chat/tts` |
| `CHAT_SEND` | 60 | `POST /api/v1/conversations/{id}/messages` |

## Feature flags and operations (API)

| Variable | Default | Where set | Read at |
|---|---|---|---|
| `A30_MAINTENANCE_MODE` | `false` | Not set anywhere in the repo | `main.py:278` (`maintenance_mode_middleware()`); `render_entrypoint.py:74` |
| `A30_LOCKDOWN` | unset — when unset, lockdown follows `APP_ENV` (on in `production`/`staging`) | Not set anywhere in the repo | `lockdown.py:20` (`lockdown_enabled()`) |
| `A30_LOCKDOWN_ALLOWED_EMAILS` | `""` (no allowed emails) | Not set anywhere in the repo | `lockdown.py:27` (`allowed_emails()`) |
| `A30_REQUIRE_REGISTRATION_CODE` | unset — required in `production`/`staging`, off in development | Not set anywhere in the repo | `main.py:898` (`registration_code_required()`) |
| `A30_WEB_URL` | `https://ai-platform-0f4e.onrender.com` | Not set anywhere in the repo | `main.py:905` (`_web_url()`) |
| `A30_PROMETHEUS_PUBLIC` | `0` (closed; changed 2026-12-06) | Not set anywhere in the repo | `deps.py:108` (`prometheus_public()`) |
| `TRUST_CLIENT_IP_HEADER` | unset — `CF-Connecting-IP` in `staging`/`production`, otherwise no trusted header | Not set anywhere in the repo | `client_ip.py:31` (`_header_name()`) |
| `SUPPORT_EMAIL` | none (`None`) | Not set anywhere in the repo | `support_api.py:29` (`register_support_contact()`) |
| `SUPPORT_WHATSAPP` | none (`None`) | Not set anywhere in the repo | `support_api.py:30` (`register_support_contact()`) |
| `READYZ_DB_CACHE_SECONDS` | `30` | Not set anywhere in the repo | `main.py:466` (`health_ready()`) |
| `MEMORY_PIN_LIMIT` | `10` (clamped 1–50) | Not set anywhere in the repo | `memory_pins.py:20` (`pin_limit()`) |
| `MEMORY_CURATION_ACTIVE_LIMIT` | `500` (clamped 1–5000) | Not set anywhere in the repo | `main.py:3291` (`_load_active_memory_items()`) |
| `MEMORY_NEARDUPE_SCAN_LIMIT` | `500` (clamped 1–5000) | Not set anywhere in the repo | `main.py:3441` (`_extract_memory_candidates()`) |
| `VOICE_MAX_CONCURRENT` | `4` | Not set anywhere in the repo | `main.py:3558` (`transcribe_voice()`) |
| `SKILL_DAILY_RUN_LIMIT` | `30` (clamped 1–1000) | Not set anywhere in the repo | `skill_foundry_api.py:129` (`daily_run_limit()`) |
| `A30_BACKUP_REPORT_TOKEN` | `""` | Not set anywhere in the repo | `backup_status.py:36` (`report_config()`) |
| `A30_BACKUP_REPORT_TENANT_ID` | `""` | Not set anywhere in the repo | `backup_status.py:37` (`report_config()`) |
| `A30_DIGEST_TO` | `""` (falls back to `A30_MAIL_FROM`) | Not set anywhere in the repo | `services/security_digest.py:107` (`send_weekly_digest()`) |
| `A30_GMAIL_EXPIRY_WARN_DAYS` | `2` | Not set anywhere in the repo | `services/gmail_token_maintenance.py:36` (`_warn_days()`) |
| `A30_MONITOR_STUCK_HOURS` | `6` | Not set anywhere in the repo | `services/monitors.py:24` (module level) |
| `A30_BACKUP_MAX_AGE_DAYS` | `8` | Not set anywhere in the repo | `services/monitors.py:113` (`default_fetch()`) |
| `A30_MONITOR_URLS` | `""` (comma-separated list; empty means no URLs) | Not set anywhere in the repo | `services/monitors.py:165` (`run_monitors()`) |
| `A30_MEMORY_AUTOCURATE` | `true` | Not set anywhere in the repo | `services/memory_curation.py:33` (`auto_curate_enabled()`) |
| `A30_MEMORY_AUTOCURATE_MIN_CONFIDENCE` | `0.65` | Not set anywhere in the repo | `services/memory_curation.py:38` (`min_confidence()`) |
| `A30_MEMORY_MIN_CONFIDENCE_<CATEGORY>` | unset — falls back to `A30_MEMORY_AUTOCURATE_MIN_CONFIDENCE` plus a per-category delta (`preference` −0.10, `profile` −0.05, `task` +0.10) | Not set anywhere in the repo | `services/memory_curation.py:51` (`min_confidence_for()`) |
| `A30_MAX_CHILD_TASKS` | `8` (clamped 1–50) | Not set anywhere in the repo | `services/task_tree.py:36` (`max_children()`) |
| `A30_CONVERSATION_RETENTION_DAYS` | `30` | Not set anywhere in the repo | `services/conversation_retention.py:22` (module level) |
| `A30_CREDENTIAL_SWEEP_MARGIN_DAYS` | `14` | Not set anywhere in the repo | `services/credential_sweep.py:20` (module level) |
| `A30_BUDGET_WARN_PCT` | `80` | Not set anywhere in the repo | `services/budget_warnings.py:16` (module level) |
| `KNOWLEDGE_FULL_SCAN_MAX` | `2000` | Not set anywhere in the repo | `services/knowledge.py:16` (module level) |
| `KNOWLEDGE_ANN_CANDIDATES` | `200` | Not set anywhere in the repo | `services/knowledge.py:17` (module level) |

`APP_ENV` is also read directly (default `production` unless noted (changed 2026-12-06)) at:
`analytics.py:51` (`scrub_event()`), `db.py:853` (`get_connection()`),
`db.py:905` (`init_db()`), `db.py:997`, `email.py:28` (`_required_config()`),
`lockdown.py:22`, `main.py:239` (module level — docs/schema off in
production), `main.py:901`, `security.py:36` (`hash_password()`),
`services/transactional_mail.py:350` (`_send_with_channels()`),
`providers/llm.py:315` (`_post_with_retry()`),
`providers/router.py:69` (`calculate_cost_usd()`),
`providers/embeddings.py:177` (`get_embedding_provider()`),
`worker/skill_sandbox.py:81` (`selected_free_adapter()`),
`worker/skill_sandbox.py:256`.

## Worker (`apps/worker/worker/`)

All interval constants below are module level in `worker/main.py`. The worker
also reads the shared `Settings` (`apps/api/app/config.py`) and the provider
variables in `packages/providers/` (see "Providers" below).

| Variable | Default | Where set | Read at |
|---|---|---|---|
| `A30_GMAIL_MAINTENANCE_INTERVAL_SECONDS` | `21600` (6 h) | Not set anywhere in the repo | `worker/main.py:872` |
| `A30_RETENTION_SWEEP_INTERVAL_SECONDS` | `21600` (6 h) | Not set anywhere in the repo | `worker/main.py:874` |
| `A30_CREDENTIAL_SWEEP_INTERVAL_SECONDS` | `86400` (24 h) | Not set anywhere in the repo | `worker/main.py:889` |
| `A30_BUDGET_WARN_INTERVAL_SECONDS` | `3600` (1 h) | Not set anywhere in the repo | `worker/main.py:907` |
| `A30_SUPERVISOR_SCAN_ENABLED` | `false` | Not set anywhere in the repo | `worker/main.py:925` |
| `A30_SUPERVISOR_SCAN_INTERVAL_SECONDS` | `300` (5 min) | Not set anywhere in the repo | `worker/main.py:926` |
| `A30_MONITORS_ENABLED` | `false` | Not set anywhere in the repo | `worker/main.py:949` |
| `A30_MONITORS_INTERVAL_SECONDS` | `900` (15 min) | Not set anywhere in the repo | `worker/main.py:950` |
| `WORKER_IDLE_MAX_SECONDS` | `60` | Not set anywhere in the repo | `worker/main.py:970` |
| `WORKER_IDLE_MIN_SECONDS` | `5` | Not set anywhere in the repo | `worker/main.py:971` |
| `SKILL_EXEC_ADAPTER` | `""` (disabled; the only accepted value is `gateway_mediated`) | Not set anywhere in the repo | `worker/skill_sandbox.py:59` (constant `ADAPTER_ENV`), read at `:76` (`selected_free_adapter()`) |
| `SKILL_EXEC_ACK_WEAKER_ISOLATION` | `""` (must be `1` in `staging`/`production` when the adapter is enabled) | Not set anywhere in the repo | `worker/skill_sandbox.py:60` (constant `ADAPTER_ACK_ENV`), read at `:81` (`selected_free_adapter()`) |

## Providers (`packages/providers/providers/`)

Used by both the API and the worker.

| Variable | Default | Where set | Read at |
|---|---|---|---|
| `EMBEDDING_PROVIDER` | `MODEL_PROVIDER`, else `dev` | Not set anywhere in the repo | `embeddings.py:178` (`get_embedding_provider()`) |
| `EMBEDDING_DIMENSIONS` | `1536` | Not set anywhere in the repo | `embeddings.py:179` |
| `EMBEDDING_MODEL` | `""` (provider default) | Not set anywhere in the repo | `embeddings.py:191` |
| `DEV_EMBEDDING_DIMENSIONS` | `64` | Not set anywhere in the repo | `embeddings.py:197` |
| `MODEL_PRICING_JSON` | unset (built-in model catalog is used; a malformed value is logged and ignored) | Not set anywhere in the repo | `router.py:33` (`load_pricing_catalog()`) |
| `VOICE_TIMEOUT_SECONDS` | `20` | Not set anywhere in the repo | `voice.py:132` (`transcribe_audio()`), `voice.py:211` (`synthesize_speech()`) |
| `VOICE_TRANSCRIBE_MODEL` | `gemini-3.5-flash-lite` | Not set anywhere in the repo | `voice.py:145` (`transcribe_audio()`) |
| `TTS_MODEL` | `gemini-3.8-flash-lite-tts` | Not set anywhere in the repo | `voice.py:221` (`synthesize_speech()`) |
| `TTS_VOICE` | `Kore` | Not set anywhere in the repo | `voice.py:222` (`synthesize_speech()`) |

## Web build (`apps/web/`)

Only `VITE_`-prefixed variables are embedded in the browser bundle. They are
read at **build time**; changing one requires a rebuild. The web service in
`render.yaml` has **no `envVars` block**, so these are not set by
`render.yaml` — they must come from the build environment / Render dashboard
(**not verified** — see "Not verified"). `apps/web/.env.example` documents
all three.

| Variable | Default | Where set | Read at |
|---|---|---|---|
| `VITE_API_URL` | `/api/v1` | `apps/web/.env.example`: `/api/v1`; Compose `web` service: `http://api:8000`; `vite.config.ts:22` uses it as the dev-server proxy target, falling back to `http://localhost:8000` | `src/api/client.ts:5`; `src/attachments/uploadWithProgress.ts:12`; `src/analytics.ts:135`; `src/App.tsx:592`; `src/wave8/StatusPage.tsx:20`; `vite.config.ts:22` (`process.env.VITE_API_URL`) |
| `VITE_POSTHOG_PROJECT_TOKEN` | `""` (analytics disabled) | `apps/web/.env.example` (empty) | `src/analytics.ts:123`; also read as a Cloudflare Pages binding in `functions/analytics-config.ts` (see below) |
| `VITE_POSTHOG_HOST` | `https://us.i.posthog.com` | `apps/web/.env.example`: `https://us.i.posthog.com` | `src/analytics.ts:124`; also `functions/analytics-config.ts` |

`src/vite-env.d.ts` declares exactly these three `VITE_` variables, and a
grep over all of `apps/web/src/` and `apps/web/tests/` at base `64bee44`
found no other `import.meta.env.VITE_*` reads. `import.meta.env.DEV` /
`import.meta.env.PROD` also appear (Vite built-ins, not project variables).

## Cloudflare Pages functions (`apps/web/functions/`)

These run on Cloudflare Pages, not on Render, and read `context.env`
bindings — not `VITE_` build-time variables.

| Variable | Default | Where set | Read at |
|---|---|---|---|
| `API_ORIGIN` | none — the proxy returns 503 `API_PROXY_NOT_CONFIGURED` when unset; must be an HTTPS origin without a path | Cloudflare Pages dashboard (**not verified**) | `functions/api/[[path]].ts:10` (`onRequest()`) |
| `VITE_POSTHOG_PROJECT_TOKEN` | `""` | Cloudflare Pages dashboard (**not verified**) | `functions/analytics-config.ts` (`onRequest()`) |
| `VITE_POSTHOG_HOST` | `https://us.i.posthog.com` | Cloudflare Pages dashboard (**not verified**) | `functions/analytics-config.ts` (`onRequest()`) |

The web client falls back to `/analytics-config` (Cloudflare Pages) or
`/api/v1/analytics/config` (API runtime) when the `VITE_` values are not
injected at build time — see the comment at the top of
`apps/web/.env.example`.

## Declared but not read by app code

These appear in config files but no Python, TypeScript, or Vite code at base
`64bee44` reads them. They are consumed by the surrounding infrastructure,
not the application.

| Variable | Where it appears | Consumed by |
|---|---|---|
| `POSTGRES_DB` | `.env.example` (`ai_platform`); Compose `postgres` service | Postgres container (`POSTGRES_DB`, healthcheck) |
| `POSTGRES_ADMIN_USER` | `.env.example` (`postgres`); Compose | Postgres container (`POSTGRES_USER`, healthcheck) |
| `POSTGRES_ADMIN_PASSWORD` | `.env.example`; prod Compose preflight; `infra/containers/validate-production-env.sh` (required, min. 16 chars, no placeholder) | Postgres container; preflight check |
| `POSTGRES_APP_PASSWORD` | Also read by the API entrypoint — see "Database — startup" | Postgres role password; preflight check (min. 16 chars) |
| `REDIS_PASSWORD` | `.env.example`; Compose `redis` / `api` / `worker`; preflight (min. 16 chars) | Redis container (`--requirepass`) |
| `GRAFANA_ADMIN_USER` | `.env.example` (`admin`); prod Compose | Grafana (`GF_SECURITY_ADMIN_USER`) |
| `GRAFANA_ADMIN_PASSWORD` | `.env.example`; prod Compose preflight (min. 16 chars) | Grafana (`GF_SECURITY_ADMIN_PASSWORD`) |
| `TLS_CERT_DIR` | `.env.example` (`../../certs`); prod Compose (required) | Nginx TLS volume mount; preflight checks `fullchain.pem` / `privkey.pem` under it (`validate-production-env.sh`) |
| `TLS_CERT_MOUNT` | `validate-production-env.sh` (default `/certs`) | Preflight script only |

Dev/test tooling only (not the shipped app): `A30_API_ANALYTICS_CONFIG_URL`,
`A30_WEB_URL`, `A30_POSTHOG_SMOKE_TIMEOUT_MS` (default `480000`),
`A30_CHROME_PATH` — read by `apps/web/scripts/posthog-live-smoke.mjs`;
`CI` — read by `apps/web/playwright.config.ts:3`. `scripts/*.py` were not
surveyed for this page (see "Not verified").

## Not verified

- The exact default SQLite path for `DATABASE_URL` in `config.py:22` — the
  fetched copy confirmed the default is a local SQLite URL, but the exact
  path could not be read from it.
- Whether `MICROSOFT_OAUTH_CLIENT_ID` / `MICROSOFT_OAUTH_CLIENT_SECRET` are
  set anywhere: the names only exist as the dynamic
  `{provider}_OAUTH_CLIENT_ID` / `{provider}_OAUTH_CLIENT_SECRET` pattern in
  `main.py:5239,5418`, and neither `render.yaml` nor `.env.example` sets
  them.
- Whether `VITE_API_URL`, `VITE_POSTHOG_PROJECT_TOKEN`, and
  `VITE_POSTHOG_HOST` are set in the Render dashboard for the static web
  service: `render.yaml` has no `envVars` for that service.
- Whether `API_ORIGIN`, `VITE_POSTHOG_PROJECT_TOKEN`, and
  `VITE_POSTHOG_HOST` are set in the Cloudflare Pages dashboard for the
  `functions/` bindings.
- The worker container entrypoint (`infra/containers/Dockerfile.worker`)
  was not checked for environment handling; only `apps/worker/worker/*.py`
  was surveyed.
- `scripts/*.py` environment reads were not surveyed — `scripts/check_env_drift.py`
  scans `apps/`, `packages/`, and `scripts/` for `os.getenv` /
  `os.environ[...]` and compares them with `render.yaml`, so re-running it
  is the check for drift.

## Review notes (2026-12-05)

- `render.yaml` declares 23 keys for the API service and every one of them
  is read by the code, so `scripts/check_env_drift.py --strict` should pass
  on the declared-but-unread side at base `64bee44`; the drift is in the
  other direction — of the roughly 110 distinct variable names the code
  reads (plus the two dynamic `ROUTE_LIMIT_<NAME>_PER_MINUTE` and
  `A30_MEMORY_MIN_CONFIDENCE_<CATEGORY>` patterns), 87 are not declared in
  `render.yaml` and 74 are set nowhere in `render.yaml`, either
  `.env.example`, or either compose file. Most have safe defaults.
- The web service has no `envVars` in `render.yaml`, so the three `VITE_`
  variables and the Cloudflare `API_ORIGIN` binding depend on dashboard
  settings that are not in the repo and could not be verified here.
- Two different Google OAuth pairs exist: `GOOGLE_OAUTH_CLIENT_ID` /
  `GOOGLE_OAUTH_CLIENT_SECRET` (OAuth connect flow and Gmail token refresh)
  and `GOOGLE_SIGNIN_CLIENT_ID` / `GOOGLE_SIGNIN_CLIENT_SECRET` (Google
  sign-in); they are read in different places and neither pair is set in
  `render.yaml` or `.env.example`.
- Two different sender addresses exist: `SMTP_FROM_EMAIL` (password-reset
  mail, `email.py`) and `A30_MAIL_FROM` (transactional mail and the weekly
  digest fallback, `transactional_mail.py`); only the first is set in
  `render.yaml`.
- `DATABASE_URL` has two lives: a local SQLite default in `config.py` for
  development, and a value built at startup by `render_entrypoint.py` from
  the Render database bindings; the entrypoint overwrites `os.environ`.
- `APP_SECRET_KEY` is both the session/token secret and the fallback key
  material for `OAUTH_TOKEN_ENCRYPTION_KEY` (`crypto_vault.py:13`).
- `MODEL_PROVIDER=gemini` is set in `render.yaml`, but `GEMINI_API_KEY`
  itself is `sync: false`, so the provider setting is useless until the key
  is added in the Render dashboard.
- `A30_MONITORS_ENABLED` and `A30_SUPERVISOR_SCAN_ENABLED` both default to
  off, so the worker's monitor and supervisor loops do not run unless an
  operator turns them on.

## Sources

- Repo `aliwakkaf103-collab/My-workspace`, base commit `64bee44`,
  platform root `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`.
- `render.yaml`, `.env.example`, `apps/web/.env.example`,
  `infra/containers/docker-compose.yml`,
  `infra/containers/docker-compose.prod.yml`,
  `infra/containers/validate-production-env.sh`,
  `infra/containers/Dockerfile.web` (sets no environment variables),
  `scripts/check_env_drift.py`.
- All files under `apps/api/app/` (including `services/`), `apps/worker/worker/`,
  `packages/providers/providers/`, `apps/api/render_entrypoint.py`,
  `migrations/env.py` — grepped for `os.getenv`, `os.environ.get`,
  `os.environ[...]`, plus `_env_int(...)` call sites and dynamic
  `f"…{…}…"` names.
- All files under `apps/web/src/` and `apps/web/tests/` — grepped for
  `import.meta.env.*` and `process.env.*`; `apps/web/vite.config.ts`,
  `apps/web/src/vite-env.d.ts`, `apps/web/functions/analytics-config.ts`,
  `apps/web/functions/api/[[path]].ts`, `apps/web/index.html`,
  `apps/web/package.json`, `apps/web/playwright.config.ts`,
  `apps/web/scripts/posthog-live-smoke.mjs`,
  `apps/web/scripts/prepare-posthog-sourcemaps.mjs`,
  `apps/web/scripts/check-bundle-budget.mjs`.
