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

## Review notes (2026-12-05)

Task 61 (branch `muse/posthog-integration-review`) — clarity pass, docs only. No facts, numbers, or dates in the body above were changed; this section records what was checked live against code and AI_STATE.md, and what is on or off in production. Sources checked live 2026-12-05 (all HTTP 200 from `main`): this doc, `01_Projects/A30_AI_Executive/AI_STATE.md`, `apps/web/src/analytics.ts`, `apps/web/src/main.tsx`, `apps/web/src/App.tsx`, `apps/web/src/api/client.ts`, `apps/api/app/analytics.py`, `apps/api/app/main.py`, `apps/android/app/src/main/java/com/a30/executive/analytics/A30Analytics.kt`, `apps/web/functions/analytics-config.ts`, `apps/web/scripts/posthog-live-smoke.mjs`, `apps/web/scripts/prepare-posthog-sourcemaps.mjs`, `.github/workflows/posthog-live-verification.yml`, and `apps/web/tests/unit/analytics-idle-init.test.ts` (paths under `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`), plus live probes of `https://a30-ai-platform-api.onrender.com/api/v1/analytics/config` (enabled: true) and `/api/v1/readyz` (ready, db ok, no degraded components). The GitHub API was rate-limited during this task, so the cited Actions run outcomes were not re-checked; they are kept as written.

### On in production (per AI_STATE.md, 2026-12-05 update, and live checks)

- Web and API PostHog ingestion: on. Live `/api/v1/analytics/config` returns enabled true with host `https://us.i.posthog.com`; readyz is ready with no degraded components. AI_STATE.md records deployed main `aab4f7b0` on web and API (readyz ready).
- Web SDK init: deferred, not blocking first paint — `main.tsx` schedules `initializePostHog()` after the `load` event via `requestIdleCallback` (timeout 4000 ms; 1500 ms `setTimeout` fallback). Early events queue in the stub and replay (`analytics.ts`, `analytics-idle-init.test.ts`). This is the "PostHog deferral" AI_STATE.md mentions; Lighthouse has not been re-run after it (AI_STATE.md, 2026-12-04 update).
- Config fallback chain as documented: Vite variables, then `/analytics-config` (Pages Function), then `/api/v1/analytics/config` (`analytics.ts`, `analytics-config.ts`). On the current Render deployment the API endpoint is the live path (verified HTTP 200).
- Identify by stable database user ID: on — `App.tsx` calls `identifyUser(currentUser.id)`; `app_screen_viewed` is captured for signed-in navigation; logout calls `resetAnalytics()`.
- Correlation headers: on — web `api/client.ts` attaches `X-POSTHOG-DISTINCT-ID` and `X-POSTHOG-SESSION-ID` to API requests; API `main.py` allows both headers.
- API exception capture: on when configured — `PosthogASGIMiddleware` is added when the client exists (`main.py`), with `enable_exception_autocapture=True` (`analytics.py`); capture failures are swallowed by `capture_event` and do not affect requests.
- Privacy scrubbing in code: on — web `before_send` strips query strings and fragments from URLs and masks all text and element attributes; API `scrub_event` drops `$ip` and exception message text and strips URL query/fragment, with `disable_geoip=True`.

### Off / not in production

