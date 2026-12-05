# Engine 23 gap — Legal, Compliance & Platform Policy

- Status: **not built**
- Status date: 2026-12-05
- Checked against current main, HEAD `a1c24ce079111cbe47aaf7873e7ae4a6cbf2652c`
  (2026-12-05T10:56:01Z). Task base was `9f75c92`; main has since advanced.
- Repo paths are relative to
  `01_Projects/A30_AI_Executive/Implementation/AI-Platform/` unless stated
  otherwise.
- A fuller gap page for this engine already exists at
  `docs/status/ENGINE_23_LEGAL_GAP.md` (batch 10, base `39aaf91`). This page
  re-verifies its key facts against current main; where the two pages agree,
  the facts below were checked again, not copied on trust. Where they differ,
  this page is the record at HEAD `a1c24ce`.

## As designed

`01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md` section 3, row 23:

> | 23 | Legal, Compliance & Platform Policy | Platform terms, permissions,
> licensing, privacy obligations, disclosure, jurisdiction, and operational
> constraints |

`docs/status/ENGINES_STATUS.md` lists engine 23 as "None": "No legal/policy
engine code. Terms and privacy live only as static web pages; the only
`legal` match in code is a test for those pages." `MASTER_ARCHITECTURE.md`
review notes say the same: "no code as named."

## Code today

None. Verified against the full file tree at HEAD `a1c24ce` (1,579 files,
tree listing not truncated; 1,470 under `AI-Platform/`) and the sources
below. Tree searches are case-insensitive, file paths only.

- `legal` — 2 matches: `docs/status/ENGINE_23_LEGAL_GAP.md` (the batch-10
  gap page itself) and `tests/unit/test_web_legal_pages.py`. At base
  `39aaf91` there was 1 match; the new one is the gap page.
- `compliance` — 0 matches.
- `consent` — 0 matches.
- `jurisdiction` — 0 matches.
- `licens` — 0 matches.
- `disclosure` — 0 matches.
- `policy` — 8 matches, all belonging to other engines: device command
  policy (`apps/api/app/device_command_policy.py`,
  `migrations/versions/0024_device_command_policy.py`,
  `tests/unit/test_device_command_policy_op13_14.py`, engine 04), Android
  WebView policy (`apps/android/app/src/main/java/com/a30/executive/WebPolicy.kt`,
  `apps/android/app/src/test/java/com/a30/executive/WebPolicyTest.kt`), and
  password policy (`packages/policies/policies/password_policy.py`,
  `tests/security/test_password_policy_signup_s03.py`,
  `tests/unit/test_password_policy_i06.py`). None is a legal or compliance
  engine.
- `terms` — 1 match: `apps/web/public/terms.html`.
- `privacy` — 6 matches: `apps/web/public/privacy.html`,
  `docs/PRIVACY_NOTE_AR.md`, `docs/faq/FAQ_PRIVACY_AR.md`,
  `docs/status/ENGINE_18_PRIVACY_GAP.md`,
  `tests/security/test_android_webview_privacy_b7.py`,
  `tests/security/test_privacy_b7.py`.

What exists instead is static text and docs, not an engine:

- `apps/web/public/terms.html` — "شروط الاستخدام" (terms of use), Arabic RTL
  static page, last update 3 December 2026. Read at HEAD `a1c24ce`. It uses
  "law" only generically (unlawful purpose; liability limited "to the extent
  permitted by law"). It names no jurisdiction, no governing law, no license,
  and no disclosure duty.
- `apps/web/public/privacy.html` — "سياسة الخصوصية" (privacy policy),
  Arabic RTL static page, last update 5 December 2026. Read at HEAD
  `a1c24ce`. It names no jurisdiction, no governing law, no license, and no
  disclosure duty.
- `tests/unit/test_web_legal_pages.py` — read in full at HEAD `a1c24ce`
  (30 lines). It asserts only that the two static pages exist, are Arabic
  RTL, mention "المساعدة والدعم", contain no `gmail.com` / `Wakkaf` leak,
  and that the privacy page mentions `gmail.send`, `Gemini`, and the Google
  API Services User Data Policy link (`api-services-user-data-policy`). It
  tests static pages required by Google OAuth publishing. No engine code
  runs behind either page.
- Docs only, not enforcement: `docs/DATA_SAFETY.md`,
  `docs/DATA_SAFETY_AR.md`, `docs/PRIVACY_NOTE_AR.md`,
  `docs/faq/FAQ_PRIVACY_AR.md`. Existence verified in the tree at HEAD
  `a1c24ce`; contents not read for this page.

Nearest fragments in other engines (existence verified in the tree at HEAD
`a1c24ce`; behaviour described from `docs/status/ENGINES_STATUS.md`, not
from reading their code):

- Engine 05, Permission & Governance: `apps/api/app/roles.py`,
  `apps/api/app/tiers.py`, `apps/api/app/services/plan_gate.py` — access
  permission and approval gating, not legal permission or licensing.
- Engine 18, Privacy & Data Governance:
  `apps/api/app/services/memory_retention.py` — retention handling, not a
  register of privacy obligations.
- Engine 25, Human Control & Transparency: `apps/api/app/audit_export.py`
  — audit export, not legal disclosure.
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

## Review notes (2026-12-05)

- "No code" was verified by this page's author against the tree at HEAD
  `a1c24ce`, not only quoted: `legal` matches only the batch-10 gap page
  and `tests/unit/test_web_legal_pages.py`; `compliance`, `consent`,
  `jurisdiction`, `licens`, and `disclosure` match nothing. This agrees
  with `MASTER_ARCHITECTURE.md` ("no code as named") and with
  `docs/status/ENGINES_STATUS.md` ("None", checked at base `a0ebc176`).
- The `policy` matches were checked one by one and are other engines'
  policies (device commands, Android WebView, password rules); none is a
  legal engine.
- Both static pages were fetched at HEAD `a1c24ce` and read. Neither names
  a jurisdiction, a governing law, a license, or a disclosure duty.
  `terms.html` mentions the law only in generic clauses.
- `tests/unit/test_web_legal_pages.py` was read in full at HEAD `a1c24ce`;
  it tests static page content only.
- `docs/DATA_SAFETY.md`, `docs/DATA_SAFETY_AR.md`, `docs/PRIVACY_NOTE_AR.md`,
  and `docs/faq/FAQ_PRIVACY_AR.md` were verified to exist in the tree only;
  their contents were not read.
- No code was changed. No existing file was changed. No claim in an existing
  file was altered.

## Sources (all fetched at HEAD `a1c24ce` unless stated otherwise)

- `01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md` — section 3 row 23,
  "no code as named" bullet for engine 23.
- `docs/status/ENGINES_STATUS.md` — engine 23 row ("None"), counts
  (13 Code, 7 Partial, 5 None), status-date note.
- `docs/status/ENGINE_23_LEGAL_GAP.md` — batch-10 gap page for engine 23
  (base `39aaf91`); key facts re-verified at HEAD `a1c24ce` for this page.
- `tests/unit/test_web_legal_pages.py` — read in full (30 lines).
- `apps/web/public/terms.html`, `apps/web/public/privacy.html` — read.
- Full repo tree at HEAD `a1c24ce` via the GitHub API (1,579 files, not
  truncated) for the `legal` / `compliance` / `consent` / `jurisdiction` /
  `licens` / `disclosure` / `policy` / `terms` / `privacy` path searches.
- `01_Projects/A30_AI_Executive/MUSE_TASKS.md` — batch 12, task 472
  (branch `muse/p12-engine-23-gap`, this file).
