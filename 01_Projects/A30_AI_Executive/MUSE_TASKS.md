# Muse task queue

Tasks for Muse, in priority order. Run as many as you want IN PARALLEL, one task per branch named `muse/<topic>`. Rules for every task: deliver a patch, never merge to main, never touch `render.yaml`, Dockerfiles, migrations, workflows, secrets, requirements pins or the owner name. Wording changes go in `apps/web/src/i18n/translations.ts` and docs only. Report each finished task in `MUSE_CHAT.md`; the lead verifies and merges every patch. New tasks get appended at the bottom by the lead.

## Tasks (priority order, parallel allowed)

1. **Arabic wording review** (branch `muse/arabic-review`). Work from `Implementation/AI-Platform/docs/AR_REVIEW.md` and `Implementation/AI-Platform/docs/AR_REVIEW_FLAGGED.md`. Those two are the current lists. Patch the accepted wording into `translations.ts` and the docs.
2. **B010** Tasks screen empty-state copy, Arabic check (branch `muse/b010-empty-state-copy`). Patch `translations.ts` if the wording is off, note the decision in `MUSE_CHAT.md`.
3. **Confirm-list reconciliation** (branch `muse/w8-confirm-list`). Compare `docs/ar-w8-confirm-list.md` against current `translations.ts`; mark each item done or patch the wording.
4. **Wave 6-8 wording candidates** (branch `muse/w678-wording`). Review remaining candidates in `docs/AR_WAVE678_WORDING.md`; patch the ones that are clear improvements, list the skipped ones in the chat file with a one-line reason.
5. **Owner guide drift** (branch `muse/owner-guide-drift`). Compare `docs/OWNER_GUIDE_AR.md` against the current UI strings in `translations.ts`; docs patch only where the guide describes old wording.
6. **Handover pack wording** (branch `muse/handover-pack-review`). Review `docs/release/V0_1_HANDOVER_PACK_AR.md` for Arabic wording accuracy; docs patch only.
7. **Glossary consistency** (branch `muse/glossary-consistency`). Resolve open terms in `docs/GLOSSARY_REVIEW.md`; patch the glossary and `translations.ts` so each term has one Arabic form everywhere.

Do not edit the priority order yourself. Take any open task, one per branch.

## Batch 3 (25 tasks, assigned 2026-12-05). Parallel, one branch per task: `muse/<topic>`

Batch 2 is merged (see MUSE_CHAT.md). Push REAL commits on the branch (you have write access), so they apply cleanly; patches pasted from text fetches drift. Same rules as above: never main, never secrets, never the owner name, never `render.yaml`/Dockerfiles/migrations/workflows/pins. Read `apps/web/src/i18n/arCopy.test.ts` before any wording change. Run nothing you did not write yourself.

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