- Session replay: off — `disable_session_recording: true` in code; matches the doc and AI_STATE.md guardrails (no model tasks in prod; skills execution stays off in production).
- Console-log capture and performance capture: off per the doc (project settings; not re-verifiable from the code fetched in this task).
- AI issue summaries: off per the doc — consistent with AI_STATE.md guardrails (no model tasks or TTS bursts in prod).
- Session replay and console/network payload capture: not to be enabled without a data-minimisation review (the doc's own rule; unchanged).
- PostHog reverse proxy: not configured (doc; no contrary code found in the files fetched).
- Android on a physical device: not verified — no physical Galaxy A30 (Android 11) acceptance test has been performed (doc); AI_STATE.md still lists the owner's phone check as open. The Release APK is not configured with a production signing key (doc; unchanged).
- Interactive API docs in production: off (`main.py` disables docs/openapi when `APP_ENV=production`) — context only, not a PostHog setting.

### Clarity points found (wording only; body above unchanged — lead to decide)

- "Automatic pageview and interaction capture are provided by the SDK" overstates the web setup: `analytics.ts` sets `autocapture: false` ("no click/text autocapture ... because chat content is on screen"), confirmed by `analytics-idle-init.test.ts`. Pageviews are still captured by default, but click/text interaction autocapture is deliberately off. Suggested wording for the lead: "Automatic pageview capture is provided by the SDK; click/text interaction autocapture is disabled by design."
- "The API emits:" reads as exhaustive but is not: `main.py` also emits `user_password_reset` (line 1522) and `agent_instance_created` (line 2439) through the same `capture_event` helper. The three listed events were verified at lines 736 (`user_registered`, properties: `signup_method` only), 1156 (`user_logged_in`), and 2622 (`task_created`, properties: `initial_status` and `has_dependencies` only).
- Task-completion / failure event properties ("task type, token count, and cost only; coarse failure class") were not re-verified in this task: no `task_completed` / `task_failed` capture call exists in `main.py`; the emitter lives in the worker module, which was not fetched (guessed paths `apps/api/app/worker.py` and `apps/api/app/tasks.py` returned 404, and the repo tree could not be re-listed because the GitHub API was rate-limited). The cited lifecycle test (run 46509386243) remains the evidence on record; kept as written.
- The doc's "Checked: 2026-11-30 UTC" and its Cloudflare Pages references describe the 2026-11-30 verification setup, not the current deployment: the live web is Render (`https://ai-platform-0f4e.onrender.com` per AI_STATE.md), the smoke script still defaults its web URL to `https://a30-ai-executive.pages.dev`, and AI_STATE.md lists pages.dev retirement as not started (no Cloudflare credentials; the owner has the manual steps). The Pages Function `/analytics-config` fallback is therefore historical on the current deployment; the API config endpoint is the live path.

### Open items

- Re-run live ingestion verification against the Render web URL (the workflow/smoke script default is still the Pages URL) once the lead confirms the target. GitHub Actions has been failing since 2026-11-30 per AI_STATE.md (billing block noted in the workflow file itself), and the GitHub API was rate-limited during this task, so the four cited run outcomes could not be re-checked.
- Confirm the task-completion / failure event emitter in the worker module, if the lead wants the API event list extended.
- Project-dashboard privacy settings (IP anonymization, browser exception autocapture, console-log / performance capture, AI summaries) are stated in the doc but are dashboard settings, not code; confirm in the PostHog project if the lead wants them re-verified.
- No Arabic wording in this doc; `arCopy.test.ts` was read first per task rules (tanwin-then-alef orthography; `sfStep2` carries no "(manifest)") — no Arabic decision arose.

### Task 203 (branch `muse/p3-posthog-integration`) — second pass, claims against code / live source

Base: `main` at `3211453d` (2026-12-05). All paths below are under `01_Projects/A30_AI_Executive/Implementation/AI-Platform/` unless stated. Live probes 2026-12-05: `https://a30-ai-platform-api.onrender.com/api/v1/analytics/config` returns `enabled: true`, host `https://us.i.posthog.com` (HTTP 200); `/api/v1/readyz` returns ready, db ok, no degraded components; web `https://ai-platform-0f4e.onrender.com/` returns HTTP 200.

#### Wrong statements fixed in the body above (with source)

- "Loads the official PostHog JavaScript snippet from the project host" — the client loads `array.js` from the PostHog asset host, not the project host: `apps/web/src/analytics.ts` (`ensurePostHogStub`, `queue.init`) builds the script URL from the configured `api_host` by replacing `.i.posthog.com` with `-assets.i.posthog.com` and appending `/static/array.js`.
- "Automatic pageview and interaction capture are provided by the SDK" — interaction autocapture is off: `apps/web/src/analytics.ts:114` sets `autocapture: false` ("no click/text autocapture ... because chat content is on screen"). Pageview capture stays on by default (no `capture_pageview: false`); the body now says so. This resolves the clarity point task 61 raised.
- "The middleware consumes the PostHog correlation headers" — nothing server-side reads them; the API only allows them through CORS: `apps/api/app/main.py:270-271` lists `X-POSTHOG-DISTINCT-ID` and `X-POSTHOG-SESSION-ID` in `allow_headers`. The PostHog ASGI middleware itself is for exception capture (`main.py:254-255`).
- "The API emits:" (read as exhaustive) — `apps/api/app/main.py` also emits `user_password_reset` (line 1522, properties `session_revocation: "refresh_tokens"`) and `agent_instance_created` (line 2439, properties `state: "queued"`) through the same `capture_event` helper. Both added to the list.
- "Runs after relevant changes reach `main` and can also be started manually" — the workflow is manual-only: `.github/workflows/posthog-live-verification.yml` (repo root) has `on: workflow_dispatch` only, with a comment that push runs failed within 3-4 seconds and emailed a failure notice each time.
- Lifecycle-test wording: the test uses the project provisioned at registration, it does not create one — `tests/test_platform.py::test_06_posthog_auth_and_task_lifecycle_events` (line 173) GETs `/api/v1/projects` and uses the provisioned `project_id`.

#### Claims verified (no change needed)

- Config fallback chain: Vite variables, then `/analytics-config` (Pages Function), then `/api/v1/analytics/config` — `apps/web/src/analytics.ts` (`initializePostHog`); live API endpoint verified HTTP 200 above.
- Token-absent behaviour: `initializePostHog` returns without initialising; `DEV` only logs `console.warn("PostHog is not configured...")` — app startup continues without analytics.
- Identify by stable database user ID: `apps/web/src/App.tsx:161` calls `identifyUser(currentUser.id)`; `app_screen_viewed` captured for signed-in navigation (`App.tsx:261`); logout calls `resetAnalytics()` (`App.tsx:353`).
- Correlation headers: web `apps/web/src/api/client.ts:180-184` attaches `X-POSTHOG-DISTINCT-ID` / `X-POSTHOG-SESSION-ID` from `window.posthog`.
- API client once per process, exception autocapture when configured, failures swallowed: `apps/api/app/analytics.py` (module-level `Posthog`, `enable_exception_autocapture=True`, `before_send=scrub_event`, `disable_geoip=True`; `capture_event` try/except); middleware added only when the client exists (`main.py:254-255`).
- `/api/v1/analytics/config` returns only the public key and host: `main.py:431-438` returns `{enabled, project_token, host}`; live response confirmed above.
- Task completion / failure properties — this resolves task 61's open item (emitter not found then): the emitter is the worker, `apps/worker/worker/main.py` (not under `apps/api/app/`). `task_completed` carries `task_type`, `cost_usd` (rounded to 6 dp) and `tokens_used` (lines 558-565); `task_failed` carries `task_type` and `failure_class` `budget_exceeded` (lines 461-465) or `execution_error` plus `attempt_count` (in `_handle_task_failure`, lines 651-655). The doc's "task type, token count, and cost only; coarse failure class" is accurate. Note also a dynamic `task_{aborted_status}` event (e.g. `task_cancelled`) with `task_type` + `completed_steps` (lines 421-426).
- Lifecycle test as cited: `tests/test_platform.py:173` asserts `user_registered`, `user_logged_in`, `task_created` (mocked `app.main.capture_event`) and one `task_completed` (mocked `worker.main.capture_event`) with `task_type: research` and no `title`/`input`/`prompt`/`email` properties. PostHog capture is mocked; live ingestion is covered separately by the smoke workflow.
- Android paragraph as written: `apps/android/app/src/main/java/com/a30/executive/analytics/A30Analytics.kt` — async init on a background thread, config from `API_BASE_URL + "/analytics/config"`, up to 6 fetch attempts with 2 s sleeps, `errorTrackingConfig.autoCapture = true`, `tracingHeaders` set to the API host, identify/reset/capture with pending identify/reset queued until ready.
- Playwright sentence as written: the e2e specs under `apps/web/tests/e2e/` are UI/locale/RTL/responsive (ar-flow, auth-screen, chat layouts, dashboard); no browser-driven signup-to-task journey spec exists.
- Smoke script defaults: `apps/web/scripts/posthog-live-smoke.mjs:5-7` — API config URL defaults to the Render API, web URL still defaults to `https://a30-ai-executive.pages.dev` (task 61's Pages-vs-Render note stands).

#### Still open / not re-verified

- The four cited GitHub Actions runs (46468524151, 46502792151, 46504382624, 46509386243) could not be re-checked: the GitHub API returned rate-limit exceeded during this task, so the source-map, R8-mapping, live-ingestion and lifecycle-test run outcomes are kept as written (same limitation as task 61).
- Privacy dashboard settings (IP anonymization, browser exception autocapture, console-log / performance capture, AI issue summaries) are project settings, not code; not re-verifiable from the repo.
- No Arabic wording in this doc; no Arabic decision arose.

## Key-material verification (B134, 2026-12-05, base f4f32bf8)

- **Repo:** no PostHog key material is committed anywhere — grep over the full tree finds no `phc_` project key (only `phc_test` placeholders in web analytics unit tests) and no `phx_` personal API key; `.env.example` / `apps/web/.env.example` carry empty placeholders; `render.yaml` declares no POSTHOG variables. Guard test: `tests/unit/test_no_posthog_key_material_b134.py`.
- **Live web bundle (checked live 2026-12-05):** the served `index-*.js` and its lazy chunks ship exactly one `phc_` project key and no `phx_` key. A `phc_` project key is public by design (posthog-js sends events with it from every client); since it is absent from the repo and from `render.yaml`, it is injected at build time from the Render dashboard env (`VITE_POSTHOG_PROJECT_TOKEN`) — the intended pattern.
- **Server side:** `POSTHOG_PROJECT_TOKEN` is read from env only (`apps/api/app/analytics.py:9`); unset, it logs a warning in non-production and analytics stays disabled. No value in the repo.
