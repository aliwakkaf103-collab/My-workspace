# Ownership: M06 Skill Foundry

Base `94e6466` (2026-12-07). Source: [HANDOFF](../04-sections/M06-skill-foundry/HANDOFF.md) — its "Files it owns", "Files it must not touch" and "Data it owns" headings are the source; the HANDOFF stays the source and wins if this page disagrees. Milestone text: `docs/POST_V1_PLAN.md`, section "M6 — Skill Foundry" (effort 8–13 days). Every path below was checked against the repo tree at base `94e6466`; paths marked "proposed" do not exist at that base by design. All paths are relative to `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`. Nothing was run; tests are listed, not run.

Outcome (from `docs/POST_V1_PLAN.md`, M6): from a chat, A30 drafts a skill, scans it, runs it in the sandbox, shows evidence, and activates it only after the owner approves; signed versions with rollback. It builds on the existing foundry API and `skill_runner`.

## Tables owned

- `skills`, `skill_versions`, `skill_runs` (existing). `skill_versions` is created by `migrations/versions/0025_skill_versions.py` (`upgrade`, `CREATE TABLE skill_versions`, grant `SELECT, INSERT`, `ENABLE`/`FORCE` RLS with the `tenant_isolation` policy). `skill_runs` and the `skills.approval_status` check (`draft, testing, tested, review, approved, published, disabled, rejected, deprecated`) come from `migrations/versions/0006_p7_skills_sandbox_oauth.py` (`upgrade`).
- Proposed, additive only: columns on `skill_versions` for the manifest hash and signature, and a `skill_evidence` table `(id, tenant_id, skill_id, version_no NULL, report JSONB, created_by, created_at)` with `ENABLE`/`FORCE` RLS and the `tenant_isolation` policy. Part of this has already landed — see "Review notes (2026-12-07)": migration `0047_skill_version_signing.py` (`upgrade`) adds `manifest_hash`, `signature`, `key_id` to `skill_versions`; there is no `signed_at` column and no `skill_evidence` table at this base.
- Reads, does not own: `users`, `tenants`, `conversations`, `messages` — read only for from-conversation (`apps/api/app/skill_foundry_api.py`, `skill_from_conversation`).

## Owns

Existing, edit allowed within this milestone:

- `apps/api/app/skill_versions.py` — `register`, `snapshot_skill`, `validate_manifest`, `guided_draft`, `dry_run`, `history`, `diff`, `rollback`.
- `apps/api/app/skill_foundry_api.py` — `skill_from_conversation`, `quota_state`, `skill_quota_guard`, `register`.
- `apps/worker/worker/skill_foundry.py` — `draft_skill`, `dry_run_plan`, `diff_manifests`, `coded_errors`.
- `apps/api/app/skills_api.py` — the skill lifecycle handlers live here at this base, not in `main.py`: `_list_skills`, `_create_skill`, `_activate_skill`, `_get_skill`, `_update_skill`, `_delete_skill`, `_list_skill_versions`, `_test_skill`, `_publish_skill`, `_execute_skill`, `_list_skill_runs`, wired by `register_skills` (called from `apps/api/app/main.py`, line 420). The HANDOFF's "main.py, route lines ~4446-5300" is stale: `main.py` is 444 lines at this base.
- Already landed since the HANDOFF was written (owned, existing at this base): `apps/api/app/skill_signing.py` — `canonical_hash`, `sign_hash`, `verify_version` (Ed25519; private key only from the `A30_SKILL_SIGNING_KEY` env var, `_private_key`); `apps/api/app/skill_scan.py` — `scan_manifest_for_secrets` (secret-pattern scan over manifest and description; the HANDOFF proposed this file under `apps/worker/worker/`, it landed under `apps/api/app/` instead); migration `migrations/versions/0047_skill_version_signing.py` (`upgrade`); `docs/SKILL_SIGNING_M6.md`; tests `tests/unit/test_skill_scan_m6.py`, `tests/unit/test_skill_signing_m6.py`.

Proposed, still to be created (do not exist at this base):

- `apps/api/app/skill_evidence.py` (the evidence endpoint; at this base the evidence is only an inline `report["evidence"]` dict built inside `skills_api.py`, `_test_skill`, and there is no `GET /api/v1/skills/{id}/evidence` route).
- `apps/worker/worker/skill_scan.py` (the worker-side scan path as proposed in the HANDOFF; the scan that exists today is the API-side secret-pattern scan above).
- One migration, next number after the head on the builder's base, assigned by the lead — never two migrations with the same number.
- Tests `tests/unit/test_skill_scan.py`, `tests/unit/test_skill_signing.py`, `tests/unit/test_skill_evidence.py` (these un-suffixed names do not exist; the `_m6`-suffixed test files above do).
- `docs/SKILL_FOUNDRY_M6.md` (does not exist at this base).

