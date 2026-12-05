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

## Review notes (2026-12-05)

- No typos found: full read plus a scan for common misspellings, double spaces, and trailing whitespace (the two-space line endings are intentional Markdown hard breaks). No spellchecker is installed in this environment, so the check was manual.
- No Arabic wording in this file, so no Arabic wording change was made. `arCopy.test.ts` was read first, as required, before any wording decision.
- Structure: the entries dated 2026-11-30 (Gitleaks false positive) and 2026-12-01 (duplicate imports; JSX wrapper closure) sit after the "Reusable pre-build checklist", "Evidence quality", and the closing "Update this file whenever..." line, outside the "Lessons learned" section. Suggested follow-up (owner decision, not applied here): move those two entries under "Lessons learned" in chronological order so the closing line is last again.
- Format inconsistency: the 2026-11-29 entry groups two failures under one date heading with numbered sub-items, while the later entries use one date heading per failure. No content change made; a consistent one-heading-per-failure layout is suggested for future entries.
- Evidence quality: the "Confirmed / Likely / Unknown" taxonomy is defined but no entry carries one of those labels. Suggested follow-up: tag each entry with its evidence level, or drop the taxonomy if it will not be used.
- Verified live against main (base 68c3855): `CoreScreens.tsx` has a single import block (lines 1-16, one `import React`, no duplicates), confirming the 2026-12-01 duplicate-import fix is present; the `StateBanner` conditionals in `KnowledgeAndGovernanceScreens.tsx` (lines 206-208) are all closed with `/>}`, confirming the JSX wrapper fix; `.github/workflows/image-to-pdf-android.yml` exists and its upload step points at `01_Projects/Image_to_PDF/AndroidApp/app/build/outputs/apk/debug/app-debug.apk`; all eight CI run links named in the file resolve (HTTP 200).
- Not re-verified, left unchanged: the Gitleaks entry's "all six validation jobs" count and the 2026-11-29 entry's "user installed and tested the app on a phone" report — the run pages resolve, but job-level detail was not checked from this environment. Run numbers and links were not changed, per scope.
