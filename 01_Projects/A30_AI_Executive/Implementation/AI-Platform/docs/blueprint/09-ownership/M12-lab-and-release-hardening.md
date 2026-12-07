# Ownership: M12 lab and release hardening

Base `origin/main` `94e6466`. Built only from the "Files it owns", "Files it must not touch" and "Data it owns" headings of the section file [M12 HANDOFF](../04-sections/M12-lab-and-release-hardening/HANDOFF.md). If the section file changes, this page is stale: the section file wins. Nothing was run. Line numbers are not used because they drift.

Source of the milestone: [POST_V1_PLAN.md](../../POST_V1_PLAN.md), section "M12" (6 to 10 days): a non-production environment — a Neon branch plus a staging Render service on free tiers — for experiments, with promotion only through test evidence and approval; then an OWASP ZAP baseline scan and a locust load test against staging, not production. Lab rules: `01_Projects/A30_AI_Executive/AGENTS_AND_SKILLS.md` sections 8 and 10.

## 1. What M12 owns

| File or directory | Status at this base | Note |
|---|---|---|
| `docs/LOAD_AND_ZAP.md` | exists | Update status and run results as they happen (HANDOFF §6). |
| `tests/load/` | exists | `locustfile.py` and `target_guard.py` (`assert_safe_target`, `PRODUCTION_HOSTS`) are named in the HANDOFF; `locustfile_authed.py` also exists at this base inside the same directory (see Review notes). |
| `.github/workflows/a30-zap-baseline.yml` | exists — at the **repo root**, not under `AI-Platform/` | The HANDOFF lists this path; it is repo-root-relative. The workflow is manual (`workflow_dispatch`), passive scan, `-I` flag, artifact `zap-baseline-report`, per `docs/LOAD_AND_ZAP.md`. It has never run. |
| `docs/STAGING_LAB.md` | **does not exist at this base** | New file M12 creates, describing the staging setup and promotion checklist (test evidence, security review, approval, staged rollout, monitoring, rollback). |
| staging entry in `render.yaml` | `render.yaml` exists; no staging entry at this base | Only after the lead approves (HANDOFF §6, §10). The production entry is `a30-ai-platform-api`, `plan: free`, `healthCheckPath: /api/v1/readyz`, `autoDeployTrigger: checksPass`. |

## 2. Data it owns

None at the start. Staging uses its own Neon branch, so no production table is shared, and the branch holds synthetic data only (HANDOFF §4). If promotion evidence needs a table, it must follow `docs/blueprint/03-contracts/data-models.md` (Alembic file, SQLite mirror, RLS, probe, number assigned by the lead) — and a migration needs a lead-assigned number (see §3).

## 3. Files it must not touch

- The production service entry in `render.yaml` and any production deploy setting (`a30-ai-platform-api`; see §1).
- `PRODUCTION_HOSTS` in `tests/load/target_guard.py` may only grow, never shrink. Verified at this base: `PRODUCTION_HOSTS` is defined in `tests/load/target_guard.py` and `assert_safe_target` raises for a production host (HANDOFF §3, §7).
- Migrations (`migrations/versions/`) unless the lead assigns a number.
- `apps/api/app/` auth, tenancy and RLS code — at this base that includes `auth_api.py`, `security.py`, `deps.py`, `envelope.py`.
- Other milestones' HANDOFF files and sections owned by M6, M7, M10 (skill foundry lifecycle, agent registry, security roles).

## 4. Shared files: nobody owns them, the lead reviews

M12's first cut needs no new public HTTP route (HANDOFF §3) and no web UI, so it should not need any of these files at all. If a later M12 step does need one, the change goes as a **separate small patch** — one shared file per patch, nothing else bundled in — and the lead reviews it before it lands. All four were verified to exist at this base.

