# Projects Index

Use this folder to track projects the user explicitly chooses to document.

## Project register

- [Image to PDF](Image_to_PDF/README.md) — Android utility MVP; local image-to-PDF conversion, native Kotlin/Compose source, build notes and QA checklist.
  - Status: MVP built; debug APK built in CI and tested on a phone (see `../00_System/Build_Lessons.md`). Detail README last updated 2026-11-29.
- [A30 AI Executive](A30_AI_Executive/README.md) — cloud-first hybrid, model-independent executive system; full design record and migrated P9.3 implementation source snapshot, with CI evidence and remaining archival/production gates.
  - Status: deployed prototype in active development (free-tier Render/Cloudflare/Neon), not production-ready. Current state: `A30_AI_Executive/AI_STATE.md` (latest update block dated 2026-12-05).

When adding projects, keep their context in a dedicated folder with overview, current status, decisions, resources, and next steps.

## Project maintenance

- Keep each project's working context in its own folder.
- Update the existing project record as progress is made.
- Record durable cross-project decisions in `../06_Decisions/` when appropriate.
- Move inactive projects to `../07_Archive/` only when the user confirms or clearly requests archiving.

_Last verified: 2026-12-05_

## Review notes (2026-12-05)

- Workspace reorganization pass (branch `reorg/2026-12-05-workspace-navigation`): the A30 register entry's state pointer now cites AI_STATE.md's latest update block (2026-12-05) instead of the 2026-12-02 sweep. Project register re-checked against the live tree: two projects (A30 AI Executive, Image to PDF), both entries still accurate.
