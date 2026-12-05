# Ownership map for M01 to M06

Base `origin/main` `2b65507a`. Built only from the "Files it owns", "Files it must not touch" and "Data it owns" headings of the six section files in [../04-sections/](../04-sections/). If a section file changes, this page is stale: the section file wins. Nothing was run. Line numbers are not used because they drift.

## 1. Who owns what

| Milestone | Owns (code) | Owns (data) | Narrow edits only |
|---|---|---|---|
| M01 phone control | `apps/api/app/device_pairing.py`, `device_command_policy.py`, Android `phonecontrol/` and `services/`, `docs/android-phone-control.md` | `device_pairing_codes`, device command queue rows | none named |
| M02 Google sign-in on Android | Android `WebPolicy.kt`, `WebHost.kt`, `MainActivity.kt` (deep links), `oauth/`, `AndroidManifest.xml` intent filter; web `AuthScreen.tsx`, `googleNonce.ts` | none | none named |
| M03 transactional email | `apps/api/app/services/transactional_mail.py`, `email.py`, `services/mail_templates.py`, `services/gmail_token_maintenance.py`, mail section of `docs/OPERATOR_RUNBOOK.md` | `mail_deliveries` | none named |
| M04 voice loop | `apps/api/app/services/voice.py`, `packages/providers/providers/voice.py`, `apps/web/src/voice/`, mic-permission code in `MainActivity.kt` | usage rows via `record_voice_usage`, no new table | the two voice routes in `apps/api/app/main.py`, small patches the lead approves |
| M05 web research | new `providers/search.py`, `providers/safe_fetch.py`, `apps/api/app/research_quota.py`, one migration, its tests | proposed `web_search_usage`, optional `web_fetch_cache` | tool registration in `tool_gateway.py` (`_register_defaults`), the `research` entry's `allowed_tools` in `apps/worker/worker/agents.py` |
| M06 skill foundry | `apps/api/app/skill_versions.py`, `skill_foundry_api.py`, `apps/worker/worker/skill_foundry.py`, new `skill_scan.py`, `skill_signing.py`, `skill_evidence.py`, one migration | `skills`, `skill_versions`, `skill_runs` (existing), proposed columns on `skill_versions`, proposed `skill_evidence` | `run_static_security_checks` return value in `skill_sandbox.py` (additive keys), `test_skill`, `publish_skill`, `execute_skill` handlers in `apps/api/app/main.py` |

## 2. Shared files: nobody owns them, the lead reviews

- `apps/api/app/main.py`: touched by M04 (voice routes) and M06 (three handlers); M01, M02, M03, M05 must not touch it except a registration line the lead asks for (M05 registers routes in a new module). The mail delivery recorder `_record_mail_delivery` lives here but its table belongs to M03.
- `apps/api/app/security.py`, `deps.py`, `envelope.py`: M02 and M03 forbid `security.py`; M05 and M06 forbid `deps.py` and `envelope.py`. M01 and M04 do not list them; treat them the same unless the lead says otherwise.
- `packages/policies/policies/__init__.py`: permission sets belong to the lead (M05 and M06 forbidden).
- `migrations/versions/`: M05 and M06 each propose a migration. The lead assigns numbers (head at this base is `0039_perf_indexes`; see [../03-contracts/data-models.md](../03-contracts/data-models.md) section 2). Never two migrations with the same number.

## 3. Overlaps that need a decision before two builders start

1. `MainActivity.kt`: M02 owns its deep-link handling and M04 owns its mic-permission code. Same file, different parts. Rule: each patch changes only its own block, and the second patch to land rebases. Not verified: whether the two blocks sit close enough to conflict textually.
2. `apps/worker/worker/agents.py`: M05 may edit the `research` entry's `allowed_tools`; M07 owns the file (M07 section, "Files it owns"). Rule: M05 sends that one-line change as its own commit so the lead can apply it before M07 starts.
3. `tool_gateway.py`: M05 may edit `_register_defaults`; M06 and M07 must not touch it. Rule: M05 is the only writer in this group.
4. `WebPolicy.kt`, `WebHost.kt`, `oauth/`: M02 only. M01 and M04 list them as forbidden.
5. `skill_sandbox.py`: M06 may add keys to one return value; the isolation functions (`detect_isolation_backend`, `build_gvisor_command`, egress checks) are forbidden to M06 and stay with the lead.

## 4. Rule when a file is not on this page

If a builder needs a file that no section lists, they stop and ask the lead through the parent. They do not edit it and note it afterwards.

## Not verified

M07 to M12 ownership is not covered here (another page). The overlaps in section 3 come from reading the headings, not from comparing diffs. `MainActivity.kt` and `agents.py` ownership were not checked in git history.
