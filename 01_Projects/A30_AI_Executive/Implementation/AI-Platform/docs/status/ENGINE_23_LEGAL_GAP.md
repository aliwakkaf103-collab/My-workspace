# Engine 23 gap — Legal, Compliance & Platform Policy

- Status: **not built**
- Status date: 2026-12-05
- Base commit: `39aaf91`
- Repo paths are relative to `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`
  unless stated otherwise.
- `MASTER_PLAN_FULL_VERSION.md` section 9 lists engine 23 among the 5 engines
  with no code (10, 13, 21, 23, 24). `docs/status/ENGINES_STATUS.md` lists it
  as "None". This page is the per-engine gap page for engine 23.
- No engine-10 gap page exists at base `39aaf91`, so this page follows the
  structure of `docs/status/ENGINES_STATUS.md` and the "no code" bullets in
  `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md` instead.

## As designed

`MASTER_ARCHITECTURE.md` section 3, row 23:

> | 23 | Legal, Compliance & Platform Policy | Platform terms, permissions,
> licensing, privacy obligations, disclosure, jurisdiction, and operational
> constraints |

`MASTER_ARCHITECTURE.md` section 2 also groups engine 23 into the logical box
"Audit, Privacy, Legal and Human-Control Services". The boxes are logical
responsibilities; the document states they do not imply one microservice or
server per box.

`MASTER_PLAN_FULL_VERSION.md` section 9, scope note: building all 25 engines
as designed is a separate, longer program and is not promised inside the 4 to
6 week full-version window. The full engine 23 is therefore not a v1 promise;
the slice below is the smallest start, not the whole engine.

## Code today

None. Verified against the full file tree at base `39aaf91` (1,639 files,
tree listing not truncated) and against the sources below.

Tree searches at `39aaf91` (case-insensitive, file paths only):

- `legal` — 1 match: `tests/unit/test_web_legal_pages.py` only.
- `compliance` — 0 matches.
- `consent` — 0 matches.
- `jurisdiction` — 0 matches.
- `licens` — 0 matches.
- `disclosure` — 0 matches.
- `policy` — 8 matches, all belonging to other engines: device command policy
  (`apps/api/app/device_command_policy.py`, engine 04), Android WebView policy
  (`apps/android/app/src/main/java/com/a30/executive/WebPolicy.kt`), and
  password policy (`packages/policies/policies/password_policy.py`). None is
  a legal or compliance engine.

What exists instead is static text and docs, not an engine:

- `apps/web/public/terms.html` — "شروط الاستخدام" (terms of use), Arabic RTL
  static page, last update 3 December 2026. Served live: HTTP 200 at
  `https://ai-platform-0f4e.onrender.com/terms.html` on 2026-12-05.
- `apps/web/public/privacy.html` — "سياسة الخصوصية" (privacy policy), Arabic
  RTL static page, last update 5 December 2026. Served live: HTTP 200 at
  `https://ai-platform-0f4e.onrender.com/privacy.html` on 2026-12-05.
- Neither page names a jurisdiction, a governing law, a license, or a
  disclosure duty. Checked by reading both files at `39aaf91`.
- `tests/unit/test_web_legal_pages.py` — the only `legal` match in the tree.
  Read in full. It asserts only that the two static pages exist, are Arabic
  RTL, mention "المساعدة والدعم", contain no `gmail.com` / `Wakkaf` leak, and
  that the privacy page mentions `gmail.send`, `Gemini`, and the Google API
  Services User Data Policy link (`api-services-user-data-policy`). It tests
  static pages required by Google OAuth publishing. No engine code runs
  behind either page.
- Docs only, not enforcement: `docs/DATA_SAFETY.md`, `docs/DATA_SAFETY_AR.md`,
  `docs/PRIVACY_NOTE_AR.md`, `docs/faq/FAQ_PRIVACY_AR.md`. Existence verified
  in the tree at `39aaf91`; contents not read for this page.

Nearest fragments in other engines (existence verified in the tree at
`39aaf91`; behaviour described from `docs/status/ENGINES_STATUS.md`, not from
reading their code):

- Engine 05, Permission & Governance: `apps/api/app/roles.py`,
  `apps/api/app/tiers.py`, `apps/api/app/services/plan_gate.py` — access
  permission and approval gating, not legal permission or licensing.
- Engine 18, Privacy & Data Governance: `apps/api/app/services/memory_retention.py`
  — retention handling, not a register of privacy obligations.
- Engine 25, Human Control & Transparency: `apps/api/app/audit_export.py` —
  audit export, not legal disclosure.
- Engine 04, Execution: `apps/api/app/device_command_policy.py` — an
  allowlist of device command kinds, not platform or legal constraints.

