# Stubs for M10 security team roles

Base `origin/main` `2b65507a`. See [README](README.md) for what a stub is. Section: no section file exists at this base; this page is derived only from `docs/POST_V1_PLAN.md` M10 and the existing SOC tests.

| Missing dependency | Stub | Replaced by | Tested in |
|---|---|---|---|
| Evidence rows for the auditor to inspect | synthetic rows inserted by the test into the existing defensive tables (see `tests/security/test_soc_defensive_p8.py` for how P8 tests do it) | real Cyber Defense evidence in production | new M10 test file (name set by the lead) |
| Auditor independence | two test users, one operator and one auditor; the auditor must read the operator's evidence and must not be able to edit it | the real role and permission set from the lead | same |
| Scheduled image scan (Trivy) | none; it is a CI workflow and cannot run locally | a manual `workflow_dispatch` run | not testable in unit tests |
| Playbook rehearsal | a written checklist run once with the owner | the real rehearsal | evidence note, not a test |

## Not verified

Everything on this page is derived from the plan text, not from a section HANDOFF. The names of the SOC tables and the auditor permission are not known. Re-check when the M10 HANDOFF lands.
