# Environment variables reference

Every environment variable the A30 code reads, grouped by consumer. Dated 2026-12-05, base main @ 64bee449. Sources: `apps/api/app/config.py` and the `os.getenv` sweep across `apps/`, `packages/`, `scripts/`, and the web build. "render.yaml" in the Declared column means the key is listed in the repo's render.yaml (values stay in the Render dashboard); anything marked secret must never appear in files, logs, or messages.

## API runtime (apps/api, parsed in app/config.py)

| Variable | Default in code | Notes |
| --- | --- | --- |
| APP_ENV | development | production/staging flip lockdown, cookie Secure, and secret-strength validation |
| APP_SECRET_KEY | dev placeholder | Secret. Must be 32+ random chars in staging/production |
| DATABASE_URL | sqlite:///./ai_platform.db | Secret (contains credentials). Postgres in prod, SQLite for dev/tests |
| REDIS_URL | redis://redis:6379/0 | |
| ACCESS_TOKEN_TTL_SECONDS | 900 | |
| REFRESH_TOKEN_TTL_SECONDS | 2592000 (30 days) | |
| CORS_ALLOWED_ORIGINS | localhost Vite origins | Comma-separated; prod lists the web origin only |
| COOKIE_SECURE | false (forced true in staging/prod) | See effective_cookie_secure in config.py |
| COOKIE_SAMESITE | lax | "none" requires Secure in staging/prod |
| MODEL_PROVIDER | auto | auto picks by which LLM key is present |
| WORKER_POLL_INTERVAL_SECONDS | 2 | |
| AGENT_HEARTBEAT_STALE_SECONDS | 90 | Drives the readyz heartbeat age |
| READYZ_DB_CACHE_SECONDS | (small cache) | Caches the readyz DB probe |
| DB_CONNECT_TIMEOUT_SECONDS | driver default | |
| DB_POOL_ENABLED | on | |
| POSTGRES_ENFORCE_APP_ROLE | true | When true, sessions SET LOCAL ROLE ai_app_user |
| RATE_LIMIT_PER_MINUTE | per-route table | Global fallback |
| AUTH_RATE_LIMIT_PER_MINUTE | per-route table | Auth endpoints |
| LOGIN_EMAIL_RATE_LIMIT_PER_MINUTE | per-route table | Per-address login throttle (S01/S02) |
| TRUST_CLIENT_IP_HEADER | off | Only trust proxy IP headers when enabled |
| VOICE_MAX_CONCURRENT | capped | Voice call concurrency |
| MEMORY_CURATION_ACTIVE_LIMIT | bounded | Curation sweep caps |
| MEMORY_NEARDUPE_SCAN_LIMIT | bounded | |
| MEMORY_PIN_LIMIT | bounded | Pinned memory cap (P10 surface) |
| SKILL_DAILY_RUN_LIMIT | bounded | Per-day skill runs |
| A30_LOCKDOWN | off in dev | Never touch per standing rules |
| A30_LOCKDOWN_ALLOWED_EMAILS | empty | Allowlist while lockdown is on |
| A30_REQUIRE_REGISTRATION_CODE | on in prod | Invite/registration code gate |
| A30_MAINTENANCE_MODE | off | |
| A30_PROMETHEUS_PUBLIC | off | Metrics endpoint exposure |
| A30_WEB_URL | unset | Web origin for links in emails |
| PUBLIC_APP_URL | unset | Declared in render.yaml |
| RENDER_GIT_COMMIT | set by Render | Surfaced in the ops status endpoint |

## Integrations (apps/api)

| Variable | Notes |
| --- | --- |
| OPENAI_API_KEY | Secret. One LLM option |
| GEMINI_API_KEY | Secret. The free-tier LLM option |
| GOOGLE_OAUTH_CLIENT_ID | Google sign-in / Gmail path |
| GOOGLE_OAUTH_CLIENT_SECRET | Secret |
| SMTP_HOST, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD, SMTP_FROM_EMAIL, SMTP_USE_SSL, SMTP_STARTTLS | Secret (password). Transactional mail: verification codes, digests, share-summary |
| POSTHOG_HOST, POSTHOG_PROJECT_TOKEN | Server-side analytics; public project token, not a personal API key |
| SUPPORT_EMAIL, SUPPORT_WHATSAPP | Back the /support-contact endpoint (B100); not yet in render.yaml - backlog B113 |

## Worker / skill runner

| Variable | Notes |
| --- | --- |
| APP_ENV | Same semantics as the API |
| SKILL_RUNNER_TOKEN | Secret. Authenticates the skill runner to the API |
| DATABASE_URL / REDIS_URL | Shared with the API |

## Web build time (apps/web, Vite)

| Variable | Notes |
| --- | --- |
| VITE_API_URL | API base; default /api/v1 behind the Pages proxy |
| VITE_POSTHOG_HOST, VITE_POSTHOG_PROJECT_TOKEN | Web analytics; public project token |

## Scripts and ops tooling (scripts/*.py)

| Variable | Notes |
| --- | --- |
| A30_API, A30_MONITOR_URLS, A30_TENANT_SLUG, WEB, API, TOKEN | Probe/smoke script targets and tokens |
| A30_SMOKE_EMAIL, A30_SMOKE_PASSWORD | Secret. QA login for smoke (repo secrets A30_QA_EMAIL/A30_QA_PASSWORD in CI) |
| A30_SMOKE_WRITE_DOCS, A30_SMOKE_WRITE_TASKS | Opt-in write probes on disposable accounts |
| A30_IMPORT_MODEL, A30_IMPORT_PASSWORD, A30_IMPORT_STATE | ChatGPT export converter |
| A30_SEED_PASSWORD | Secret. Seed script |
| A30_BACKUP_REPORT_TENANT_ID, A30_BACKUP_REPORT_TOKEN | Secret. Backup status reporting |
| NEON_API_KEY, NEON_PROJECT_ID, NEON_API_BASE, NEON_CU_LOG | Secret (key). B047 CU-h trend log, read-only |
| RENDER_API_KEY | Secret. Deploy/wake scripts |

## CI-only (workflow env blocks, throwaway)

The Postgres integration workflow sets APP_ENV, APP_SECRET_KEY, DATABASE_URL, TEST_POSTGRES_URL, TEST_POSTGRES_APP_URL, and POSTGRES_APP_PASSWORD to throwaway values for its ephemeral container. They are not real secrets; see `POSTGRES_CI.md`.

## Rules of thumb

- New variable? Add it here, in render.yaml when Render needs it, and give it a safe dev default in config.py.
- Secrets never get committed values, only names. The docs guard test (tests/unit/test_docs_b7.py) enforces this in docs.
- A30_* prefixed vars are project-specific toggles; unprefixed ones are platform/infra conventions.