Existing tests that guard this milestone (read, not run): `tests/unit/test_skill_from_conversation.py`, `tests/unit/test_skill_patch_resets_approval.py`, `tests/unit/test_skill_lifecycle_gates_b6.py`, `tests/unit/test_skill_versions_ops.py`, `tests/unit/test_skill_scan_m6.py`, `tests/unit/test_skill_signing_m6.py`.

## Narrow edits only

- `apps/worker/worker/skill_sandbox.py` — only the `SkillSandboxRunner.run_static_security_checks` return value, additive keys only (`run_static_security_checks` calls `validate_skill_manifest` and `detect_isolation_backend`). The isolation functions in the same file are forbidden — see "Must not touch".
- The three handlers in `apps/api/app/skills_api.py` — `_test_skill`, `_publish_skill`, `_execute_skill` — add calls into the new modules only. The HANDOFF names these handlers as living in `main.py`; at this base they live in `skills_api.py`, so the narrow edit moves with them. `main.py` itself is a shared file (see below): only a registration line the lead asks for.

## Must not touch

- `apps/skill_runner/main.py` auth logic (`POST /execute`, `GET /health`, shared-secret header `X-Runner-Token`).
- The isolation functions in `apps/worker/worker/skill_sandbox.py`: `detect_isolation_backend`, `build_gvisor_command`, and the egress checks. (Same file as a narrow edit above — different functions, different rule.)
- `packages/providers/providers/tool_gateway.py` (tool registration; M05 is the only writer in this group).
- `packages/policies/policies/__init__.py` (permission sets belong to the lead).
- Migrations `0001` to `0050` — every migration that exists at this base. The HANDOFF says `0001` to `0039` and the combined README says the head is `0039_perf_indexes`; both are stale at this base, where the head is `0050_opportunity_sheets`. Never edit an existing migration; a new one takes the next number from the lead.
- `apps/api/app/deps.py`, `apps/api/app/envelope.py` (permission check `require_perm`, envelope `ok_response`).
- `apps/web/` and `apps/android/` — UI is separate. The foundry screens already exist (`apps/web/src/screens/SkillFoundryPanel.tsx`, `apps/web/src/screens/SkillRunHistory.tsx`); M06 does not edit them.
- CI workflows (`.github/workflows/`, 16 files at this base; adding scanner jobs is the lead's).
- `openapi.yaml`, `render.yaml` (shared files — see below).
- `docs/blueprint/` outside `04-sections/M06-skill-foundry/` (this ownership page and that section folder are the exceptions).

## Shared files: nobody owns them, the lead reviews

These four files are shared across milestones. M06 does not own any of them. If M06 work needs a change in one, the builder delivers it as a separate small patch — one file per patch, never bundled with owned-file changes, never smuggled inside a bigger patch — and the lead reviews it before it lands. All four exist at base `94e6466`.

- `apps/api/app/main.py` — 444 lines at this base; it only wires the skill routes via `register_skills(app)` (line 420, imported from `app.skills_api`). M06's narrow edit is the three handlers in `skills_api.py`, not `main.py`. A `main.py` change from M06 is at most one registration line, and only one the lead asked for. Patch form: one patch, the registration line only, with the reason in the cover note.
- `apps/web/src/i18n/translations.ts` — holds UI strings, including skill strings (35 "skill" matches at this base). M06 must not touch it. New user-facing strings for evidence, scan results, signing or approval go through the owner string review process (`docs/AR_EN_PARITY.md`, `docs/OWNER_STRING_REVIEW_LIST_AR.md`); the builder does not invent final Arabic wording. Patch form: if the lead approves strings, one patch touching only the strings for this milestone, with the review reference in the cover note — never mixed with API changes.
- `openapi.yaml` (AI-Platform root) — documents the skill routes (`/api/v1/skills`, `/api/v1/skills/draft`, `/api/v1/skills/from-conversation`, `/api/v1/skills/validate`, `/api/v1/skills/{skill_id}` and more). M06 is barred from it, and the new `GET /api/v1/skills/{id}/evidence` route has no owner for its spec entry yet — that is a lead decision (same gap as M07/M08 in [09-ownership-m07-m12.md](../09-ownership-m07-m12.md)). Patch form: the lead (or whoever the lead names) sends the spec update as its own patch after the route lands; M06 notes the missing entry in its cover note instead of editing the file.
- `apps/web/src/styles/global.css` — M06 has no UI work, so no `global.css` change is expected from this milestone at all. If a foundry screen ever needs a style, that is web work owned elsewhere; the builder requests it from the lead and does not touch the file. Patch form: none from M06; any future style patch is a separate web-owned patch.

## Overlaps that need a decision before two builders start

1. `skill_sandbox.py`: M06 may add keys to one return value (`SkillSandboxRunner.run_static_security_checks`); the isolation functions stay with the lead. Same file, different functions — the patch changes only the return-value block.
2. `skills_api.py` vs `main.py`: the lifecycle handlers moved out of `main.py` into `skills_api.py` since the HANDOFF was written. A builder working from the HANDOFF alone would edit the wrong file; the narrow edit follows the handlers to `skills_api.py`.
3. `openapi.yaml`: M06 adds a route (`GET .../evidence`) but may not update the spec, and the web UI is also out of bounds. Someone must own the spec entry and the approval UI — needs a lead decision before the route is built.
4. `tool_gateway.py`: M05 may edit `_register_defaults`; M06 must not touch it. M06's sandbox work goes through the gateway as it is.
5. Migration numbers: M05 and M06 each propose a migration. The lead assigns numbers; the head at this base is `0050`.

## Rule when a file is not on this page

If a builder needs a file that no section lists, they stop and ask the lead through the parent. They do not edit it and note it afterwards.

## Env names (names only)

Existing: `SKILL_EXEC_ADAPTER`, `SKILL_EXEC_ACK_WEAKER_ISOLATION`, `SKILL_RUNNER_TOKEN`, `SKILL_DAILY_RUN_LIMIT`, `APP_ENV` (`skill_sandbox.py`, `apps/skill_runner/main.py`, `skill_foundry_api.py`). Proposed: `A30_SKILL_SIGNING_KEY` (private key material, secret, never in repo or logs — read by `skill_signing.py`, `_private_key`), `A30_SKILL_SIGNING_KEY_ID`, `A30_SKILL_REQUIRE_SIGNATURE`, `A30_SKILL_SCANNERS`. Register new names in [env-names](../../03-contracts/env-names.md). No values in this page.

## Review notes (2026-12-07)

- The same ownership is already covered in substance in [README.md](README.md) (combined ownership coverage for M01–M06, base `2b65507a`): its M06 row lists the same owned files, the same narrow edits (`run_static_security_checks`, the three handlers in `main.py`) and the same data tables. This per-milestone page is consistent with it and adds the shared-file delivery rules, the file-by-file verification at base `94e6466`, and the staleness notes below. The section HANDOFF stays the source; where the README and this page differ on a path, this page's tree-checked path wins.
- The HANDOFF was written against commit `b59ecd2394263b92c10b8473dd44b444c7ed998d`; the README against `2b65507a`. Both are stale against base `94e6466` in the same four ways, all verified above: (a) signing and scanning have partly landed — `skill_signing.py`, `skill_scan.py` (under `apps/api/app/`, not `apps/worker/worker/`), migration `0047_skill_version_signing.py`, `docs/SKILL_SIGNING_M6.md`, tests `test_skill_scan_m6.py` and `test_skill_signing_m6.py` exist; (b) migration `0047` adds `manifest_hash`, `signature`, `key_id` — not the HANDOFF's proposed `manifest_sha256`, `signature_key_id`, `signed_at`, and there is still no `signed_at` column and no `skill_evidence` table; (c) the migration head is `0050_opportunity_sheets`, not `0039_perf_indexes`, so the "must not touch 0001–0039" range is now 0001–0050; (d) the skill lifecycle handlers moved from `main.py` (444 lines at this base) to `skills_api.py` (`register_skills`, `_test_skill`, `_publish_skill`, `_execute_skill`).
- Still open at this base: the evidence module and route (`skill_evidence.py`, `GET /api/v1/skills/{id}/evidence`), the worker-side scan file, `docs/SKILL_FOUNDRY_M6.md`, and the un-suffixed test names. The scan design question in the HANDOFF stands: a skill is a manifest of gateway tool steps, so bandit and semgrep have nothing to scan unless code artifacts are added; the honest default is `applicable: false`, and the scan that exists records secret-pattern findings only.
- Shared contracts live in the sibling Front 2 documents. This page links to them by name and does not redefine them: [api-envelope-and-auth](../../03-contracts/api-envelope-and-auth.md), [tenancy-and-roles](../../03-contracts/tenancy-and-roles.md), [data-models](../../03-contracts/data-models.md), [events-and-queue](../../03-contracts/events-and-queue.md), [env-names](../../03-contracts/env-names.md), [error-codes](../../03-contracts/error-codes.md). If a contract file disagrees with the code cited here, the code wins and the disagreement goes in the cover note.

## Not verified

- Whether the `main.py` line-420 `register_skills` wiring or the `skills_api.py` handlers changed after base `94e6466`; re-check against current main before building.
- Whether the evidence route or `skill_evidence.py` landed after this base; the "still open" list above is true only at `94e6466`.
- The overlap notes in "Overlaps" come from reading the headings and the tree, not from comparing diffs.
