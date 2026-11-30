# PostHog integration — A30 AI Executive

**Status:** Web SDK and direct API ingestion both verified against the deployed application; Android SDK instrumentation is included and CI-validated.  
**Project:** A30 AI Executive (PostHog US Cloud)  
**Checked:** 2026-11-30 UTC

## Scope

PostHog is used for product analytics and exception tracking. It is not a replacement for infrastructure uptime monitoring, Render health checks, Prometheus, or alerting.

### Web client

The Vite/React client loads the official PostHog JavaScript snippet from the project host. It first uses build-time Vite variables; if those are unavailable, it obtains the public ingestion configuration from the Cloudflare Pages Function `/analytics-config` or the API endpoint `/api/v1/analytics/config`. Configure these variables on every web deployment target:

- `VITE_POSTHOG_PROJECT_TOKEN`
- `VITE_POSTHOG_HOST=https://us.i.posthog.com`

The project token is a client-side ingestion key, not a personal API key. Keep it in the hosting provider's environment configuration rather than committing it to Git. The API configuration endpoint returns only this public ingestion key and host; it never returns personal API keys or user data. If the token is absent, production builds and app startup continue without analytics; development emits a warning.

Automatic pageview and interaction capture are provided by the SDK. The app additionally captures `app_screen_viewed` for internal navigation and identifies a signed-in user by the stable database user ID. Browser API requests carry PostHog distinct/session IDs so server-side events can be correlated with the originating session. Logout resets the PostHog identity.

### API service

Configure:

- `POSTHOG_PROJECT_TOKEN`
- `POSTHOG_HOST=https://us.i.posthog.com`

The optional Python SDK client is created once per process. FastAPI/ASGI exception capture is enabled when configured, and the middleware consumes the PostHog correlation headers from web and Android requests. Capture failures do not affect application requests. The API emits:

- `user_registered`
- `user_logged_in`
- `task_created`

Event properties are intentionally limited to operational classifications. Passwords, email addresses, prompts, task content, uploaded documents, tokens, and raw request bodies must not be sent to analytics.

## Privacy settings

The PostHog project is configured with IP anonymization enabled, browser exception autocapture enabled, console-log capture disabled, performance capture disabled, and session replay disabled. AI issue summaries remain disabled to avoid using organization AI credits without a separate decision.

Do not enable session replay or console/network payload capture without reviewing data minimization, masking, consent, and applicable privacy requirements.

## Verification and remaining deployment work

**Live ingestion verified on 2026-11-30 UTC.** GitHub Actions run [#8 — PostHog Live Verification](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46468524151) opened the deployed Cloudflare Pages application in Chromium (HTTP 200), confirmed the browser SDK initialized with a distinct ID and session ID, and received HTTP 200 from both the direct ingestion endpoint and the browser SDK `/e/` endpoint. The project reports `ingested_event=true`.

The CI browser uses a synthetic bot-classified user agent. The smoke test overrides `opt_out_useragent_filter` only in that isolated CI browser session so PostHog does not discard the synthetic test event. This does not change production user capture settings. The event is marked `$process_person_profile=false` and contains no user content or credentials.

- Web production builds now generate hidden source maps, stage the matching JavaScript bundles and maps under `.posthog-sourcemaps/`, and remove `.map` files from the public `dist/` output. The root A30 validation workflow uploads this bundle to PostHog when the repository secret `POSTHOG_PERSONAL_API_KEY` is present; otherwise it preserves a 90-day GitHub Actions artifact named `a30-posthog-web-sourcemaps`. The secret must be a PostHog personal API key with the required project permissions, never the public ingestion token. The upload branch has not yet been verified because that secret is not present in the repository's accessible configuration.
- The Android ProGuard/R8 mapping file is preserved as the GitHub Actions artifact `a30-workspace-android-r8-mapping` in [validation run 46469077406](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46469077406), alongside the APK artifact. Both artifacts expire on 2027-02-28. The mapping file is not uploaded to PostHog yet. PostHog's current platform reference marks Android-specific packaging/upload guidance as forthcoming; do not treat the generic `posthog-cli symbol-sets extract` command as an upload command. Android exception events may therefore still contain obfuscated stack frames.
- Android SDK initialization and event instrumentation pass CI builds and tests, but no physical Galaxy A30 device acceptance test has been performed.
- The native Android client now initializes the PostHog Android SDK using the public configuration endpoint, identifies users by stable database ID, resets identity on logout, captures internal screen/task actions, enables exception autocapture, and attaches PostHog tracing headers to API requests. SDK initialization runs asynchronously and retries configuration fetches without blocking app startup.
- A PostHog reverse proxy has not been configured. It is an optional hardening step to reduce event loss from browser content blockers.
- PostHog analytics does not provide independent service uptime checks. Keep infrastructure health monitoring separate.


### Automated live ingestion verification

The root workspace workflow `.github/workflows/posthog-live-verification.yml` runs after relevant changes reach `main` and can also be started manually. It waits for the public API analytics configuration, opens the deployed Cloudflare Pages application in a real Chromium browser, verifies that the PostHog SDK initializes against the configured host, sends a non-sensitive `a30_live_integration_smoke_test` event, and requires a successful PostHog ingestion response. The smoke event uses `$process_person_profile=false` and contains no account credentials or user content.

The workflow uses the public ingestion configuration endpoint; it does not store a PostHog personal API key in the live-ingestion workflow. The separate A30 source-validation workflow uses the optional `POSTHOG_PERSONAL_API_KEY` repository secret only for source-map upload. A successful ingestion response verifies the SDK and ingestion path. It does not replace acceptance testing of real user journeys such as registration, login, task creation, and Android use on a physical device.

## Operational checks

1. Confirm the web and API hosting environments contain the variables above.
2. Confirm the web build and API deployment complete successfully.
3. The live smoke event is verified by CI. Separately validate `$pageview`, `app_screen_viewed`, and API events during real, consent-compliant user journeys.
4. Trigger a controlled, non-sensitive test exception in a non-production environment and verify it appears in Error Tracking.
5. Confirm that no email, prompt, task content, credentials, or session payloads are present in captured events.
