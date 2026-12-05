# Engine 13 — Digital Identity & Reputation: gap

Status date: 2026-12-05. Checked against the code on current main at
`a1c24ce079111cbe47aaf7873e7ae4a6cbf2652c`, in
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/`. Task base was
`9f75c92`; main has since advanced, and every claim below was re-checked
at the HEAD named above.

Status: **None** — no code module exists for the engine as named, per
`docs/status/ENGINES_STATUS.md` (row 13, checked at `a0ebc176` and
re-checked here at `a1c24ce`). A fuller gap analysis already exists at
`docs/status/ENGINE_13_IDENTITY_GAP.md` (batch 10, task 352, base
`39aaf91`); this page re-verifies its gaps against current main and lists
only what can be pointed to in the code or the status doc. No plan and no
estimates are given here.

## As designed

`01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md`, section 3, row 13:

> **13 Digital Identity & Reputation** — Persistent A30 identity, approved
> profiles/accounts, disclosure, ownership, reputation signals, and
> continuity across devices/models.

## What the code has today

Only auth plumbing. Nothing below is an identity or reputation engine;
each item is named so the gap can be checked against it.

- `apps/api/app/services/google_signin.py` — Google sign-in: state
  tokens, code exchange, identity verification. It requests only the
  basic scopes `openid email profile` (`SCOPES = "openid email profile"`).
  It proves who signed in; it does not create an A30 identity profile.
- `apps/api/app/sessions_api.py` — sessions only: `list_active_sessions`,
  `revoke_family`, `revoke_all_for_user`. Sessions are grouped per device
  family; no cross-device identity record joins them.
- `apps/api/app/tiers.py` — access tiers `chat_user`, `subscriber`,
  `super_admin` (`TIER_RANK`); `set_access_tier` grants or revokes a tier.
  A tier is a permission level, not an identity.
- `apps/api/app/roles.py` — `set_membership_role` assigns a membership
  role. A role is a permission level, not an identity.
- `apps/web/src/subscriber/SubscriberProfileSettings.tsx` — the subscriber
  profile screen. It displays the signed-in account from the `/me`
  response (`email`, `display_name`, `mfa_enabled`, memberships). It does
  not create or edit an A30 identity profile, and there is no
  approved-profiles list.
- `00_System/Identity.md` (repo root) — a static document of confirmed
  facts about the owner (name Ali, Syrian Arabic, Galaxy A30,
  free-tier-only constraint). It is documentation, not code: nothing in
  the AI-Platform code reads it or acts on it.
- `docs/handover/ACCOUNTS_MAP.md` — a static list of the services the
  project uses (Render, Neon, Gemini), names only. Nothing in code reads
  it, and there is no approval workflow for adding an account to it.

## Gaps

Each gap is a designed capability with no supporting code. "No path"
means the word does not appear in any file path in the repo tree at
`a1c24ce` (GitHub API tree listing, `truncated: false`).

| Designed capability | What is missing | Evidence |
|---|---|---|
| Persistent A30 identity | No identity-profile module, table, or route | `identity` matches no code path under `Implementation/AI-Platform/` — only the existing gap page `docs/status/ENGINE_13_IDENTITY_GAP.md`; only auth plumbing listed above |
| Approved profiles | No profile list, no approval step | The profile screen displays the signed-in account only (`SubscriberProfileSettings.tsx`); no approved-profiles list exists |
| Approved accounts | No approval workflow, no code-readable list | `ACCOUNTS_MAP.md` is a static doc; no code reads it |
| Disclosure | Nothing states, stores, or sends an A30 identity disclosure | No `disclosure` path anywhere in the repo tree |
| Ownership | No ownership module, flag, or record | No `ownership` module; the only `ownership` path match is a notifications test (`tests/unit/test_notifications_ownership_and_listing_b6.py`) |
| Reputation signals | No scoring, history, or signal store | No `reputation` path anywhere in the repo tree |
| Continuity across devices/models | No module carries one persistent identity across devices or models | Sessions are per device family (`sessions_api.py`); no joining identity record found. Checked by tree search only; no runtime probe was run |

## What this page does not claim

- The tree searches above are file-path searches, not content searches:
  they prove no module is named for the capability, not that no line of
  code anywhere mentions the word.
- Nothing here was live-probed against a running instance; the claims rest
  on the tree listing and the fetched files at `a1c24ce`.
- The memory engine (engine 06) stores user context and sessions exist
  per device family, but neither was found to provide the persistent A30
  identity this engine requires, so neither closes any gap above.
