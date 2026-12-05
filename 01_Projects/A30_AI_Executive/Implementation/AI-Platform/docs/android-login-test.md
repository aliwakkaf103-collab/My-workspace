# Scripted Android login test (WebLoginTest)

Purpose: physical-device Firebase Test Lab runs (and local device runs) now cover a
LOGGED-IN screen, not just the login card. The test drives the real WebView UI with
espresso-web: waits for `#auth-email`, types email + password, submits the form, then
asserts the logged-in chrome renders (`[data-testid='user-menu']` and `#main-content`).
Each wait allows 150 s, and the test first pre-warms the web URL and the API
`/health` path (`API_BASE_URL + "/health"`), so a free-tier cold start does not
eat the login wait. That path is not a real API route — the live API answers 404
there (the real health routes are `/api/v1/health/live` and `/api/v1/health/ready`)
— but the hit still wakes the free-tier service, and the pre-warm is best-effort,
so the 404 is harmless.

## Credentials: secrets only, never committed

The test reads two instrumentation arguments:

- `a30Email` - a dedicated QA account email
- `a30Password` - its password

Use a dedicated QA account (same family as the qa27+ probe accounts). Do NOT use the owner's
account or any account with real data: the run creates a real login session. Without
both arguments the test self-skips (JUnit Assume), so secret-less CI stays green.
This automated run must use the QA account, never the owner's account — unlike
the manual owner-phone checklist in `docs/ANDROID_PHONE_TEST.md` (check 2), which
signs in with the owner account on the owner's own phone.

Store them as CI secrets, e.g. `A30_QA_EMAIL` / `A30_QA_PASSWORD`, and inject at run
time as shown below.

## Build (debug only)

espresso-web needs WebView debugging, which `WebHost.configure` enables only when
`BuildConfig.DEBUG` is true - so test the debug APK, not release.

    cd apps/android
    ./gradlew :app:assembleDebug :app:assembleDebugAndroidTest

The debug build already points at the live API (`A30_DEBUG_API_BASE_URL` default) and
the live web (`BuildConfig.WEB_URL`).

## Local device / emulator

    adb install app/build/outputs/apk/debug/app-debug.apk
    adb install app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk
    adb shell am instrument -w \
      -e a30Email "$A30_QA_EMAIL" -e a30Password "$A30_QA_PASSWORD" \
      -e class com.a30.executive.WebLoginTest \
      com.a30.executive.test/androidx.test.runner.AndroidJUnitRunner

## Firebase Test Lab (physical devices)

    gcloud firebase test android run \
      --type instrumentation \
      --app app/build/outputs/apk/debug/app-debug.apk \
      --test app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk \
      --device model=medium_phone.arm,version=34,locale=en,orientation=portrait \
      --test-targets "class com.a30.executive.WebLoginTest" \
      --environment-variables a30Email="$A30_QA_EMAIL",a30Password="$A30_QA_PASSWORD" \
      --num-flaky-test-attempts=2 \
      --timeout 5m

`--num-flaky-test-attempts=2` re-runs a failed execution up to twice, absorbing
one-off device-farm hiccups (DNS, cold start overruns); a real login regression
still fails every attempt.

`--environment-variables` is mirrored to `am instrument -e` arguments, so the same two
keys work in both paths (verified against the gcloud reference, 2026-12-04).
Pick a device close to the owner's phone for the most representative run.

Heads-up: Firebase Test Lab is deprecated and shuts down 2027-09-30 (Google's
announcement; migration path is the Developer Device Platform). Fine to use now; the
test itself is runner-agnostic and works locally unchanged.

## What the run proves

- The WebView loads the live site on a real device/browser engine.
- Email+password login works end to end through the actual UI (not just the API).
- A logged-in screen renders: user menu + main content present.

Failure reading: timeout on `#auth-email` = site did not load (Render cold start or
WebView engine issue, check the Robo/video artifacts); timeout on `user-menu` =
login itself failed (wrong credentials, lockdown mode, or a login regression).

Not done here: the instrumented test was written but not executed (no Android SDK /
device in the builder sandbox); first run belongs to the lead's CI or a local machine
with the SDK.

## Review notes (2026-12-05)

Checked against live `main`, fetched 2026-12-05: `apps/android/app/src/androidTest/java/com/a30/executive/WebLoginTest.kt`,
`apps/android/app/src/main/java/com/a30/executive/WebHost.kt`, `apps/android/app/build.gradle.kts`,
`apps/web/src/screens/AuthScreen.tsx`, `apps/web/src/components/chrome.tsx`, `apps/web/src/App.tsx`,
and `docs/ANDROID_PHONE_TEST.md` (read only).

