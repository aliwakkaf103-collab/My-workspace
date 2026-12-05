# Owner requirements: coverage in this repo

- **Status:** Coverage check, 2026-12-05. Docs only. Nothing here was run or deployed.
- **Source:** the owner's own chat messages in the ChatGPT export (all 75 conversations, 2026-07-07 to 2026-11-29, read in full on the second pass). The export is private and is not in this repo. Rows use short IDs and my own wording, no quotes.
- **Rule:** where the owner only answered "yes" to a ChatGPT proposal, the content was ChatGPT's. It counts as endorsed, not authored (see `AI_DECISIONS.md`).

Status words: **Match** = stated in a canonical doc. **Partial** = stated, but a limit or detail was missing; the fix is named. **Out of scope** = personal or about third parties, kept out of this public repo on purpose.

## A30 project

| ID | Owner requirement (own wording) | Status | Where |
|---|---|---|---|
| OR-01 | Executive AI on his personal phone that helps with anything | Match | `REQUIREMENTS.md` section 1 and 2 |
| OR-02 | Scope is open-ended (play, build a site, speak or call for him) | Partial: now stated below | "Scope note" |
| OR-03 | Acts like him, hands and brain, built from scratch | Match | `REQUIREMENTS.md` FR-01 to FR-05 |
| OR-04 | Phone: 4 GB, Android 11, no root, hybrid | Match | `REQUIREMENTS.md` section 2, FR-10 |
| OR-05 | Not tied to one device, several devices | Match | FR-09 |
| OR-06 | Self-sufficient, meets its own needs | Match | `BUSINESS_AND_RESOURCE_GOVERNANCE.md`, FR-16, FR-17 |
| OR-07 | Fast on the phone | Partial: web budget exists, no Android target | `docs/PERF_BUDGET.md`; open item added to `docs/OPEN_ITEMS.md` |
| OR-08 | Own identity, accounts; must disclose it is AI | Match | FR-12, `UX_AND_COMMUNICATION.md` |
| OR-09 | Could earn money for itself | Match | FR-17; spending needs approval (FR-16) |
| OR-10 | Cost estimate | Match | `docs/PERF_COST.md`, `docs/FREE_TIER_LIMITS_AND_MONITORING.md` |
| OR-11 | Invoke by bubble, notification and voice | Match | `REQUIREMENTS.md` section 2 |
| OR-12 | Hybrid brain; block highly sensitive data | Match | section 2, FR-06 |
| OR-13 | Virtual display and Shizuku, picked automatically | Match | FR-10 |
| OR-14 | System proposes and tests skills, he approves first | Match | FR-14; build is post-v1 |
| OR-15 | High autonomy; confirm sensitive actions | Match | section 2, FR-08 |
| OR-16 | All permissions, important ones need his yes | Match | FR-08, `docs/blueprint/03-contracts/tenancy-and-roles.md` |
| OR-17 | Dedicated cloud agent that keeps testing the defence | Partial: M10 is a proposal | `docs/blueprint/04-sections/M10-security-team/HANDOFF.md`; open item added |
| OR-18 | One more security-team piece | Match | M10 (roles), FR-15 |
| OR-19 | Work in the background, not on the visible screen | Match | section 2, FR-10 |
| OR-20 | Do not repeat what was agreed; lose nothing | Match | `TRACEABILITY.md`, `PROJECT_HISTORY.md` |
| OR-21 | One full document, then a blueprint for developers | Match | `MASTER_PLAN_FULL_VERSION.md`, `docs/blueprint/` |
| OR-22 | Reach coding soon; fill the gaps | Match | `ROADMAP.md`, `AI_STATE.md` |
| OR-23 | Builder fixes, tests, and does not come back until tests pass | Partial: recorded now | `AI_DECISIONS.md` (2026-12-05) |
| OR-24 | A summary to carry into a new chat | Match | `AI_READ_FIRST.md`, `AI_HANDOFF.md` |
| OR-25 | Free only, no payment | Match | `AGENTS.md`, `00_System/Preferences.md` |
| OR-26 | Try Render free first, pay only after it works | Match | `docs/MIRROR_HOSTING_RUNBOOK.md`, `docs/FREE_TIER_LIMITS_AND_MONITORING.md` |
| OR-27 | Very small total budget | Match in effect (zero spend); the amount stays private | `AGENTS.md` |

## Upload and deploy project (GitHub, Codespaces, Actions, Render)

| ID | What happened | Status | Where |
|---|---|---|---|
| OR-30 | Source uploaded to GitHub, then copied into this workspace | Match | `PROJECT_HISTORY.md` repository section |
| OR-31 | Build and test ran in Actions and a cloud dev box | Partial: Codespaces use and the prompt relay to another AI developer are not recorded | `PROJECT_HISTORY.md` (addendum) |
| OR-32 | Hosting moved from paid-looking to free tiers | Match | `AI_STATE.md`, mirror runbook |
| OR-33 | Deploy status in the chats (API live, worker merged into the free web service, no payment method) | Match; history only | `AI_STATE.md`, `PROJECT_HISTORY.md` |

## My-workspace project

| ID | Owner requirement | Status | Where |
|---|---|---|---|
| OR-40 | One central workspace for projects, knowledge, learning, content, decisions | Match (folders 00 to 03; see the map) | `README.md`, `00_System/Directory_Map.md` |
| OR-41 | Learning, content and automations folders | Folders removed while empty; recreated when the owner supplies real content | `00_System/Directory_Map.md` |
| OR-42 | He declined self-creating agents for the workspace | Partial: recorded now | `AI_DECISIONS.md` (2026-12-05) |
| OR-43 | Workspace works from phone and computer, can run real tasks within granted permissions, keeps running when the chat app is closed, proposes but never creates its own agents or tools | Partial: recorded now. Still open: act inside granted permissions, or approve every step | `AI_DECISIONS.md` (2026-12-05); A30 covers the runtime side in FR-08 and FR-09 |
| OR-44 | Idea backlog for the workspace: Skill Foundry, coding agent, RAG assistant, voice assistant, Arabic assistant, prompt library | Partial: listed now as not started | `02_Knowledge/Ideas_Backlog.md` |
| OR-45 | Five public prompt sources reviewed for coding, RAG, tools, Arabic and voice prompts; plan of five topic projects | Partial: sources listed now | `02_Knowledge/Ideas_Backlog.md`; library in `02_Knowledge/Prompt_Library/` |
| OR-46 | Any key pasted into a chat or an uploaded file must be treated as exposed | Partial: recorded now; the owner must rotate such keys (values are not in this repo) | `AI_DECISIONS.md` (2026-12-05) |
| OR-47 | Security tests only on his own devices and systems | Match | FR-15 and the out-of-scope list in `REQUIREMENTS.md` section 5 |

## Out of scope of the repo

Study material, a lab on a family member's computer, security-lab experiments, a profile held by the chat app, and research on a named public figure's posts. They are personal or about third parties, so they are not recorded in this public repo.

## Scope note (OR-02)

The owner wants an assistant with open-ended reach: playing, building a website, writing or calling on his behalf, and similar. The product limits still apply to every one of these: AI disclosure and no human impersonation (FR-12), approval for anything external, sensitive or financial (FR-08, FR-16), and the out-of-scope list in `REQUIREMENTS.md` section 5. Each new kind of task enters as a skill or connector with its own approval (FR-11, FR-14). Phone calls and speaking for him have no built feature yet.