| Shared file | Verified path at this base | How M12 delivers a change to it |
|---|---|---|
| `main.py` | `apps/api/app/main.py` | Only a one-line route registration, and only if a promotion-record route is later wanted — which the HANDOFF says is a new route under the contracts and needs the lead's approval first. Separate small patch. |
| `translations.ts` | `apps/web/src/i18n/translations.ts` | Any staging/lab UI copy goes here as its own small patch, with the strings the lead approved. No M12 UI strings exist in the first cut. |
| `openapi.yaml` | `openapi.yaml` (AI-Platform root) | M12 adds no routes in the first cut, so no openapi change. If a route is added later, its openapi update is its own small patch. Note the open gap in [09-ownership-m07-m12.md](../09-ownership-m07-m12.md): M07 and M08 also cannot update `openapi.yaml`, so route-owning updates still need a lead decision on who owns them. |
| `global.css` | `apps/web/src/styles/global.css` | Any lab UI styling goes here as its own small patch. No M12 styling exists in the first cut. |

## 5. Env names (names only)

Reuse existing names: `APP_ENV` (value `staging`), `DATABASE_URL`, `CORS_ALLOWED_ORIGINS`, `COOKIE_SECURE`, `A30_WORKER_DISABLED`. The staging service sets different values from production for all secrets; values are never committed. Any new name needs a row in `docs/ENV_VARS_REFERENCE.md` plus, for deploy-level ones, a `render.yaml` key, or `scripts/check_env_drift.py --strict` fails (HANDOFF §5).

## 6. Boundaries with other milestones

1. `render.yaml`: M12 may add a staging entry (lead-approved) but must not touch the production entry. Same file, different entries — the staging patch changes only the new entry.
2. `openapi.yaml`: nobody in M07–M12 owns its updates (gap 1 in [09-ownership-m07-m12.md](../09-ownership-m07-m12.md)). M12 does not claim it; a lead decision is still open.
3. `tests/load/target_guard.py`: M12 owns the directory and the guard, but `PRODUCTION_HOSTS` may only grow — that is a one-way rule, not a free edit.
4. M06, M07, M10 sections are forbidden to M12, and M12's lab files are not theirs to change.

## 7. Rule when a file is not on this page

If a builder needs a file that no section lists, they stop and ask the lead through the parent. They do not edit it and note it afterwards.

## Review notes (2026-12-07)

- The same M12 ownership is already covered in substance in [09-ownership-m07-m12.md](../09-ownership-m07-m12.md) (the "M12 Lab and release hardening" section and gap 5 on migrations). This per-milestone page is consistent with it; the section HANDOFF stays the source.
- Slug spelling: this page, `04-sections/M12-lab-and-release-hardening/` and `07-acceptance-tests/M12-lab-and-release-hardening.md` all spell the slug `lab-and-release-hardening`. The existing stubs file `08-stubs/M12-lab-and-hardening.md` spells it `lab-and-hardening` (missing "release-"). That is a naming difference only; the stubs file still points at the same M12 HANDOFF.
- ZAP workflow path: the HANDOFF's `.github/workflows/a30-zap-baseline.yml` is repo-root-relative. Verified at this base via the repo tree: it exists at the repo root (`.github/workflows/a30-zap-baseline.yml`), outside the `AI-Platform/` subtree.
- `docs/STAGING_LAB.md` does not exist at this base (checked against the repo tree at `94e6466`); it is a new file M12 creates, not an existing file to edit.
- `tests/load/locustfile_authed.py` exists at this base but is not named in the HANDOFF, which names only "locustfile and guard" under `tests/load/`. It sits inside the owned `tests/load/` directory, so it is covered by the directory ownership; confirm with the lead if it should be named explicitly.
- `PRODUCTION_HOSTS` and `assert_safe_target` were verified by reading `tests/load/target_guard.py` at this base (`PRODUCTION_HOSTS` defined, `assert_safe_target` raises for a production host).
- `render.yaml` production entry verified by reading the file at this base: service `a30-ai-platform-api`, `plan: free`, `healthCheckPath: /api/v1/readyz`, `autoDeployTrigger: checksPass`.

## Not verified

- Paths were checked against the repo tree at `94e6466` (GitHub API, recursive tree) plus targeted raw reads; every existing code path named above was confirmed present at that base. Paths marked "new" do not exist yet by design.
- Whether the HANDOFF's "must not touch" list conflicts with its own "build" list beyond the `openapi.yaml` gap was not checked line by line.
- No staging service exists, so no run against a staging URL is possible yet (per the HANDOFF and the stubs file). Nothing was run in a browser or against a live service.
