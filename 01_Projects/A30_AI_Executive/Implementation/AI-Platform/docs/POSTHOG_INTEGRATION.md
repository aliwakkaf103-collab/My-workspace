# PostHog integration — A30 AI Executive

**Status:** Web SDK and direct API ingestion verified; web source-map symbol set uploaded; Android Release build, R8 mapping upload, and mapping artifact retention verified in CI.  
**Project:** A30 AI Executive (PostHog US Cloud)  
**Checked:** 2026-11-30 UTC

## Scope

PostHog is used for product analytics and exception tracking. It is not a replacement for infrastructure uptime monitoring, Render health checks, Prometheus, or alerting.

### Web client

The Vite/React client loads the official PostHog JavaScript library (`array.js`) from the PostHog asset host derived from the configured host. It first uses build-time Vite variables; if those are unavailable, it obtains the public ingestion configuration from the Cloudflare Pages Function `/analytics-config` or the API endpoint `/api/v1/analytics/config`. Configure these variables on every web deployment target:

- `VITE_POSTHOG_PROJECT_TOKEN`
- `VITE_POSTHOG_HOST=https://us.i.posthog.com`

The project token is a client-side ingestion key, not a personal API key. Keep it in the hosting provider's environment configuration rather than committing it to Git. The API configuration endpoint returns only this public ingestion key and host; it never returns personal API keys or user data. If the token is absent, production builds and app startup continue without analytics; development emits a warning.

Automatic pageview capture is provided by the SDK. Click/text interaction autocapture is disabled by design (`autocapture: false` in `analytics.ts`) because chat content is on screen. The app additionally captures `app_screen_viewed` for internal navigation and identifies a signed-in user by the stable database user ID. Browser API requests carry PostHog distinct/session IDs so server-side events can be correlated with the originating session. Logout resets the PostHog identity.

### API service

Configure:

- `POSTHOG_PROJECT_TOKEN`
- `POSTHOG_HOST=https://us.i.posthog.com`

The optional Python SDK client is created once per process. FastAPI/ASGI exception capture is enabled when configured, and the API allows the PostHog correlation headers from web and Android requests through CORS. Capture failures do not affect application requests. The API emits, among others:

- `user_registered`
- `user_logged_in`
- `task_created`
- `user_password_reset`
- `agent_instance_created`

Event properties are intentionally limited to operational classifications. Task completion events (`task_completed`, emitted by the worker) include task type, token count (`tokens_used`), and cost (`cost_usd`) only; failure events (`task_failed`) include a coarse failure class (`budget_exceeded` or `execution_error`). Passwords, email addresses, prompts, task titles/content, uploaded documents, tokens, raw error messages, and raw request bodies must not be sent to analytics.

## Privacy settings

The PostHog project is configured with IP anonymization enabled, browser exception autocapture enabled, console-log capture disabled, performance capture disabled, and session replay disabled. AI issue summaries remain disabled to avoid using organization AI credits without a separate decision.

Do not enable session replay or console/network payload capture without reviewing data minimization, masking, consent, and applicable privacy requirements.

## Verification and remaining deployment work

