# B088: gate e2e subset proposal

Date: 2026-12-05. Base: main @ fd9157f3.

## Current state

The PR gate (a30-source-validation.yml, job `web-build-and-e2e`) runs the full Playwright suite on every A30-code PR: `npm run test:e2e` = all 11 spec files, 26 tests, chromium with `--with-deps` install each run, retries=1, workers=2 (playwright.config.ts).

## Proposal: smoke subset on PRs, full suite nightly + manual

Smoke subset for the PR gate (12 of 26 tests, the paths a broken PR is most likely to hurt):

| Spec | Tests | Why it gates |
| --- | --- | --- |
| ar-flow.spec.ts | 8 | The core Arabic journey; the product's main surface |
| dashboard.spec.ts | 2 | Landing screen after login |
| auth-screen-body-class.spec.ts | 1 | Auth boot regression tripwire |
| chat-layout-390.spec.ts | 1 | The 390px chat layout the users actually have |

Implementation is a script change, no test edits: Playwright accepts file filters.

```json
"test:e2e:smoke": "playwright test ar-flow dashboard auth-screen-body-class chat-layout-390"
```

The gate step becomes `npm run test:e2e:smoke`. The full suite moves to a nightly schedule workflow (or stays in the existing manual a30-android-emulator.yml lane) plus `workflow_dispatch` for on-demand full runs. The viewport-matrix specs (chat-mobile-viewports, webview-zero-vh*, chat-keyboard-resize, chat-short-viewport, chat-polish-mobile, tts-button-compact) run there.

## Expected saving

The browser install dominates (npx playwright install --with-deps chromium, roughly a minute or more uncached) and is unchanged either way - cache it per B089. The subset cuts the execution portion roughly in half (12/26 tests, and the skipped ones are the multi-viewport matrices, which run the most pages per test). Exact numbers come from comparing runtimes after one week; record them in PERF_COST.md.

## Risk

A viewport-specific regression (a layout that only breaks at 360px short-height, say) would reach main between nightly runs. Mitigation: PRs touching `apps/web/src/styles`, viewport hooks, or the composer should still run the full suite - the preflight change-detector pattern already in the workflow can key on those paths.
