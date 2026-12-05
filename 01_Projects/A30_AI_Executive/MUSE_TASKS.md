# Muse task queue

Task list for Muse. Each task is one branch named `muse/<topic>` and delivers commits for the lead to review. Tasks can run in parallel. Scope of every task: wording in `apps/web/src/i18n/translations.ts` and files under `docs/`. Progress notes go in `MUSE_CHAT.md`.

## Tasks (priority order, parallel allowed)

1. **Arabic wording review** (branch `muse/arabic-review`). Work from `Implementation/AI-Platform/docs/AR_REVIEW.md` and `Implementation/AI-Platform/docs/AR_REVIEW_FLAGGED.md`. Those two are the current lists. Patch the accepted wording into `translations.ts` and the docs.
2. **B010** Tasks screen empty-state copy, Arabic check (branch `muse/b010-empty-state-copy`). Patch `translations.ts` if the wording is off, note the decision in `MUSE_CHAT.md`.
3. **Confirm-list reconciliation** (branch `muse/w8-confirm-list`). Compare `docs/ar-w8-confirm-list.md` against current `translations.ts`; mark each item done or patch the wording.
4. **Wave 6-8 wording candidates** (branch `muse/w678-wording`). Review remaining candidates in `docs/AR_WAVE678_WORDING.md`; patch the ones that are clear improvements, list the skipped ones in the chat file with a one-line reason.
5. **Owner guide drift** (branch `muse/owner-guide-drift`). Compare `docs/OWNER_GUIDE_AR.md` against the current UI strings in `translations.ts`; docs patch only where the guide describes old wording.
6. **Handover pack wording** (branch `muse/handover-pack-review`). Review `docs/release/V0_1_HANDOVER_PACK_AR.md` for Arabic wording accuracy; docs patch only.
7. **Glossary consistency** (branch `muse/glossary-consistency`). Resolve open terms in `docs/GLOSSARY_REVIEW.md`; patch the glossary and `translations.ts` so each term has one Arabic form everywhere.

The priority order is set by the lead. Pick any open task, one branch per task.

## Batch 3 (25 tasks, assigned 2026-12-05). Parallel, one branch per task: `muse/<topic>`

Batch 2 is merged (see MUSE_CHAT.md). Push real commits on each branch so they apply cleanly. Same scope as above: copy and docs files only, and the lead merges after review. Please read `apps/web/src/i18n/arCopy.test.ts` before any wording change; it lists the pinned copy rules.

