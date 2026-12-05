# My Workspace

The owner's central memory: his projects, knowledge and decisions in plain Markdown files, so any AI can pick up his context without starting from zero.

**Visibility:** this repository was made public by owner decision on 2026-12-04.

Change log: [CHANGELOG.md](CHANGELOG.md). Sharing this repo with a person or an AI: paste [the start-here message](00_System/Start_Here_Prompt.md).

Quick answers (for a new AI or reader)

| Question | Answer | Go to |
|---|---|---|
| What is this repo? | The owner's Git-based workspace for durable context and documents. Its one active build project is **A30 AI Executive**, an Arabic-first personal AI assistant (web app, Android WebView shell, FastAPI backend), free tier only. Image to PDF is a small finished Android utility. | [01_Projects/README.md](01_Projects/README.md) |
| What is the current state, and what is deployed where? | Kept in one place, with verification dates. Do not copy it elsewhere. Short outside-reader summary with a "What is live" table (web and API on Render, database on Neon). | [AI_STATE.md](01_Projects/A30_AI_Executive/AI_STATE.md), [PROJECT_STATUS.md](01_Projects/A30_AI_Executive/Implementation/AI-Platform/docs/PROJECT_STATUS.md) |
| Where is the code? | `01_Projects/A30_AI_Executive/Implementation/AI-Platform/` (apps/api, apps/web, apps/android, apps/worker, migrations, scripts). | [Implementation guide](01_Projects/A30_AI_Executive/Implementation/README.md), [docs index](01_Projects/A30_AI_Executive/Implementation/AI-Platform/docs/INDEX.md) |
| Where are the docs? | Project docs in `01_Projects/A30_AI_Executive/`; code-level docs in `Implementation/AI-Platform/docs/`. Start with the reading order in the A30 entry point. | [AI_READ_FIRST.md](01_Projects/A30_AI_Executive/AI_READ_FIRST.md) |
| Where are the release notes? | `Implementation/AI-Platform/docs/release/` (v0.1-rc1 draft, v1 skeleton, changelog, known limits). | [release index](01_Projects/A30_AI_Executive/Implementation/AI-Platform/docs/release/README.md) |
| How do I run the tests? | From `01_Projects/A30_AI_Executive/Implementation/AI-Platform/` run `bash scripts/pre_push_gate.sh` (tsc, vitest, pytest in two halves). This local gate is the standing check; GitLab CI is archived. | [AI-Platform README](01_Projects/A30_AI_Executive/Implementation/AI-Platform/README.md), [CONTRIBUTING.md](CONTRIBUTING.md) |
| What are the standing rules? | Free tier only; never claim untested success; report failures honestly; no secrets or personal data in the repo; no irreversible actions outside the delegated scope. | [Preferences.md](00_System/Preferences.md), [Rules.md](00_System/Rules.md) |
| How do I propose a change? | Work on a branch and send it for review. Only the lead merges to `main` and deploys. Helpers work on their own branches. | [CONTRIBUTING.md](CONTRIBUTING.md), [AGENTS.md](AGENTS.md) |
| Where are the chat samples and the archive? | Demo chat pages (public-site data only) and superseded or dormant material. | [chat-samples](chat-samples/README.md), [03_Archive](03_Archive/README.md) |

## Start here

Read [AGENTS.md](AGENTS.md). It is the one routing file: it says what to read for each kind of task, where things live and what the rules are.

## The structure

| Path | What is in it |
|---|---|
| [AGENTS.md](AGENTS.md) | The routing file for any AI or contributor |
| [00_System/](00_System/Directory_Map.md) | Identity, preferences, rules, the directory map, build lessons |
| [01_Projects/](01_Projects/README.md) | One folder per project: A30 AI Executive (with its code) and Image to PDF |
| [02_Knowledge/](02_Knowledge/README.md) | Reusable knowledge: the Prompt Library and the ideas backlog |
| [03_Archive/](03_Archive/README.md) | Superseded material kept for history |
| [chat-samples/](chat-samples/README.md) | Demo chat pages served by GitHub Pages |
| [SECURITY.md](SECURITY.md), [CONTRIBUTING.md](CONTRIBUTING.md) | Security policy and how to propose a change |

A folder exists only when it holds real content. New areas (learning, content, automations) get a folder when their first real file arrives, and are added to the [Directory Map](00_System/Directory_Map.md) in the same change.

## Privacy and security

This repository is public by owner decision (2026-12-04). Material written while it was private lived in older Git history; that history was rewritten on 2026-12-05 to remove personal data. Never commit passwords, API keys, tokens, private credentials or personal data. Follow the [Security Policy](SECURITY.md).
