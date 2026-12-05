# Acceptance tests M10: security team

There is no `HANDOFF.md` for M10 at the base SHA. This page is derived only from `docs/POST_V1_PLAN.md`, "M10" (outcome and risks). **Everything here is plan-derived and unverified against code.** Replace it with a mapping to the real criteria once the M10 handoff lands.

| # | Criterion (from the plan) | Proof | Proposed test | How it would be checked |
|---|---|---|---|---|
| 1 | The Security Auditor can inspect Cyber Defense evidence independently | unit | `tests/unit/test_auditor_independence_m10.py` | Auditor role can read the evidence tables and cannot write or delete them. Independence is enforced by permissions in code, as the plan's risks say, not by documentation. |
| 2 | Auditor has no approve or write on the same resources it audits | unit | same file | Permission-set assertion, shared with M07 criterion 8. |
| 3 | Incident playbooks exist | source | `tests/unit/test_docs_security_playbooks_m10.py` | Source test that each named playbook file exists and has the fixed headings. Names to be set by the M10 handoff. |
| 4 | One playbook rehearsal recorded | owner | none | A dated rehearsal note with who ran it and what broke. The plan says untested playbooks are paperwork. |
| 5 | App-layer security telemetry is scoped per tenant | unit + db | `tests/unit/test_security_telemetry_m10.py` | Events carry tenant id; cross-tenant read is empty; no secret in stored events. |
| 6 | Scheduled image scans use the existing Trivy step | source | `tests/unit/test_ci_trivy_schedule_m10.py` | Source test on the workflow file. Trivy is already in CI per the plan. |
| 7 | No SIEM added | source | review | Wazuh is rejected for the free tier (plan); a dependency review, not a test. |
