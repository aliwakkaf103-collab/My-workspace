# A30 batch 10 index: pages created in batch 10

Batch 10 (tasks 329-378, 2026-12-05), base `39aaf91`. This page links every
page created new in this batch. Pages that already existed and were only
revised in this batch are listed separately at the bottom, not as new pages.

## New engine gap pages (tasks 351-362)

One gap page per engine with no code or with partial coverage, design in
`MASTER_ARCHITECTURE.md` versus code today. Status words follow
`MASTER_PLAN_FULL_VERSION.md` section 9: engines 10, 13, 21, 23, 24 are
not built; engines 07, 08, 11, 14, 18, 19, 25 are partial.

- [ENGINE_10_EVALUATION_GAP.md](status/ENGINE_10_EVALUATION_GAP.md) (task 351): engine 10, evaluation and quality — not built; the smallest first slice that could be built free.
- [ENGINE_13_IDENTITY_GAP.md](status/ENGINE_13_IDENTITY_GAP.md) (task 352): engine 13, identity and reputation — not built.
- [ENGINE_21_SCHEDULING_GAP.md](status/ENGINE_21_SCHEDULING_GAP.md) (task 353): engine 21, scheduling and time — not built; includes the read-only calendar spike in `docs/CALENDAR_READONLY_SPIKE.md`.
- [ENGINE_23_LEGAL_GAP.md](status/ENGINE_23_LEGAL_GAP.md) (task 354): engine 23, legal and policy — not built.
- [ENGINE_24_DECISION_GAP.md](status/ENGINE_24_DECISION_GAP.md) (task 355): engine 24, decision governance — not built; names `plan_gate` and `task_review` as the nearest code.
- [ENGINE_07_RESEARCH_GAP.md](status/ENGINE_07_RESEARCH_GAP.md) (task 356): engine 07, research — partial coverage; what exists, what does not.
- [ENGINE_08_PROACTIVE_GAP.md](status/ENGINE_08_PROACTIVE_GAP.md) (task 357): engine 08, proactive — partial coverage.
- [ENGINE_11_INTEGRATION_GAP.md](status/ENGINE_11_INTEGRATION_GAP.md) (task 358): engine 11, integration — partial coverage.
- [ENGINE_14_BUSINESS_GAP.md](status/ENGINE_14_BUSINESS_GAP.md) (task 359): engine 14, business — partial coverage.
- [ENGINE_18_PRIVACY_GAP.md](status/ENGINE_18_PRIVACY_GAP.md) (task 360): engine 18, privacy — partial coverage; links `docs/DATA_SAFETY.md`.
- [ENGINE_19_FILES_GAP.md](status/ENGINE_19_FILES_GAP.md) (task 361): engine 19, files — partial coverage.
- [ENGINE_25_CONTROL_GAP.md](status/ENGINE_25_CONTROL_GAP.md) (task 362): engine 25, control — partial coverage; states plainly there is no emergency stop module.

## New release pages (tasks 364-365)

- [V1_RELEASE_NOTES_SKELETON.md](release/V1_RELEASE_NOTES_SKELETON.md) (task 364): release notes skeleton for the first full version; sections for what works, what is off, what is not built, and known limits, each linking to an existing page; no claims without a link.
- [V1_ANNOUNCEMENT_CHECKLIST.md](release/V1_ANNOUNCEMENT_CHECKLIST.md) (task 365): checklist of the checks that must be true before the version is announced, one yes/no check each, taken from `docs/FINISH_LINE.md` and `docs/V1_ACCEPTANCE.md`.

## New handover page (task 367)

- [OWNER_ACTIONS_NEEDED.md](handover/OWNER_ACTIONS_NEEDED.md) (task 367): everything only the owner can do (phone checks, Arabic string review, CI route choice, voice check), each with the exact steps from existing pages.

## New FAQ pages (tasks 369-370)

- [FAQ_ANDROID_AR.md](faq/FAQ_ANDROID_AR.md) (task 369, Arabic): install, update, phone control, and what is not tested on a device; links `docs/ANDROID_INSTALL.md`.
- [FAQ_LIMITS_AR.md](faq/FAQ_LIMITS_AR.md) (task 370, Arabic): free tier limits and what happens when the server is waking up; links `docs/FREE_TIER_LIMITS_AND_MONITORING.md`.

## New screen cards (tasks 373, 374, 376)

- [CARD_AGENTS_AR.md](cards/CARD_AGENTS_AR.md) (task 373, Arabic): the agents screen, same layout as the cards already in `docs/cards/`.
- [CARD_BUDGET_AR.md](cards/CARD_BUDGET_AR.md) (task 374, Arabic): the budget screen.
- [CARD_KNOWLEDGE_AR.md](cards/CARD_KNOWLEDGE_AR.md) (task 376, Arabic): the documents and knowledge screen.

## Revised in this batch (created in batch 9, not here)

These pages already existed at the base commit and were revised in batch 10;
they are not new pages of this batch.

- [WHO_DOES_WHAT.md](handover/WHO_DOES_WHAT.md) (task 368): brought in line with the front and Muse roles described in `MUSE_CHAT.md`; names kept generic.
- [FAQ_TASKS_AR.md](faq/FAQ_TASKS_AR.md) (task 371, Arabic): tasks, plans, and approvals as they work today.
- [FAQ_MEMORY_AR.md](faq/FAQ_MEMORY_AR.md) (task 372, Arabic): memory, export, and retention as they work today.
- [CARD_DEVICES_AR.md](cards/CARD_DEVICES_AR.md) (task 375, Arabic): the devices and phone control screen; the command panel only queues a ring today.
- [CARD_SETTINGS_AR.md](cards/CARD_SETTINGS_AR.md) (task 377, Arabic): the settings screen.

## Review notes (2026-12-05)

- Sources: `MUSE_TASKS.md` at base `39aaf91` (task list and filenames);
  `MASTER_PLAN_FULL_VERSION.md` section 9 (engine status words: 10, 13, 21,
  23, 24 not built; 07, 08, 11, 14, 18, 19, 25 partial).
- Existence checked live at `39aaf91`: the 20 new pages above return 404
  (do not exist yet); the 5 revised pages return 200 (exist, created in
  batch 9).
- The other batch 10 tasks run in parallel; filenames are exactly as assigned
  in `MUSE_TASKS.md`. If a parallel worker renames a page, this index needs a
  fix-up.
- This index is linked from nothing; it is the index.