8. **Batch2 leftovers handover** (branch `muse/batch2-leftovers-handover`). Redo the 6 handover-pack hunks that failed to apply (Android build / 14 days tanwin, the 'لا تغلق' sentence, gallery bullet, intentionally-off bullet, real-phone bullet, the 'قريبًا' badge bullet) directly on `docs/release/V0_1_HANDOVER_PACK_AR.md`. Docs only.
9. **Batch2 leftovers glossary** (branch `muse/batch2-leftovers-glossary`). Redo the failed glossary doc hunks in `docs/GLOSSARY_AR_EN.md` and `docs/GLOSSARY_REVIEW.md` (Install PWA row, Document/knowledge row, Budget/Audit log/Command palette/Memory item rows, title typo, resolved section) directly against the real files. Docs only.
10. **Owner guide menu name** (branch `muse/owner-guide-menu-name`). In `docs/OWNER_GUIDE_AR.md`, confirm the real admin/devices menu label from `translations.ts` (look at nav keys) and fix the 'الأجهزة والتكاملات' mentions if they drifted.
11. **User guide ar drift** (branch `muse/user-guide-ar-drift`). Compare `docs/USER_GUIDE_AR.md` against current Arabic UI strings in `translations.ts`; fix drifted labels, docs only.
12. **Faq ar drift** (branch `muse/faq-ar-drift`). Same drift check for `docs/FAQ_AR.md`.
13. **Troubleshooting ar drift** (branch `muse/troubleshooting-ar-drift`). Same drift check for `docs/TROUBLESHOOTING_AR.md`.
14. **Data safety ar review** (branch `muse/data-safety-ar-review`). Review `docs/DATA_SAFETY_AR.md` for wording accuracy against `docs/DATA_SAFETY.md`; fix mistranslations, docs only.
15. **Privacy note ar review** (branch `muse/privacy-note-ar-review`). Review `docs/PRIVACY_NOTE_AR.md` wording and tanwin form. No legal claims added. Docs only.
16. **App guide ar drift** (branch `muse/app-guide-ar-drift`). Compare `docs/app-guide/APP_GUIDE_AR.md` and `.json` with current UI strings (note: onboarding card strings changed in the last merge: ابدأ من هون etc.). Keep .md and .json in step.
17. **V01 user guide drift** (branch `muse/v01-user-guide-drift`). Drift check `docs/release/V0_1_USER_GUIDE_AR.md` against current strings, including the new W8 onboarding and error-screen wording.
18. **V01 phone test drift** (branch `muse/v01-phone-test-drift`). Drift check `docs/release/V0_1_PHONE_TEST_AR.md` (14 steps) against current UI strings. Do not change step numbers or evidence tags.
19. **V01 works and off ar** (branch `muse/v01-works-and-off-ar`). Review `docs/release/V0_1_WORKS_AND_OFF_AR.md` wording and tanwin form. No claims about what works may change.
20. **Tanwin sweep docs** (branch `muse/tanwin-sweep-docs`). Sweep every Arabic doc under `docs/` for the wrong tanwin order (اً) and fix to tanwin-then-alef (ًا). List files touched. Docs only, no meaning changes.
21. **Digits sweep docs** (branch `muse/digits-sweep-docs`). Sweep Arabic docs for Arabic-Indic digits (the app uses Western digits); convert in prose only, never in code blocks or file names.
22. **Button imperative audit** (branch `muse/button-imperative-audit`). Audit button/label keys in the ar block of `translations.ts` for mixed imperative/noun forms within one screen; list inconsistencies in `docs/AR_BUTTON_FORMS.md`, patch only the clear ones.
23. **Ar rtl states checklist** (branch `muse/ar-rtl-states-checklist`). Review `docs/AR_RTL_STATES_CHECKLIST.md` for wording and completeness against screens named in translations.ts; docs only.
24. **Keyboard nav doc ar** (branch `muse/keyboard-nav-doc-ar`). Review `docs/KEYBOARD_NAVIGATION.md` wording and consistency with the command palette label قائمة الأوامر.
25. **Error messages audit** (branch `muse/error-messages-audit`). List every ar error/failure string in `translations.ts`; check each says what happened and what to do next, in one tone. Report in `docs/AR_ERROR_COPY.md`; patch clear fixes.
26. **Empty states audit** (branch `muse/empty-states-audit`). Audit all empty*/…Empty ar strings for one voice per screen (Levantine main app vs MSA subscriber panels, as already decided); report in `docs/AR_EMPTY_STATES.md`; patch clear fixes only.
27. **En copy typos** (branch `muse/en-copy-typos`). Typo and grammar pass over the English block of `translations.ts` (en only). Patch clear typos, list judgment calls.
28. **En ar meaning parity** (branch `muse/en-ar-meaning-parity`). Pick the 60 most-visible keys (nav, auth, chat, tasks, memory) and check ar vs en meaning parity; report mismatches in `docs/AR_EN_PARITY.md`, patch only clear mistranslations.
29. **Android install doc review** (branch `muse/android-install-doc-review`). Review `docs/ANDROID_INSTALL.md` and `docs/ANDROID_PHONE_TEST.md` for accuracy and clarity (English). Docs only.
30. **Release notes draft polish** (branch `muse/release-notes-draft-polish`). Polish `docs/release/V0_1_RC1_RELEASE_NOTES_DRAFT.md` wording. Facts, numbers and run ids unchanged.
31. **Docs index links** (branch `muse/docs-index-links`). Check `docs/INDEX.md` links against files that exist; fix broken or missing entries, docs only.
32. **Quickstart ar review** (branch `muse/quickstart-ar-review`). Review `docs/QUICKSTART_AR.md` after the onboarding wording change (already synced by the lead for section 2); check the remaining sections for drift.


