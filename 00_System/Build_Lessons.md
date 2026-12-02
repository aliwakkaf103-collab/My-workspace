# Build Lessons Log

## Purpose

Preserve build and packaging failures, their verified causes, fixes, and prevention steps so future projects can reuse the knowledge instead of repeating the same debugging work.

This log records evidence from actual builds. Do not label a suspected cause as confirmed until a fix or reproduction supports it.

## How to record an issue

For each distinct failure, add an entry with:

- **Date / project:** When and where it happened.
- **Stage:** Configuration, dependency resolution, compilation, tests, packaging, artifact upload, or release.
- **Symptom:** The exact error message or a concise description.
- **Verified cause:** The cause established from logs or reproduction. Use “unknown” if not established.
- **Fix:** The change that resolved it.
- **Validation:** The successful build, test, or device check that confirmed the fix.
- **Prevention:** A concrete check or reusable rule for future projects.

Keep the original error text or a short log excerpt when available. Link the relevant commit and CI run. Record failed attempts only when they teach a distinct lesson; avoid duplicating the same root cause across multiple entries.

## Lessons learned

### 2026-11-29 — Image to PDF Android app

**Project:** `01_Projects/Image_to_PDF/AndroidApp`  
**Build workflow:** `.github/workflows/image-to-pdf-android.yml`  
**CI run:** [Run #46294594585](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46294594585)  
**Final build status:** Successful; debug APK artifact uploaded. The user also installed and tested the app on a phone and reported that it worked fully.

#### 1. Jetpack Compose API / parameter syntax

- **Stage:** Kotlin compilation.
- **Symptom:** Early CI runs failed on the Compose top app bar and button declarations.
- **Verified cause:** Invalid or incompatible Compose API/parameter syntax in those declarations.
- **Fix:** Corrected the top app bar and button parameter syntax.
- **Validation:** A subsequent CI run completed the debug APK build successfully.
- **Prevention:**
  - Check the exact Compose and Material 3 dependency versions before using component APIs.
  - Verify required and named parameters against the API version in the project.
  - Compile after UI component changes instead of accumulating many unverified changes.

#### 2. APK artifact upload path

- **Stage:** CI artifact upload.
- **Symptom:** The build workflow did not successfully upload the APK artifact in an earlier run.
- **Verified cause:** The artifact upload step referenced an incorrect APK path.
- **Fix:** Corrected the APK artifact path in `.github/workflows/image-to-pdf-android.yml`.
- **Validation:** Final run #46294594585 completed the build and artifact upload steps successfully.
- **Prevention:**
  - Confirm the APK output path from the Gradle build configuration and actual build output.
  - Keep the artifact upload path aligned with the generated APK location.
  - Verify the uploaded artifact exists and has a plausible file size after each workflow change.

## Reusable pre-build checklist

- [ ] Confirm the language, framework, SDK, and dependency versions.
- [ ] Check framework APIs and parameter names against those versions.
- [ ] Run a clean build after project configuration changes.
- [ ] Confirm the expected APK/AAB or other package is actually generated.
- [ ] Confirm CI artifact paths match the generated output paths.
- [ ] Verify the artifact was uploaded and can be retrieved.
- [ ] Run the app or package in its target environment; a successful CI build alone does not prove runtime correctness.
- [ ] Add every distinct build failure and its verified fix to this log.

## Evidence quality

- **Confirmed:** Supported by logs, reproduction, or a successful validation after the fix.
- **Likely:** Strong indication, but not yet independently verified.
- **Unknown:** Insufficient evidence to identify the cause.

Update this file whenever a future project encounters a meaningful build, test, packaging, or deployment failure.


### 2026-11-30 — Gitleaks false positive on Render resource identifiers

**Project:** `01_Projects/A30_AI_Executive`  
**Stage:** CI secret-scanning gate  
**Evidence:** [Run #46335291832](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46335291832), [Run #46335456000](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46335456000), and corrected [Run #46335631674](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46335631674).

- **Symptom:** Gitleaks 8.24.3 reported two `generic-api-key` findings in Markdown deployment records, causing the security gate to fail.
- **Verified cause:** The flagged values were opaque Render resource identifiers, not credentials. The heuristic was triggered by labels that placed the identifiers immediately after `API:` and `API deploy:`.
- **Fix:** Reworded the labels to `Backend service` and `Backend deployment`, then carried the corrected documentation onto a clean branch so the pull-request scan did not include the earlier intermediate commits containing the false-positive wording.
- **Validation:** Corrected PR #8 run [46335631674](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46335631674) passed the Gitleaks step and all six validation jobs.
- **Prevention:**
  - Do not place non-secret platform resource IDs immediately after key-like labels such as `API:` or `API key:`.
  - Use neutral labels such as `Backend service ID`, `Deployment ID`, or `Database ID`.
  - Never add broad Gitleaks allowlists for generic API-key findings merely to silence a scan; verify the value's origin first.
  - If a real credential is detected, treat it as exposed and follow the secret-rotation/incident process rather than renaming the label.


### 2026-12-01 — A30 multi-project UI duplicate imports

**Project:** `01_Projects/A30_AI_Executive/Implementation/AI-Platform`  
**Stage:** TypeScript compilation  
**Failed CI:** [Run #46631339315](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46631339315)  
**Successful validation after fix:** [Run #46631585764](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46631585764)

- **Symptom:** TypeScript reported `TS2300: Duplicate identifier` for `React`, `useEffect`, `useState`, `apiFetch`, UI components, and `useI18n` in `CoreScreens.tsx`.
- **Verified cause:** A new screen insertion copied the file's import block into the middle of the existing module instead of reusing the imports already at the top.
- **Fix:** Removed the second import block and kept a single canonical import section.
- **Validation:** The subsequent Web production build and Playwright job passed.
- **Prevention:** When adding a component to an existing source file, insert only the component body at the intended anchor. Inspect the first 20 lines and run the TypeScript build before committing.

### 2026-12-01 — A30 knowledge screen JSX wrapper closure

**Project:** `01_Projects/A30_AI_Executive/Implementation/AI-Platform`  
**Stage:** TypeScript/JSX compilation  
**Failed CI:** [Run #46634473133](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46634473133)  
**Validation after fix:** [Run #46634595166](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46634595166)

- **Symptom:** TypeScript reported `TS2657: JSX expressions must have one parent element` and `TS1005: '}' expected` in `KnowledgeAndGovernanceScreens.tsx`.
- **Verified cause:** A conditional `StateBanner` inserted above the Memory screen's Card was missing its closing `}`, leaving the wrapper JSX malformed.
- **Fix:** Closed the conditional component expression and reran the Web production build.
- **Validation:** Web production build and Playwright passed in the follow-up run.
- **Prevention:** After adding conditional JSX, inspect the full parent return tree and verify every `{condition && <Component />}` expression closes both the component and the JavaScript expression. Compile immediately after wrapper changes.


### 2026-12-01 — A30 Playwright browser dependency download transient failure

**Project:** `01_Projects/A30_AI_Executive/Implementation/AI-Platform`  
**Stage:** Playwright Chromium installation in the Web production-build/E2E job  
**Failed CI:** [Run #46670008083](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46670008083)  
**Successful Web/E2E rerun:** [Run #46670602186](https://github.com/aliwakkaf103-collab/My-workspace/actions/runs/46670602186)

- **Symptom:** `npx playwright install --with-deps chromium` failed while apt fetched `fonts-ipafont-gothic_00303-23ubuntu1_all.deb` from `security.ubuntu.com`. The log reported `Could not wait for server fd - select (11: Resource temporarily unavailable)`, followed by `Failed to install browsers` and exit code 100.
- **Verified cause:** Transient external Ubuntu package-mirror/network resource failure. The Web production build and unit tests had completed; the failure occurred during Playwright's OS dependency installation. The same Web production-build/Playwright job passed on the subsequent run without an application-code change.
- **Fix:** Reran the workflow after the external package fetch recovered; no application code, browser tests, or security checks were weakened.
- **Validation:** Web Production Build & Playwright E2E passed in run #46670602186.
- **Prevention:**
  - Separate browser/OS dependency installation failures from TypeScript, build, unit-test, and E2E assertion failures.
  - Preserve the exact apt error and retry only after the external package source recovers; do not modify application code to mask an infrastructure download failure.
  - Do not skip Playwright or remove `--with-deps` merely to obtain a green check.
