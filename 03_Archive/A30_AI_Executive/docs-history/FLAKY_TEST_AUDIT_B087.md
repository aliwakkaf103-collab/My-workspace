# B087: flaky-test audit (CI history, refreshed)

Date: 2026-12-05 (refresh of the 2026-12-05 early-morning pass). Source: GitHub Actions API, last 20 runs per workflow on the public repo. Job/step detail from the jobs endpoint; raw logs need auth and were not pulled.

## Failure classification (last 20 runs per workflow)

| Workflow | Runs | Failures | Class |
| --- | --- | --- | --- |
| a30-source-validation | 20 | 7 | All on throwaway diagnostic commits ("CI check only / diagnostic, do not merge": 47404924640, 47406341256, 47407133457, 47385788720, 47387589795). Not flakes - experimental commits pushed to observe the gate. Main-branch history is green since 2026-12-02. |
| a30-android-smoke | 20 | 4 | Mixed. 47404913221 was the throwaway PR touch. 47432286688, 47433352507, 47441323642 all failed in the "Smoke on emulator" step during the 21:49-22:47 window on 2026-12-04 while web deploys and smoke expectation changes were landing between runs. |
| a30-android-apk | 20 | 3 | Real code failures, not flakes: 47496440913 and 47496795919 failed in "JVM unit tests" on the phone-control commits and were fixed by cb1a1929 ("fix assertEquals arg"). |
| a30-android-emulator | 5 | 1 | Single failure; manual workflow, low sample. |
| a30-docs-check, a30-isolated-tests | 0 | - | No recorded runs (manual/disabled triggers). |

## The one real flake pattern: android-smoke deploy skew

The three evening smoke failures cluster in a one-hour window where each run's commit title references new smoke expectations ("trigger android smoke on p14+p16-v2", "smoke logs which element the new-chat...", "rerun smoke after web deploy of v3+p...") and the following run passes. The smoke drives the LIVE web deployment: when a run starts before Render finishes deploying the matching web build, the emulator sees the previous build and the new expectations fail. That is timing skew, not a broken test.

Recommendations (owner/lead decision, not this lane):

1. Gate the smoke on deploy completion: poll the live web build id (the app exposes the deployed commit) until it matches the run's SHA, with a timeout, before driving the UI. Cheaper than blind sleeps.
2. Quarantine label: mark the smoke workflow `continue-on-error: false` but non-required for merges until (1) lands, so skew failures stop reading as regressions.
3. Keep JVM-unit-test failures (apk workflow) as hard failures - that signal was real twice this week.

Median runtimes (last 10 runs): source-validation ~2.8 min, android-smoke ~5.4 min, android-apk ~1.4 min, android-emulator ~6 min.
