# My Workspace

A centralized, Git-based workspace for organizing projects, knowledge, learning, content, decisions, and reusable working context.

**Visibility:** this repository was made public by owner decision on 2026-12-04.

## Start here

1. Read [AGENTS.md](AGENTS.md) for the operating guide for AI assistants and contributors.
2. Use the [Directory Map](00_System/Directory_Map.md) to find where information belongs.
3. Follow the workspace [Rules](00_System/Rules.md).
4. Check [Identity](00_System/Identity.md) and [Preferences](00_System/Preferences.md) for confirmed context and working preferences.
5. Use the [Prompt Library](02_Knowledge/Prompt_Library/README.md) for reusable prompts and prompt design standards.
6. Keep information in its most relevant canonical file instead of duplicating it.

## Workspace sections

| Section | Purpose | Guide |
|---|---|---|
| [00_System](00_System/) | Workspace identity, preferences, rules, and structure | [System guide](00_System/README.md) |
| [01_Projects](01_Projects/) | Project-specific plans, notes, and progress | [Projects guide](01_Projects/README.md) |
| [02_Knowledge](02_Knowledge/) | Reusable reference material and researched knowledge | [Knowledge guide](02_Knowledge/README.md) |
| [03_Learning](03_Learning/) | Learning plans, notes, and exercises | [Learning guide](03_Learning/README.md) |
| [04_Content](04_Content/) | Drafts, outlines, and content planning | [Content guide](04_Content/README.md) |
| [05_Automations](05_Automations/) | Automation ideas, specifications, and documentation | [Automations guide](05_Automations/README.md) |
| [06_Decisions](06_Decisions/) | Durable decisions and their rationale | [Decisions guide](06_Decisions/README.md) |
| [07_Archive](07_Archive/) | Inactive or superseded material retained for reference | [Archive guide](07_Archive/README.md) |
| [chat-samples](chat-samples/) | A30-built demo chat-assistant pages, one per business (public sites only, not affiliated) | [Samples guide](chat-samples/README.md) |

The folder map with placement rules lives in the [Directory Map](00_System/Directory_Map.md).

## Working principles

- Treat this repository as the durable source of truth for confirmed workspace context.
- Distinguish confirmed information and accepted decisions from proposals and open questions.
- Create documents and folders when there is real content to organize; avoid empty structures.
- Record important decisions with their reasoning.
- Update the relevant index or map when the structure changes.

## Privacy and security

This repository is public by owner decision (2026-12-04); material written while it was private may still live in older Git history. Never commit passwords, API keys, access tokens, private credentials, or sensitive personal data. The root `.gitignore` excludes common local metadata and secret-file patterns, but it is only a safeguard against accidental additions; it does not protect files already tracked by Git or replace review before committing. Follow the repository [Security Policy](SECURITY.md) for prevention and incident handling.

## Review notes (2026-12-05)

### Workspace reorganization pass (branch `reorg/2026-12-05-workspace-navigation`)

- Fixed: the 00_System row's Guide link now points to the new [00_System/README.md](00_System/README.md), closing the gap noted in the earlier review below.
- Added: a `chat-samples` row (new [chat-samples/README.md](chat-samples/README.md) states that folder's purpose), so every top-level folder is now listed here.
- Both new links verified locally against the working tree on 2026-12-05.

### Earlier notes from 2026-12-05

- Link check (task 103, base commit 68c3855): all 15 file links in this README returned HTTP 200 from `raw.githubusercontent.com/.../main` on 2026-12-05 — AGENTS.md, 00_System/Directory_Map.md, 00_System/Rules.md, 00_System/Identity.md, 00_System/Preferences.md, 02_Knowledge/Prompt_Library/README.md, 01_Projects/README.md, 02_Knowledge/README.md, 03_Learning/README.md, 04_Content/README.md, 05_Automations/README.md, 06_Decisions/README.md, 07_Archive/README.md, SECURITY.md. No broken links found.
- All 8 section directories exist on main: confirmed live because each section's README.md (or, for 00_System, its four named files) returned HTTP 200.
- Privacy claim verified: the live root `.gitignore` (HTTP 200) excludes local metadata (`.DS_Store`, `Thumbs.db`, `Desktop.ini`) and secret-file patterns (`.env`, `*.pem`, `*.key`, `credentials.json`, `secrets.json`, `secrets/`, `.ssh/`, `id_rsa`, `id_ed25519`), matching the wording in the "Privacy and security" section. The public-visibility statement is consistent with unauthenticated raw fetches succeeding; the date 2026-12-04 is the owner's own statement and was not independently re-verified.
- Clarity observation, no change made: in the sections table the 00_System row's "Guide" link points to the same directory as its "Section" link, unlike the other rows whose Guide links point to a section README.md. `00_System/README.md` was checked live and returns 404, so no better target exists without creating a new file; left unchanged (out of scope for a docs-only review).
- Arabic wording: `apps/web/src/i18n/arCopy.test.ts` was read before this review as required; this README contains no Arabic text, so no Arabic wording decision applied.
- No content changes were needed; no new claims added.
