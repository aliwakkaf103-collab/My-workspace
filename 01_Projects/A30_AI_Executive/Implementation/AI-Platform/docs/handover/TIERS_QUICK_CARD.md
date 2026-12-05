# Tiers quick card

> Account tiers and what each can do — read from the code at base `64bee44`.
> Sources: `apps/api/app/tiers.py` and `apps/api/app/roles.py` only.
> Anything this page could not read from those two files is marked **not verified**.

## The three tiers

`apps/api/app/tiers.py`, `TIER_RANK` (module-level constant):

| Tier | Rank | What it means in the code |
| --- | --- | --- |
| `chat_user` | 0 | The lowest tier. It is also the default: `tiers.py`, `set_access_tier`, treats a missing stored value as `"chat_user"`. |
| `subscriber` | 1 | Middle tier, one rank above `chat_user`. |
| `super_admin` | 2 | Highest tier. |

Rank order is the only ordering the file defines: `TIER_RANK = {"chat_user": 0, "subscriber": 1, "super_admin": 2}`.

## What each tier can do

**Not verified from these two files.** Neither `tiers.py` nor `roles.py` lists
which features, endpoints, or actions each tier may use. There is no capability
matrix, permission list, or per-tier feature gate in either file. Do not assume
that a higher rank unlocks a specific feature — that mapping, if it exists,
lives elsewhere (for example in route guards or a policy module) and was not
checked for this card.

What the files do say about tier changes:

- `tiers.py`, `set_access_tier` — the one place that changes `users.access_tier`
  (module docstring, ADR-0002, S16). It validates the new tier against the
  `AccessTier` enum (`ValueError` on an unknown tier), raises `LookupError` if
  the target user is not found, returns `None` (no audit event) if the tier did
  not change, and otherwise updates `users.access_tier`.
- Every tier change is audited: `tiers.py`, `set_access_tier` writes
  `tier.granted` when the rank goes up and `tier.revoked` when it goes down,
  with `actor_type` always `"user"`, `resource_type` `"user"`, and metadata
  `old_tier`, `new_tier`, `target_user_id`, `source`.
- A lowered tier takes effect at once: `tiers.py`, `set_access_tier` bumps
  `users.token_version` on revocation, so access tokens issued under the old
  tier fail the `"ver"` check; the refresh flow then mints a token with the
  lower tier. Grants keep existing sessions as they are (comment in
  `set_access_tier`, S08, Ali, 2026-12-04).
- Nothing here backfills existing accounts (module docstring of `tiers.py`).

## Roles (tenant membership) — separate from tiers

Tiers (`users.access_tier`) and roles (`tenant_memberships.role`) are two
different things. Do not confuse them.

- `apps/api/app/roles.py`, `set_membership_role` — the one place that changes a
  tenant membership role (module docstring, S08). It validates the new role
  against the `Role` enum (`ValueError` on an unknown role), raises
  `LookupError` when there is no active membership, returns `None` if the role
  did not change, and otherwise updates `tenant_memberships.role` for the
  active membership.
- A role change bumps `users.token_version` in the same transaction:
  `roles.py`, `set_membership_role`. Every access token issued under the old
  role is rejected immediately (`deps.get_current_context` compares `"ver"`);
  the refresh flow then issues a token with the new role. Refresh tokens stay
  valid. Audited as `member.role_changed`.
- **Not verified:** the individual role names. `roles.py` imports `Role` from
  `domain` and does not list its members, so this card cannot name the roles
  from the two checked files alone.

## Quick reference

| Question | Answer (from the two files) |
| --- | --- |
| How many tiers? | Three: `chat_user`, `subscriber`, `super_admin` (`tiers.py`, `TIER_RANK`). |
| Default tier? | `chat_user` (`tiers.py`, `set_access_tier`). |
| Who can change a tier? | Not stated in these files — **not verified**. The change function takes an `actor_user_id` but the files do not say which tiers/roles may call it. |
| What does each tier unlock? | **Not verified** — no capability list in either file. |
| What are the role names? | **Not verified** — `roles.py` does not list `Role` members. |
| Is a tier change audited? | Yes: `tier.granted` / `tier.revoked` (`tiers.py`, `set_access_tier`). |
| Is a role change audited? | Yes: `member.role_changed` (`roles.py`, `set_membership_role`). |
| Does lowering a tier log the user out? | Existing access tokens fail at once; refresh mints a lower-tier token (`tiers.py`, `set_access_tier`). |

## Review notes (2026-12-05)

- The per-tier capability matrix is missing from the two sources this card was
  built from. If the lead wants this card to say what each tier can do, the
  capability mapping needs to be found in the route guards / policy code (not
  checked here) or decided by the owner.
- The role names likewise need a read of the `Role` enum in `domain` (not
  checked here — outside the two-file scope of this task).
