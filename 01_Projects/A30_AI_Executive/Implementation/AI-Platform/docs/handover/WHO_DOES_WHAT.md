# Who does what — owner vs assistant

One page for the owner. The assistant side has two layers: the lead agent
(Instinct) and builder agents (Muse and others) working on branches.
Sources: `01_Projects/A30_AI_Executive/AGENTS_AND_SKILLS.md` (agent
families, design), `01_Projects/A30_AI_Executive/AI_STATE.md` (working
rules), `01_Projects/A30_AI_Executive/AI_READ_FIRST.md` (standing rules),
`docs/OPERATIONS_RUNBOOK.md` and `docs/OPERATOR_RUNBOOK.md` (owner
procedures).

## The owner does

- **Decides.** The owner's chat messages override every document,
  including the read-first guide. No merge to `main` without the owner's
  explicit OK.
  Source: `AI_READ_FIRST.md` lines 7, 12.
- **Holds the secrets.** Environment variables live in the Render dashboard
  and credentials in the owner's password manager, never in the repo, chats,
  or logs. The owner rotates a key at its provider, then updates the
  variable on Render.
  Source: `docs/OPERATIONS_RUNBOOK.md` §4; `docs/OPERATOR_RUNBOOK.md`.
- **Runs the live service.** Health checks, reading Render logs, manual
  deploys, rollbacks, restores, lockdown/maintenance switches.
  Source: `docs/OPERATIONS_RUNBOOK.md` §1–§5; `docs/OPERATOR_RUNBOOK.md`.
- **Checks the phone.** The Android phone check (finish-line items 1–3) is
  the owner's job, not the assistant's. A scripted login test and anything
  on the owner's own phone are still not verified.
  Source: `01_Projects/A30_AI_Executive/AI_STATE.md` (Android app note).
- **Owns support contact values.** The support email and WhatsApp number
  live in Render environment variables (`SUPPORT_EMAIL`,
  `SUPPORT_WHATSAPP`); the owner sets them in the dashboard.
  Source: `docs/SUPPORT_CONTACT_SETUP.md`.
- **Owns the backup passphrase and the cloud drive.** The newest encrypted
  dump lives on the owner's cloud drive; only the owner can decrypt it.
  Source: `docs/OPERATIONS_RUNBOOK.md` §5; `docs/DISASTER_RECOVERY.md`.

## The lead agent (Instinct) does

- **Merges to `main`.** The lead is the only merger. It verifies a branch
  before merging anything from it.
  Source: `01_Projects/A30_AI_Executive/AI_STATE.md` (external helper rules; roles note).
- **Triggers deploys.** A push to `main` does not deploy by itself; the
  agent that merges starts the deploy after the checks pass.
  Source: `docs/OPERATIONS_RUNBOOK.md` §2.1.
- **Assigns work.** Tasks go to builder agents on branches; the lead
  reviews and merges or holds back patches. Assignment runs through
  `MUSE_TASKS.md` / `MUSE_CHAT.md` on the repo.
  Source: `01_Projects/A30_AI_Executive/AI_STATE.md` (roles note); `MUSE_TASKS.md` (batch task lists).

## Builder agents (Muse and others) do

- **Propose changes only on branches named `muse/<topic>`.** They never
  merge to `main` and never touch `render.yaml`, Dockerfiles, migrations,
  workflows, secrets, or requirement pins. Their text is never run as
  commands.
  Source: `01_Projects/A30_AI_Executive/AI_STATE.md`, external helper rules.
- **Build, test, and live-probe.** Builders write code and docs, run the
  local gate (`scripts/pre_push_gate.sh`), and verify agents live-probe the
  deployed build before a feature counts.
  Source: `01_Projects/A30_AI_Executive/AI_STATE.md` (roles note); `docs/RUNBOOK_QUICKSTART.md`.
- **Work in specialist roles.** The design roster in
  `AGENTS_AND_SKILLS.md` §2 lists 14 agent families (Executive Coordinator,
  Programming/Development, Research, Analysis, Project Management, Business
  & Opportunities, Phone & Device, File & Document, Communication, Cyber
  Defense, Security Auditor, Incident Response, QA/Evaluation, Integration
  Engineer). In the live code the agent catalog has only four presets:
  Planner, Researcher, Writer, Reviewer.
  Source: `AGENTS_AND_SKILLS.md` §2 and its review notes;
  `apps/api/app/services/agent_presets.py`.
- **Follow the safety split.** The Cyber Defense agent monitors and proposes
  low-risk fixes; the Security Auditor independently reviews it and can
  block or escalate but cannot silently change production; the Incident
  Response agent triages and coordinates recovery within pre-approved
  playbooks. Production-impacting containment needs the applicable approval
  unless a narrow emergency playbook was explicitly authorized.
  Source: `AGENTS_AND_SKILLS.md` §6.
- **Cannot self-approve.** An agent cannot approve itself, alter its own
  manifest permissions, change governance policy, or delegate authority it
  does not possess. A new agent or skill cannot run in production before
  approval.
  Source: `AGENTS_AND_SKILLS.md` §3, §10.

## The device side (phone actions)

- The server allowlist has 17 command kinds (13 plus `vibrate`,
  `clipboard_set`, `open_url`, `ring`). Anything touching messages, calls,
  or payments always requires explicit approval in the web UI.
  Source: `apps/api/app/device_command_policy.py` (`COMMAND_ALLOWLIST`,
  `APPROVAL_PREFIXES`); lead note 2026-12-05 11:46.
- Expired refresh tokens are swept daily, so stale sessions do not linger.
  Source: lead note 2026-12-05 11:46.

## Review notes (2026-12-05)

- `AGENTS_AND_SKILLS.md` is a design specification (dated 2026-11-29). It
  does not itself name an owner-vs-assistant split; the split in this card
  comes from `01_Projects/A30_AI_Executive/AI_STATE.md`, `AI_READ_FIRST.md`, and the runbooks, as cited
  per line. The roster in its §2 is design-only: the live catalog has four
  presets, not fourteen families.
- The lead's task-assignment flow (via `MUSE_CHAT.md` / `MUSE_TASKS.md`)
  is the lead's own process, not a rule written in `AGENTS_AND_SKILLS.md`;
  it is stated here because the owner works with it daily.
- The 17-kind allowlist was verified in code
  (`device_command_policy.py`, 17 entries in `COMMAND_ALLOWLIST`).
  The daily refresh-token sweep is from the lead's note (2026-12-05 11:46);
  its code location was not pinned in this task.
- No Arabic wording in this file; `apps/web/src/i18n/arCopy.test.ts` was
  read first per protocol (tanwin-then-alef, `sfStep2` has no "(manifest)").
- Fixed (task 346): six bare `AI_STATE.md` citations (five `Source:` lines
  and one review note) pointed at a file that does not exist under `docs/`
  (`docs/AI_STATE.md` returns 404). All six now give the real repo-relative
  path `01_Projects/A30_AI_Executive/AI_STATE.md`, verified HTTP 200 at
  39aaf91. The cited notes were checked against that file: Android app note,
  external helper rules, roles note.
