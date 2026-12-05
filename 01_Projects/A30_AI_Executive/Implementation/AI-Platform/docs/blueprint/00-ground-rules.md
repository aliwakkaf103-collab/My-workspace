# 00 Ground rules

Apply to every milestone. Each rule names where it comes from. If a HANDOFF disagrees with a rule here, stop and ask the lead; do not pick one.

## Scope and money

1. **Free tier only.** No paid resource, no paid model tier, no paid hosting (`docs/POST_V1_PLAN.md`, scope rule and "Explicitly not planned"). Buying anything, including a mail domain, waits for the owner.
2. **Every milestone needs the owner's pick before it starts** (`docs/POST_V1_PLAN.md`, "Decisions that are the owner's"). A HANDOFF is a plan, not a start signal.
3. **No claim of success without a test or a probe.** Say which proof you have: unit test, emulator, live probe, or real device. "Not run" is a valid status (`docs/OPEN_ITEMS.md`, "Deployed but unit-only").

## Secrets and personal data

4. Names of environment variables only. Never a value, key, token, connection string or password in code, docs, tests, commit messages or reports ([03-contracts/env-names.md](03-contracts/env-names.md), rule 1).
5. No personal data in docs or fixtures. Test data is synthetic (`AGENTS_AND_SKILLS.md`, Lab rules, cited by M12).
6. Anything a user sends through a new channel (Telegram, voice) is private data. It goes only to the stores the HANDOFF names (M09 and M04 HANDOFFs).

## Code rules

7. **API shape.** Responses use the envelope in [03-contracts/api-envelope-and-auth.md](03-contracts/api-envelope-and-auth.md); errors use codes from [03-contracts/error-codes.md](03-contracts/error-codes.md). New codes go through the lead.
8. **Tenancy.** A new tenant table has `ENABLE` and `FORCE ROW LEVEL SECURITY` and the standard policy ([03-contracts/tenancy-and-roles.md](03-contracts/tenancy-and-roles.md), [03-contracts/data-models.md](03-contracts/data-models.md) section 3). Tables without RLS are a fixed, listed set (`docs/POST_V1_PLAN.md`, "Engineering follow-ups").
9. **Two schemas.** A schema change updates the Alembic file and the SQLite mirror in `apps/api/app/db.py` (data-models.md section 1). Never edit or reorder an existing migration. Migration numbers are assigned by the lead (data-models.md section 2).
10. **New env variable.** Add a row to `docs/ENV_VARS_REFERENCE.md` and, if deploy-level, a key in `render.yaml`; `scripts/check_env_drift.py --strict` fails on disagreement. New behaviour defaults to off so an unset variable changes nothing ([03-contracts/env-names.md](03-contracts/env-names.md), rules 2 and 4).
11. **Shared big files.** `apps/api/app/main.py` is shared by everyone. Add routes in a new module and ask the lead for the single registration line, as `apps/api/app/knowledge_citations.py` does (M05 HANDOFF, "must not touch").
12. **Dynamic SQL** is fixed fragments plus bound parameters; Bandit runs in CI (`docs/POST_V1_PLAN.md`, "Engineering follow-ups").
13. **Outbound fetches** of user-influenced URLs must use the SSRF-safe helper that M05 proposes (M05 HANDOFF item 3; M08 HANDOFF gap 5). Until it exists, no user-defined URL is fetched.

## Android and web

14. **Old WebView.** The owner's phone has WebView Chrome 83. Web build target is `chrome80`; `vh` units resolve to 0 there, so use the `--vh` shim for full-height layout (`docs/OPEN_ITEMS.md` item 1; `docs/POST_V1_PLAN.md`, "Engineering follow-ups"). Browser checks done in headless Chromium are emulation, not the phone, and the report must say so.
15. Arabic copy follows the tests in `apps/web/src/i18n/arCopy.test.ts`; do not add Arabic wording without running them.

## Process

16. **Tests first.** The HANDOFF's "tests first" list is written and seen failing before the code (05).
17. **Builders never merge and never deploy.** Only the lead merges and deploys. A change to `render.yaml` or any workflow waits for the lead (M12 HANDOFF, section 11).
18. **Stay in your files.** Edit only "files it owns". For a shared file, make the narrowest diff the HANDOFF allows and say so in the report.
19. **Report what you did not check.** Every patch report has a "not verified" list.

## Not verified

- Rule 14 values (Chrome 83, `chrome80`) are quoted from `docs/OPEN_ITEMS.md` and `docs/POST_V1_PLAN.md`; the web build config was not re-read here.
