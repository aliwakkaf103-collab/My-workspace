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
