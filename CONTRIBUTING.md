# Contributing

This repository is public. Anything committed here can be read by anyone. Read `AGENTS.md` first.

## Rules
- Free tier only. Nothing paid.
- Never commit passwords, keys, tokens or personal data. See `SECURITY.md`.
- Never claim a feature works unless it was tested; say "built and gated" or "live-probed" and show how.
- Only the lead merges to `main` and deploys. Work on a branch (`b7/...`) and send it for review.
- Keep new web code compatible with Chrome 83 WebView (no `:has()`, no `inset-inline-end`, no `crypto.randomUUID`), or add a fallback.
- Arabic UI text needs both an Arabic and an English entry in `apps/web/src/i18n/translations.ts`.

## Before you open a review
From `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`:

```bash
bash scripts/pre_push_gate.sh   # tsc + vitest + pytest (two halves)
```

The gate must pass and the change must include a test. Docs changes are covered by `tests/unit/test_docs_b7.py`.

## Review notes
State: branch, commit, what changed, gate result, and live proof if any. Report problems you find even when they are not yours to fix.

## Review notes (2026-12-05)

Clarity pass (task 104, branch `muse/contributing-review`). No content
rewrites were needed; every named command and reference was verified live
against main. Sources checked 2026-12-05:

- `bash scripts/pre_push_gate.sh` — exists at
  `01_Projects/A30_AI_Executive/Implementation/AI-Platform/scripts/pre_push_gate.sh`
  (HTTP 200). Its content matches the file's description: `npx tsc --noEmit`
  plus `npx vitest run`, then pytest split into two halves
  (`ls tests/unit/test_*.py | awk 'NR%2==...'`). The "tsc + vitest + pytest
  (two halves)" note is accurate.
- `tests/unit/test_docs_b7.py` — exists (HTTP 200) and lists
  `CONTRIBUTING.md` itself in `B7_DOCS`, so docs changes to this file are
  covered by it as claimed. It runs inside the gate because the gate globs
  `tests/unit/test_*.py`. It also checks that relative Markdown links
  resolve and that no email addresses or secret-looking tokens appear.
- `AGENTS.md` and `SECURITY.md` at the repo root — both exist (HTTP 200),
  so the file's references resolve.
- `apps/web/src/i18n/translations.ts` — exists (HTTP 200), so the rule that
  Arabic UI text needs both an Arabic and an English entry points at a real
  file. `arCopy.test.ts` was read first; it enforces both-language entries
  (e.g. `inviteActiveLabel` exists in both languages) and the tanwin-then-alef
  (ًا) standard. This file contains no Arabic text, so no Arabic wording
  decision was needed.
- Open item (not changed, no checked source): the branch example `b7/...`
  predates the current `muse/<topic>` branches used for agent work. Whether
  `b7/...` is still the right example for general contributors is a lead
  decision; left unchanged.