- Verified: the selectors the test waits for exist in the live web code — `#auth-email`
  and `#auth-password` (`AuthScreen.tsx`), submit button in the same login form (default
  auth mode is `login`), `[data-testid='user-menu']` (`chrome.tsx`), `#main-content`
  (`App.tsx`). Self-skip via JUnit `Assume`, WebView debugging only when
  `BuildConfig.DEBUG`, debug APK defaulting to the live API
  (`https://a30-ai-platform-api.onrender.com/api/v1/`) and live web
  (`https://ai-platform-0f4e.onrender.com/`), runner
  `androidx.test.runner.AndroidJUnitRunner` and package `com.a30.executive` all match
  the commands in this file. The 150 s waits and the web + API `/health` pre-warm are
  now stated in the Purpose above (they were in the test code, not in the doc).
- Verified: Firebase Test Lab is deprecated and shuts down 2027-09-30, migration path
  the Developer Device Platform — Firebase Test Lab deprecation FAQ, fetched live
  2026-12-05.
- Cross-doc: the QA-account-only rule for this automated run vs the owner account in
  `ANDROID_PHONE_TEST.md` check 2 is a real difference of run, not a contradiction —
  automated Test Lab runs must never use the owner account; the manual checklist signs
  in with it on the owner's own phone. Noted in Credentials above.
- Example FTL device `medium_phone.arm, version 34` is a generic medium phone, not the
  owner's Samsung Galaxy A30 (`ANDROID_PHONE_TEST.md`); the doc already says to pick a
  device close to the owner's phone — the example is a starting point, not that model.
- Not verified: the "qa27+ probe accounts" family (no probe-account doc found at
  `docs/qa-probe-accounts.md`); whether the instrumented test has since been executed
  (stays as written); `--environment-variables` mirroring to `am instrument -e`
  arguments (as stated, gcloud reference 2026-12-04 — not re-checked here).
- Arabic: this file has no Arabic wording; `apps/web/src/i18n/arCopy.test.ts` was read
  first per the task rules (tanwin-then-alef ًا; `sfStep2` has no "(manifest)") — no
  Arabic change was needed.

Second pass (claims against code), 2026-12-05 — base HEAD `3211453d`:

- Corrected: the API pre-warm target is not a real endpoint — `API_BASE_URL + "/health"` is `https://a30-ai-platform-api.onrender.com/api/v1/health`, live 404 (checked 2026-12-05); the API only exposes `/api/v1/health/live`, `/api/v1/health/ready`, `/api/v1/livez` and `/api/v1/readyz` (`apps/api/app/main.py`, lines 440-441, 458-459). Purpose wording fixed above; the test itself is untouched (no code change).
- Verified: selectors and submit — `#auth-email` / `#auth-password` and the single submit button in login mode (`AuthScreen.tsx`, lines 248, 334, 340; default mode is `login`, line 44; the other submit at line 291 is the mutually exclusive reset branch), `[data-testid='user-menu']` (`chrome.tsx`, line 146), `#main-content` (`App.tsx`, line 485). The test's `//form//button[@type='submit']` therefore hits the login form's only submit button.
- Verified: waits — both `waitForElement` calls use 150_000 ms; `#main-content` is asserted immediately after the user-menu wait succeeds, with no separate wait (`WebLoginTest.kt`). Pre-warm calls `prewarm(BuildConfig.WEB_URL)` and `prewarm(API_BASE_URL + "/health")` with 20 s timeouts, best-effort (`WebLoginTest.kt`).
- Verified: debug defaults are the live API `https://a30-ai-platform-api.onrender.com/api/v1/` and the live web `https://ai-platform-0f4e.onrender.com/` (`build.gradle.kts`, lines 40, 48-51); self-skip via JUnit `assumeTrue`; WebView debugging only when `BuildConfig.DEBUG` (`WebHost.kt`); runner `androidx.test.runner.AndroidJUnitRunner`, package `com.a30.executive` (`build.gradle.kts`, lines 33, 38).
- Verified: lockdown as a login-failure cause — `email_allowed()` gates the login paths (`apps/api/app/main.py`, lines 639, 757, 890, 973, 979, 1058; `apps/api/app/lockdown.py`), so a non-allowlisted QA account fails login while lockdown is on.
- Verified: no CI workflow runs the test — `a30-android-apk.yml` compiles it only ("No emulator/device here, so nothing runs it"), `a30-android-emulator.yml` runs monkey + screenshots, `a30-android-smoke.yml` runs `tools/android-smoke/smoke.mjs`. The "not executed" line stays as written; whether it was ever run manually cannot be verified from the repo.
- Not verified (unchanged): the "qa27+ probe accounts" family (no such doc in the repo tree at HEAD `3211453d`); Firebase Test Lab deprecation/migration (verified in the first pass, 2026-12-05, not re-checked).
- No impact: the phone-control kinds (`docs/android-phone-control.md`), the B057 audit change and the CSP Report-Only header that landed 2026-12-05 — none is referenced by this doc and none changes the login-test selectors, waits or pre-warm.