## Gap

| Designed capability | State today | Gap |
|---|---|---|
| Platform terms | Static Arabic page only (`terms.html`); no versioned record, no acceptance tracking | Missing |
| Permissions | Engine 05 covers access permission and approval gating | Engine 23 share missing (legal permission / licensing is not access control) |
| Licensing | Nothing; no `licens` match in the tree | Missing |
| Privacy obligations | Engine 18 covers retention handling; docs state the policy | No obligations register, no purpose-limitation enforcement; engine 23 share missing |
| Disclosure | Nothing; no `disclosure` match in the tree | Missing |
| Jurisdiction | Nothing; no `jurisdiction` match; neither static page names one | Missing |
| Operational constraints | Engine 04 allowlist constrains device commands; engine 05 gates plans | No platform-level legal/operational constraint check; engine 23 share missing |

## Smallest first slice that could be built free

Proposal only — nothing here is built. Free means no new paid service: it
reuses the existing API and database on the free tier.

1. One versioned policy record in the repo (a single data file): active terms
   version and date, active privacy version and date, jurisdiction, data-use
   purposes, and owner contact. One source of truth that the static pages and
   the API both read, so the pages and the code can no longer disagree.
2. One read endpoint on the existing API that returns the active policy
   record, so the web app and the audit trail can cite the version in force.
3. Stamp the active policy version on audit records (`audit_export.py`
   already exists under engine 25), so any later question can show which
   terms applied at the time.

This slice does not build licensing, disclosure, or jurisdiction enforcement.
Those stay open until the questions below are decided.

## Open questions (owner / lead decision)

- Which jurisdiction and governing law apply? Neither static page names one.
- Which privacy law's obligations apply, and does the Google limited-use
  disclosure already in `privacy.html` cover all data use?
- Where does engine 23 end and engines 05, 18, and 25 begin? Approval gating,
  retention, and audit export already exist; the lead should decide the
  boundary before anything is built twice.
- Is the full engine in scope for v1? Per `MASTER_PLAN_FULL_VERSION.md`
  section 9 it is a separate, longer program, not a 4 to 6 week promise.

## Review notes (2026-12-05)

- "No code" was verified by this page's author against the tree at
  `39aaf91`, not only quoted: `legal` matches only
  `tests/unit/test_web_legal_pages.py`; `compliance`, `consent`,
  `jurisdiction`, `licens`, and `disclosure` match nothing. This agrees with
  `MASTER_ARCHITECTURE.md` ("no code as named") and with
  `docs/status/ENGINES_STATUS.md` ("None", checked at base `a0ebc176`).
- The `policy` matches were checked one by one and are other engines'
  policies (device commands, Android WebView, password rules); none is a
  legal engine.
- Both static pages were fetched at `39aaf91` and read, and both returned
  HTTP 200 from the live web deployment on 2026-12-05.
- `tests/unit/test_web_legal_pages.py` was read in full at `39aaf91`; it
  tests static page content only.
- `docs/DATA_SAFETY.md`, `docs/DATA_SAFETY_AR.md`, `docs/PRIVACY_NOTE_AR.md`,
  and `docs/faq/FAQ_PRIVACY_AR.md` were verified to exist in the tree only;
  their contents were not read. The batch-3 task-14 rework reported
  `DATA_SAFETY.md` (English) as stale on the credential sweep; that claim was
  not re-checked for this page.
- No engine-10 gap page exists at base `39aaf91` (no `ENGINE_10` or `GAP`
  page under `docs/status/`), so the structure follows
  `docs/status/ENGINES_STATUS.md` instead.
- No code was changed. No existing file was changed. No claim in an existing
  file was altered.

## Sources (all fetched at base `39aaf91` unless stated otherwise)

- `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md` — section 3 row 23,
  section 2 services box, "no code as named" bullet for engine 23.
- `01_Projects/A30_AI_Executive/MASTER_PLAN_FULL_VERSION.md` — section 9
  (5 engines with no code; gap pages for batch 10 tasks 351-362; scope note).
- `docs/status/ENGINES_STATUS.md` — engine 23 row ("None"), counts
  (13 Code, 7 Partial, 5 None), status-date note.
- `tests/unit/test_web_legal_pages.py` — read in full.
- `apps/web/public/terms.html`, `apps/web/public/privacy.html` — read; live
  HTTP 200 check 2026-12-05.
- Full repo tree at `39aaf91` via the GitHub API (1,639 files, not truncated)
  for the `legal` / `compliance` / `consent` / `jurisdiction` / `licens` /
  `disclosure` / `policy` / `terms` / `privacy` / `audit` path searches.