**Live ingestion verified on 2026-11-30 UTC.** GitHub Actions run [#8 — PostHog Live Verification](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46468524151) opened the deployed Cloudflare Pages application in Chromium (HTTP 200), confirmed the browser SDK initialized with a distinct ID and session ID, and received HTTP 200 from both the direct ingestion endpoint and the browser SDK `/e/` endpoint. The project reports `ingested_event=true`.

The CI browser uses a synthetic bot-classified user agent. The smoke test overrides `opt_out_useragent_filter` only in that isolated CI browser session so PostHog does not discard the synthetic test event. This does not change production user capture settings. The event is marked `$process_person_profile=false` and contains no user content or credentials.

- **Web source maps uploaded successfully.** Production builds generate hidden maps, stage matching JavaScript bundles and maps under `.posthog-sourcemaps/`, and remove `.map` files from public `dist/`. GitHub Actions run [46502792151](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46502792151) ran `posthog-cli sourcemap process` using the repository secret `POSTHOG_PERSONAL_API_KEY`; the CLI reported one chunk uploaded and zero skipped/too-large chunks. PostHog's symbol-set listing returned a valid uploaded file (`has_uploaded_file=true`, `failure_reason=null`, `last_used` populated).
- **Android R8 mapping upload verified.** GitHub Actions run [46504382624](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46504382624) completed all six validation jobs successfully. The Android Release build ran `minifyReleaseWithR8`, generated the PostHog map ID, and executed `uploadPostHogProguardMappingsRelease`. The PostHog CLI reported 1 of 1 symbol sets uploaded, 0 skipped, and created release `com.a30.executive@2.0.0+1`. A subsequent PostHog symbol-set listing returned `has_uploaded_file=true`, `failure_reason=null`, and a populated `last_used` for that release.
- The same run preserved the R8 `mapping.txt` as artifact `a30-workspace-android-r8-mapping` (about 2.9 MB) and produced APK artifacts in `a30-workspace-android-apks` (about 14.5 MB). Both artifacts expire on 2027-02-28. [Download Android APK artifact](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46504382624) · [Download R8 mapping artifact](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46504382624).
- Android SDK initialization and instrumentation compile in CI. No physical Galaxy A30 Android 11 device acceptance test has been performed. The Release APK is not configured with a production signing key; do not distribute it as a signed production release.
- The native Android client initializes the PostHog Android SDK using the public configuration endpoint, identifies users by stable database ID, resets identity on logout, captures internal screen/task actions, enables exception autocapture, and attaches PostHog tracing headers to API requests. SDK initialization runs asynchronously and retries configuration fetches without blocking app startup.
- A PostHog reverse proxy has not been configured. It is an optional hardening step to reduce event loss from browser content blockers.
- PostHog analytics does not provide independent service uptime checks. Keep infrastructure health monitoring separate.

### Automated live ingestion verification

The root workspace workflow `.github/workflows/posthog-live-verification.yml` runs only when started manually (`workflow_dispatch`); it has no push trigger. It waits for the public API analytics configuration, opens the deployed Cloudflare Pages application in a real Chromium browser, verifies that the PostHog SDK initializes against the configured host, sends a non-sensitive `a30_live_integration_smoke_test` event, and requires a successful PostHog ingestion response. The smoke event uses `$process_person_profile=false` and contains no account credentials or user content.

The live-ingestion workflow uses the public ingestion configuration endpoint. The separate A30 source-validation workflow uses the `POSTHOG_PERSONAL_API_KEY` repository secret only for source-map and native-symbol uploads. The secret is stored in GitHub Actions Secrets, not in the repository.

GitHub Actions run [46509386243](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46509386243) passed the new API/worker lifecycle integration test `test_06_posthog_auth_and_task_lifecycle_events`: it registers a synthetic user, logs in, uses the project provisioned at registration, creates a task, runs the worker to completion, and asserts the registration, login, task-created, and task-completed PostHog capture calls. The test verifies that task title, input, prompt, and email are absent from completion-event properties. PostHog capture is mocked in this test; actual ingestion is covered separately by the live smoke workflow. The Playwright browser suite still focuses on UI locale/RTL and responsive behavior; it is not yet a full browser-driven signup-to-task journey.

## Operational checks

1. Confirm the web and API hosting environments contain the variables above.
2. Confirm the web build and API deployment complete successfully.
3. The live smoke event is verified by CI. Separately validate `$pageview`, `app_screen_viewed`, and API events during real, consent-compliant user journeys.
4. Trigger a controlled, non-sensitive test exception in a non-production environment and verify it appears in Error Tracking.
5. Confirm that no email, prompt, task content, credentials, or session payloads are present in captured events.

## Key-material verification (B134, 2026-12-05, base f4f32bf8)

- **Repo:** no PostHog key material is committed anywhere — grep over the full tree finds no `phc_` project key (only `phc_test` placeholders in web analytics unit tests) and no `phx_` personal API key; `.env.example` / `apps/web/.env.example` carry empty placeholders; `render.yaml` declares no POSTHOG variables. Guard test: `tests/unit/test_no_posthog_key_material_b134.py`.
- **Live web bundle (checked live 2026-12-05):** the served `index-*.js` and its lazy chunks ship exactly one `phc_` project key and no `phx_` key. A `phc_` project key is public by design (posthog-js sends events with it from every client); since it is absent from the repo and from `render.yaml`, it is injected at build time from the Render dashboard env (`VITE_POSTHOG_PROJECT_TOKEN`) — the intended pattern.
- **Server side:** `POSTHOG_PROJECT_TOKEN` is read from env only (`apps/api/app/analytics.py:9`); unset, it logs a warning in non-production and analytics stays disabled. No value in the repo.
