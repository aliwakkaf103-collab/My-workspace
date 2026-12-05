# Engine 13 — Digital Identity & Reputation: gap page

Status date: 2026-12-05. Checked against the code at base commit 39aaf91,
in `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`. The design
below is section 3, row 13, of
`01_Projects/A30_AI_Executive/MASTER_ARCHITECTURE.md` (dated 2026-11-29).
Status word follows `MASTER_PLAN_FULL_VERSION.md` section 9: engine 13 is
**not built** — it is one of the 5 engines with no code (10, 13, 21, 23, 24),
per `docs/status/ENGINES_STATUS.md`.

## As designed

`MASTER_ARCHITECTURE.md` section 3, row 13, gives engine 13 one line:

> **13 Digital Identity & Reputation** — Persistent A30 identity, approved
> profiles/accounts, disclosure, ownership, reputation signals, and
> continuity across devices/models.

The rest of the design touches identity only in fragments, never as an
engine of its own:

- Section 1, principle 1: "One persistent executive identity and one
  authoritative policy plane."
- Section 2: the top-level diagram has an "API Gateway + Identity" box.
  The diagram lists 13 boxes, not all 25 engines; engine 13 has no box of
  its own.
- Section 6: each device "exposes a signed capability profile" and the
  Execution Router dispatches only tasks compatible with that profile.
  That is a device capability declaration, not an identity profile.
- Section 8: the deployment baseline lists "identity integration" as part
  of the core application, with no module named.

There is no design detail anywhere in the file for what a persistent
identity record contains, who approves a profile or an account, what a
disclosure says, what "ownership" means in code, what a reputation signal
is, or how continuity across devices and models is stored. Those are open
decisions, listed below.

## Code today

Verified against the repo tree at 39aaf91 (GitHub API tree listing) and by
fetching the named files (all HTTP 200). "No code" means no dedicated
module for the engine as named.

- **No `reputation` path exists.** Tree search for `reputation` returns
  nothing. There is no module, table, or route for reputation signals.
- **No `disclosure` path exists.** Tree search for `disclosure` returns
  nothing. Nothing in code states, stores, or sends an A30 identity
  disclosure.
- **No identity-profile module exists.** Tree search for `identity`
  matches one file only: `00_System/Identity.md` at the repo root, which
  is a static document of confirmed facts about the owner (name Ali,
  Syrian Arabic, Galaxy A30, free-tier-only constraint), last verified
  2026-12-02. It is documentation, not an engine: nothing in code reads
  it or acts on it.
- **What does exist is auth plumbing only:**
  - `apps/api/app/services/google_signin.py` — Google sign-in: state
    tokens, code exchange, identity verification. Only the basic scopes
    `openid email profile` are requested. It proves who signed in; it
    does not create an A30 identity profile.
  - `apps/api/app/sessions_api.py` — list active sessions
    (`list_active_sessions`), revoke a session family
    (`revoke_family`), log out everywhere (`revoke_all_for_user`).
    Sessions are grouped per device family; there is no cross-device
    identity record joining them.
  - `apps/api/app/tiers.py` — access tiers `chat_user`, `subscriber`,
    `super_admin` (`TIER_RANK`); `set_access_tier` grants or revokes a
    tier. A tier is a permission level, not an identity.
  - `apps/api/app/roles.py` — `set_membership_role` assigns a
    membership role. A role is a permission level, not an identity.
  - `apps/web/src/subscriber/SubscriberProfileSettings.tsx` — the
    subscriber profile screen. It shows the `/me` response (`email`,
    `display_name`, `mfa_enabled`, memberships) and switches UI
    language. It displays the signed-in account; it does not create or
    edit an A30 identity profile, and there is no approved-profiles list.
- **Approved accounts exist only as a static doc.**
  `docs/handover/ACCOUNTS_MAP.md` lists the services the project uses
  (Render, Neon, Gemini) with names only, no sign-in details. Nothing in
  code reads it, and there is no approval workflow for adding an account
  to it.
- **Continuity across devices/models: not verified as a behaviour.** The
  memory engine (engine 06) stores user context, and sessions exist per
  device family, but no module was found that carries one persistent A30
  identity across devices or models. This was checked by tree search
  only; no runtime probe was run.