## Batch 4 (50 tasks, assigned 2026-12-05). Parallel, one branch per task: `muse/<topic>`

Batch 3 is merged or in review (see MUSE_CHAT.md). Each task is its own branch with real commits. Scope: the named doc files only (no code, no `translations.ts`). Where a task says list or report, put the list in the same file under a heading `Review notes (2026-12-05)` instead of rewriting content. Facts, numbers and dates stay as written unless the source you checked says otherwise; name that source in the note. These tasks use different files from batch 3, so none overlap with it.

33. **Ar review status** (branch `muse/ar-review-status`). `docs/AR_REVIEW.md and docs/AR_REVIEW_FLAGGED.md`: Mark each item accepted, applied or open against the current ar block of `translations.ts`; fix stale status marks only.
34. **W678 wording status** (branch `muse/w678-wording-status`). `docs/AR_WAVE678_WORDING.md`: Update each candidate's status (applied, skipped, open) by comparing with `translations.ts`.
35. **W8 confirm list status** (branch `muse/w8-confirm-list-status`). `docs/ar-w8-confirm-list.md and docs/ar-w8-levantine-review.md`: Record which entries are now in `translations.ts`; no wording decisions.
36. **Review waves 5 8 status** (branch `muse/review-waves-5-8-status`). `docs/ar-review-waves-5-8.md`: Check each recorded decision still matches `translations.ts`; list mismatches at the end of the file.
37. **Rtl audit accuracy** (branch `muse/rtl-audit-accuracy`). `docs/AR_RTL_AUDIT_2026-12-04.md`: Check each finding against the current source; mark fixed or still open with the file name.
38. **Finish line wording** (branch `muse/finish-line-wording`). `docs/FINISH_LINE.md`: Check item 1 names the right APK and workflow (see docs/ANDROID_INSTALL.md); wording fixes only.
39. **Open items currency** (branch `muse/open-items-currency`). `docs/OPEN_ITEMS.md`: Compare each open item with `01_Projects/A30_AI_Executive/AI_STATE.md` and `docs/PROJECT_STATUS.md`; list stale lines, change only clear typos.
40. **Project status currency** (branch `muse/project-status-currency`). `docs/PROJECT_STATUS.md`: Same currency check against AI_STATE.md; list stale lines, patch clear typos.
41. **V1 acceptance wording** (branch `muse/v1-acceptance-wording`). `docs/V1_ACCEPTANCE.md`: Wording and consistency pass; criteria and numbers unchanged.
42. **Known limits facts** (branch `muse/known-limits-facts`). `docs/release/V0_1_KNOWN_LIMITS.md`: Check each limit is still true against AI_STATE.md; list outdated ones, no deletions.
43. **Changelog review** (branch `muse/changelog-review`). `docs/release/CHANGELOG_since_53d68ff8.md`: Typo and clarity pass; entries, commit ids and dates unchanged.
44. **Operations runbook review** (branch `muse/operations-runbook-review`). `docs/OPERATIONS_RUNBOOK.md`: Clarity and broken-reference pass; no procedure changes.
45. **Operator runbook review** (branch `muse/operator-runbook-review`). `docs/OPERATOR_RUNBOOK.md`: Clarity and broken-reference pass; list steps that duplicate OPERATIONS_RUNBOOK.md.
46. **Runbook quickstart review** (branch `muse/runbook-quickstart-review`). `docs/RUNBOOK_QUICKSTART.md`: Clarity pass and link check.
47. **Prod deploy guide review** (branch `muse/prod-deploy-guide-review`). `docs/PRODUCTION_DEPLOYMENT_GUIDE.md`: Check commands and service names against `render.yaml` (read only); list mismatches.
48. **Disaster recovery review** (branch `muse/disaster-recovery-review`). `docs/DISASTER_RECOVERY.md`: Clarity pass; check it does not promise anything the free tier cannot do.
49. **Backup status review** (branch `muse/backup-status-review`). `docs/BACKUP_STATUS.md`: Check dates and numbers are labelled with their source; list unlabelled ones.
50. **Rollback rehearsal review** (branch `muse/rollback-rehearsal-review`). `docs/ROLLBACK_REHEARSAL.md`: Clarity pass; steps and results unchanged.
51. **Free tier limits review** (branch `muse/free-tier-limits-review`). `docs/FREE_TIER_LIMITS_AND_MONITORING.md`: Check each limit named against the provider's public pricing page and list ones that moved; no number edits without a source link.
52. **Perf budget review** (branch `muse/perf-budget-review`). `docs/PERF_BUDGET.md`: Clarity pass; numbers unchanged.
53. **Perf cost review** (branch `muse/perf-cost-review`). `docs/PERF_COST.md`: Clarity pass and units check (CU-h, seconds, MB).
54. **Coverage ci review** (branch `muse/coverage-ci-review`). `docs/COVERAGE_CI.md`: Clarity pass and link check.
55. **Credential sweep doc** (branch `muse/credential-sweep-doc`). `docs/CREDENTIAL_SWEEP.md`: Check the document itself contains no secret values or personal data; report in the chat file.
56. **Pentest checklist review** (branch `muse/pentest-checklist-review`). `docs/PENTEST_CHECKLIST.md`: Group items by area and mark which are covered by docs/LIVE_AUDIT_2026-12-05.md; no new tests.
57. **Load and zap review** (branch `muse/load-and-zap-review`). `docs/LOAD_AND_ZAP.md`: Clarity pass; check tool names and flags are spelled right.
58. **Soc architecture review** (branch `muse/soc-architecture-review`). `docs/SECURITY_SOC_ARCHITECTURE.md`: Typos, broken references, unclear sentences; no design changes.
59. **Sandbox oauth review** (branch `muse/sandbox-oauth-review`). `docs/SANDBOX_AND_OAUTH.md`: Clarity pass and link check.
60. **Google oauth checklist review** (branch `muse/google-oauth-checklist-review`). `docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md`: Check each step against Google's current public help pages and list steps that changed (link each source).
61. **Posthog integration review** (branch `muse/posthog-integration-review`). `docs/POSTHOG_INTEGRATION.md`: Clarity pass; note which parts are on or off in production per AI_STATE.md.
62. **Support contact setup review** (branch `muse/support-contact-setup-review`). `docs/SUPPORT_CONTACT_SETUP.md`: Check the file contains no real phone number or email address; report in the chat file.
63. **Calendar spike review** (branch `muse/calendar-spike-review`). `docs/CALENDAR_READONLY_SPIKE.md`: Clarity pass and status line (spike only, not built).
64. **Browser automation review** (branch `muse/browser-automation-review`). `docs/BROWSER_AUTOMATION.md`: Clarity pass; state clearly what is off by default.
65. **Architecture one pager review** (branch `muse/architecture-one-pager-review`). `docs/ARCHITECTURE_ONE_PAGER.md`: Check each component named still exists in the repo (read only); list renamed ones.
66. **Api reference vs generated** (branch `muse/api-reference-vs-generated`). `docs/API_REFERENCE.md and docs/API_ENDPOINTS.generated.md`: List endpoints in one and not the other; add missing rows to API_REFERENCE.md only.
67. **Board doc review** (branch `muse/board-doc-review`). `docs/BOARD.md`: Clarity pass and status check against the backlog files.
68. **Backlog doc review** (branch `muse/backlog-doc-review`). `docs/BACKLOG.md and docs/BACKLOG_PROCESS.md`: Wording and consistency; do not reorder items.
69. **Matrix wave34 review** (branch `muse/matrix-wave34-review`). `docs/MATRIX_wave34.md`: Check each row's status label uses the same vocabulary (built, gated, live-tested); list odd labels.
70. **Traceability review** (branch `muse/traceability-review`). `docs/TRACEABILITY_MATRIX.md and docs/TRACEABILITY_STATUS.md`: Find rows pointing at files that no longer exist; list them.
71. **Wave9 candidates review** (branch `muse/wave9-candidates-review`). `docs/WAVE9_CANDIDATES.md`: Clarity pass; mark candidates that are already done.
72. **Post v1 plan review** (branch `muse/post-v1-plan-review`). `docs/POST_V1_PLAN.md`: Clarity pass; make sure nothing in it is described as already done.
73. **Personal knowledge flow review** (branch `muse/personal-knowledge-flow-review`). `docs/PERSONAL_KNOWLEDGE_FLOW.md`: Clarity pass; check the flow matches the current Memory screen wording.
74. **Owner session checklist review** (branch `muse/owner-session-checklist-review`). `docs/OWNER_SESSION_CHECKLIST.md`: Clarity pass; check step names match current UI labels.
75. **Auth boot order review** (branch `muse/auth-boot-order-review`). `docs/auth-boot-order.md`: Clarity pass; order unchanged.
76. **Counts reconciliation review** (branch `muse/counts-reconciliation-review`). `docs/counts-reconciliation.md`: Check each number states its date and source; list ones that do not.
77. **Rls audit doc review** (branch `muse/rls-audit-doc-review`). `docs/rls-audit-7-tables.md and docs/RLS_EMAIL_LOGIN_CODES_FINDING.md`: Clarity pass; findings unchanged.
78. **Security retro review** (branch `muse/security-retro-review`). `docs/wave1-5-security-retro.md`: Clarity pass and typo fixes.
79. **Android login test review** (branch `muse/android-login-test-review`). `docs/android-login-test.md and docs/android-phone-control.md`: Clarity pass; consistency with docs/ANDROID_PHONE_TEST.md.
80. **P9 reports review** (branch `muse/p9-reports-review`). `docs/P9_VALIDATION_REPORT.md, docs/P9.1_VALIDATION_REPORT.md and docs/P9.2_PRODUCTION_BLOCKERS_AND_PATCHES.md`: Typo pass only; these are historical records, so results and dates stay as written.
81. **Adr review** (branch `muse/adr-review`). `docs/adr/0001-baseline-decisions.md, docs/adr/0002-three-tier-role-model.md and docs/adr-0002-backfill-check.md`: Typos and unclear sentences; decisions unchanged.
82. **Probe and ops plan review** (branch `muse/probe-and-ops-plan-review`). `docs/PROBE_wave5_8_2026-12-04.md and docs/ops_plan.md`: Typo pass; results and dates unchanged.

