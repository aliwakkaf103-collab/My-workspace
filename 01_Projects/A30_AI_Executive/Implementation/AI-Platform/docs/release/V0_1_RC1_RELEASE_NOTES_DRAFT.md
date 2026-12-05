# A30 v0.1-rc1 release notes (DRAFT, not published)

Status: draft — for the owner's review only. Nothing here claims live success beyond the evidence named in each line. Numbers that change live in `01_Projects/A30_AI_Executive/AI_STATE.md`.

## What v0.1 is
A free-tier AI executive assistant: Arabic-first chat, long-term memory, documents, tasks with approvals, and tenant-isolated data. The web app runs on the Render static site; the Android app is a WebView wrapper (debug APK, unsigned for distribution).

## New since the last handover (see `CHANGELOG_since_53d68ff8.md`)
- A simpler header and drawer, nested chat history, and a single Share menu for transcript export.
- "Soon" badges instead of dead buttons.
- An update dialog that forces a refresh when a new build is live.
- Automatic chat titles after 5 messages.

## Works (evidence in `V0_1_WORKS_AND_OFF_AR.md`)
Email login, chat, memory save/delete, upload with progress, offline banner, draft autosave, tenant isolation (two-account probe), and encrypted backup with one successful restore.

## Off or not proven
Monitors, the agent supervisor, and skill execution (all off on purpose); Google sign-in inside the app (hidden), and completing it in the browser (untested); voice reply (free quota); phone commands (server side only); and anything on a real phone (tested only on emulator Android 11 / WebView 83 so far).

## Known problems
See `V0_1_KNOWN_LIMITS.md`. Open decisions for the owner: Arabic wording review (594 strings), ADR-0002 role migration, archive move of old zips. The privacy page still states that data is stored on Render, while production data is on Neon (see `PRIVACY_NOTE_AR.md`).

## Upgrade and rollback
Deploys are triggered by the lead only. Rollback steps: `OPERATIONS_RUNBOOK.md` section 3 and `ROLLBACK_REHEARSAL.md`.

## Before calling it rc1
1. The owner runs the 14-step phone test (`release/V0_1_PHONE_TEST_AR.md`) and reports.
2. A newer smoke run on current main passes.
3. Privacy page corrected.
4. A changelog entry added to the in-app "what's new".