## Gap, capability by capability

| Designed capability | State today | Evidence |
|---|---|---|
| Persistent A30 identity | Not built | No identity-profile module; only auth plumbing listed above |
| Approved profiles | Not built | `/me` screen displays the signed-in account only; no profile list or approval step |
| Approved accounts | Not built | `ACCOUNTS_MAP.md` is a static doc; no code reads it, no approval workflow |
| Disclosure | Not built | No `disclosure` path; nothing states or sends an A30 disclosure |
| Ownership | Not built | No `ownership` module; the only `ownership` match is a notifications test (`tests/unit/test_notifications_ownership_and_listing_b6.py`) |
| Reputation signals | Not built | No `reputation` path; no scoring, history, or signal store |
| Continuity across devices/models | Not built (not verified as a behaviour) | Sessions are per device family; no joining identity record found |

## Smallest first slice that could be built free

Free means: Postgres on the existing Neon free tier, no new service, no
paid API, no new dependency. One slice, in order, smallest first:

1. **One identity record for the owner.** A single `identity_profiles`
   table (owner id, display name, preferred name, language, disclosure
   text, created/updated timestamps), seeded from the existing `/me`
   data. Read-only `GET /me/identity` endpoint plus a read-only line on
   the existing subscriber profile screen. No editing UI yet, no new
   auth flow. This turns "persistent A30 identity" from a design phrase
   into one stored row.
2. **Approved-accounts list, owner-edited.** A small table holding the
   entries already in `ACCOUNTS_MAP.md` (service name, purpose, status),
   with add/remove restricted to the owner tier. No auto-discovery, no
   credential storage, no connection testing. This makes the static doc
   checkable in code.
3. **Disclosure text, used once.** The stored disclosure text from step 1
   is attached to one outbound surface (for example the footer of
   transactional mail, engine 12) so A30 identifies itself as AI. One
   surface only; wider use is a later slice.

Explicitly deferred from the first slice: reputation signals (no agreed
definition of a signal yet — see open questions), multi-profile support,
cross-model continuity, and any account-connection automation.

## Open questions (owner/lead decision)

- What counts as a reputation signal — owner ratings, task outcomes,
  external account standing, or something else? Nothing is agreed yet.
- Who approves a new profile or account — the owner only, or can the lead
  approve on the owner's behalf? The design says "approved" but never
  says by whom.
- What does "ownership" mean in code — a flag on the identity record, a
  tier, or a separate approval?
- Does the identity record carry over when the model provider changes,
  and what happens to it if the owner deletes their account (DELETE /me
  is not built; see `docs/status/ACCOUNT_DELETION_STATUS.md`)?
- Is one identity record enough, or does A30 need separate profiles per
  device or per role (owner vs subscriber)?

## Review notes (2026-12-05)

- Docs-only review (batch 10, task 352). No content above was rewritten;
  the findings below are the review result. Base commit 39aaf91.
- The target file did not exist at 39aaf91: a curl fetch of
  `docs/status/ENGINE_13_IDENTITY_GAP.md` at that commit returned
  HTTP 404, so this page is new.
- The engine-10 gap page (`docs/status/ENGINE_10_EVALUATION_GAP.md`,
  batch 10 task 351) does not exist at 39aaf91 either — it is a parallel
  batch-10 task, not yet merged — so this page follows the structure of
  `docs/status/ENGINES_STATUS.md` and the batch-5 review notes in
  `MASTER_ARCHITECTURE.md` instead of copying the engine-10 page.
- The "5 engines with no code (10, 13, 21, 23, 24)" claim is repeated
  from `MASTER_PLAN_FULL_VERSION.md` section 9 and
  `docs/status/ENGINES_STATUS.md`, and was re-checked here against the
  tree at 39aaf91 for engine 13 only: `reputation`, `disclosure`, and
  `identity` (code) searches return nothing except the static
  `00_System/Identity.md` doc. The other four engines were not
  re-checked in this task.
- No Arabic copy is used in this page, so no Arabic wording decision
  arose. Western digits throughout.
- Nothing in this page was live-probed: the claims rest on tree search
  and fetched files at 39aaf91, not on a running instance.