## Batch 5 (46 tasks, assigned 2026-12-05). Parallel, one branch per task: `muse/<topic>`

Same rules as batch 4: one branch per task, real commits, named files only (no code, no `translations.ts`). Lists go under `Review notes (2026-12-05)` in the same file. Check every claim you change against the code or live source first and name the source. These files are different from batches 3 and 4. Paths starting with `docs/` or `apps/` in task text are under `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`. Do not edit files that hold the owner personal preferences or identity.

83. **Agents and skills review** (branch `muse/agents-and-skills-review`). `01_Projects/A30_AI_Executive/AGENTS_AND_SKILLS.md`: Typos and unclear sentences; check each named agent or skill exists in the repo (read only) and list renamed ones.
84. **Ai handoff review** (branch `muse/ai-handoff-review`). `01_Projects/A30_AI_Executive/AI_HANDOFF.md`: Clarity pass; list statements that disagree with `AI_STATE.md`, change only clear typos.
85. **Ai read first review** (branch `muse/ai-read-first-review`). `01_Projects/A30_AI_Executive/AI_READ_FIRST.md`: Link check: every file it names exists; list broken names.
86. **Architecture md review** (branch `muse/architecture-md-review`). `01_Projects/A30_AI_Executive/ARCHITECTURE.md`: Typos and broken references; no design changes.
87. **Business governance review** (branch `muse/business-governance-review`). `01_Projects/A30_AI_Executive/BUSINESS_AND_RESOURCE_GOVERNANCE.md`: Clarity pass; check nothing in it promises spending or paid tiers (the project is free tier only).
88. **Data api contracts review** (branch `muse/data-api-contracts-review`). `01_Projects/A30_AI_Executive/DATA_AND_API_CONTRACTS.md`: Check each named endpoint exists in `Implementation/AI-Platform/docs/API_REFERENCE.md`; list missing ones.
89. **Decisions md review** (branch `muse/decisions-md-review`). `01_Projects/A30_AI_Executive/DECISIONS.md`: Typos only; decisions and dates unchanged.
90. **Implementation migration review** (branch `muse/implementation-migration-review`). `01_Projects/A30_AI_Executive/IMPLEMENTATION_MIGRATION.md`: Typos and clarity; run ids and commit ids unchanged.
91. **Master architecture review** (branch `muse/master-architecture-review`). `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`: Typos and broken references; list engines named that have no code.
92. **Project history review** (branch `muse/project-history-review`). `01_Projects/A30_AI_Executive/PROJECT_HISTORY.md`: Typo pass only; history stays as written.
93. **Project readme review** (branch `muse/project-readme-review`). `01_Projects/A30_AI_Executive/README.md`: Link check and clarity; list stale statements.
94. **Requirements review** (branch `muse/requirements-review`). `01_Projects/A30_AI_Executive/REQUIREMENTS.md`: Wording pass; mark each requirement built, partly built or not built using `docs/TRACEABILITY_MATRIX.md` as the source.
95. **Roadmap review** (branch `muse/roadmap-review`). `01_Projects/A30_AI_Executive/ROADMAP.md`: Clarity pass; make sure items already done are not described as future.
96. **Security md review** (branch `muse/security-md-review`). `01_Projects/A30_AI_Executive/SECURITY.md`: Check it matches `docs/LIVE_AUDIT_2026-12-05.md` and `docs/PENTEST_CHECKLIST.md`; list differences, no policy changes.
97. **Traceability md review** (branch `muse/traceability-md-review`). `01_Projects/A30_AI_Executive/TRACEABILITY.md`: Find rows that point at files that no longer exist; list them.
98. **Ux communication review** (branch `muse/ux-communication-review`). `01_Projects/A30_AI_Executive/UX_AND_COMMUNICATION.md`: Clarity pass; check it agrees with the voice rules in `apps/web/src/i18n/arCopy.test.ts` (read only).
99. **Validation md review** (branch `muse/validation-md-review`). `01_Projects/A30_AI_Executive/VALIDATION.md`: Typos and clarity; results unchanged.
100. **Platform readme review** (branch `muse/platform-readme-review`). `01_Projects/A30_AI_Executive/Implementation/AI-Platform/README.md`: Check every command and path in it exists; list stale ones.
101. **Android readme review** (branch `muse/android-readme-review`). `01_Projects/A30_AI_Executive/Implementation/AI-Platform/apps/android/README.md`: Check it matches `docs/ANDROID_INSTALL.md`; list differences.
102. **Probes readme review** (branch `muse/probes-readme-review`). `01_Projects/A30_AI_Executive/Implementation/AI-Platform/tools/probes/README.md`: Check each probe named exists in the folder; list missing ones.
103. **Root readme review** (branch `muse/root-readme-review`). `README.md`: Link check and clarity; no new claims.
104. **Contributing review** (branch `muse/contributing-review`). `CONTRIBUTING.md`: Clarity pass; check the commands it names still exist.
105. **Root security review** (branch `muse/root-security-review`). `SECURITY.md`: Clarity pass; check it contains no private contact data.
106. **Root agents review** (branch `muse/root-agents-review`). `AGENTS.md`: Typos and unclear sentences; rules unchanged.
107. **Issue template bug review** (branch `muse/issue-template-bug-review`). `.github/ISSUE_TEMPLATE/bug_report.md`: Clarity pass on the template text only.
108. **Issue template feature review** (branch `muse/issue-template-feature-review`). `.github/ISSUE_TEMPLATE/feature_request.md`: Clarity pass on the template text only.
109. **Build lessons review** (branch `muse/build-lessons-review`). `00_System/Build_Lessons.md`: Typos and clarity; run numbers and links unchanged.
110. **Directory map review** (branch `muse/directory-map-review`). `00_System/Directory_Map.md`: Check each folder named exists; list missing or new folders.
111. **Prompt standards review** (branch `muse/prompt-standards-review`). `02_Knowledge/Prompt_Library/00_Prompt_Standards.md`: Typos and clarity; rules unchanged.
112. **Prompt preamble review** (branch `muse/prompt-preamble-review`). `02_Knowledge/Prompt_Library/00_Shared_Preamble.md`: Typos and clarity; wording of rules unchanged.
113. **Prompt automation designer review** (branch `muse/prompt-automation-designer-review`). `02_Knowledge/Prompt_Library/Automation_Designer.md`: Typos and clarity only.
114. **Prompt content strategist review** (branch `muse/prompt-content-strategist-review`). `02_Knowledge/Prompt_Library/Content_Strategist.md`: Typos and clarity only.
115. **Prompt data analyst review** (branch `muse/prompt-data-analyst-review`). `02_Knowledge/Prompt_Library/Data_Analyst.md`: Typos and clarity only.
116. **Prompt decision analyst review** (branch `muse/prompt-decision-analyst-review`). `02_Knowledge/Prompt_Library/Decision_Analyst.md`: Typos and clarity only.
117. **Prompt document reviewer review** (branch `muse/prompt-document-reviewer-review`). `02_Knowledge/Prompt_Library/Document_Reviewer.md`: Typos and clarity only.
118. **Prompt information extractor review** (branch `muse/prompt-information-extractor-review`). `02_Knowledge/Prompt_Library/Information_Extractor.md`: Typos and clarity only.
119. **Prompt knowledge curator review** (branch `muse/prompt-knowledge-curator-review`). `02_Knowledge/Prompt_Library/Knowledge_Curator.md`: Typos and clarity only.
120. **Prompt learning tutor review** (branch `muse/prompt-learning-tutor-review`). `02_Knowledge/Prompt_Library/Learning_Tutor.md`: Typos and clarity only.
121. **Prompt project planner review** (branch `muse/prompt-project-planner-review`). `02_Knowledge/Prompt_Library/Project_Planner.md`: Typos and clarity only.
122. **Prompt engineer review** (branch `muse/prompt-engineer-review`). `02_Knowledge/Prompt_Library/Prompt_Engineer.md`: Typos and clarity only.
123. **Prompt research analyst review** (branch `muse/prompt-research-analyst-review`). `02_Knowledge/Prompt_Library/Research_Analyst.md`: Typos and clarity only.
124. **Prompt workspace assistant review** (branch `muse/prompt-workspace-assistant-review`). `02_Knowledge/Prompt_Library/Workspace_Assistant.md`: Typos and clarity only.
125. **Prompt library readme review** (branch `muse/prompt-library-readme-review`). `02_Knowledge/Prompt_Library/README.md`: Check each prompt file it lists exists; list missing ones.
126. **Prompt test suite review** (branch `muse/prompt-test-suite-review`). `02_Knowledge/Prompt_Library/Prompt_Test_Suite.md`: Typos and clarity; test cases unchanged.
127. **Folder readmes review** (branch `muse/folder-readmes-review`). `02_Knowledge/README.md, 03_Learning/README.md, 04_Content/README.md, 05_Automations/README.md and 06_Decisions/README.md`: Typo and link pass over the five folder READMEs.
128. **Image to pdf docs review** (branch `muse/image-to-pdf-docs-review`). `01_Projects/Image_to_PDF/README.md and 01_Projects/Image_to_PDF/BUILD.md`: Check the build steps still match the files in the folder; list differences.
