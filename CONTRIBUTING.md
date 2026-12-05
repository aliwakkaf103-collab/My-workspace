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

## Docs move with the change

A change is not done until its docs match. In the same commit, update every place the point appears, check links between folders, and add a dated line to `CHANGELOG.md`.
