# M10 slice 1: incident playbooks

`GET /api/v1/soc/playbooks` (permission `soc:read`) lists written playbooks for every incident type `classify_event_mitre` can produce: brute force, privilege change, exfiltration, token reuse, scan observed. Each has triage, contain, recover and evidence steps. Code: `apps/api/app/soc_playbooks.py`. Tests: `tests/unit/test_soc_playbooks_m10.py` (a new classifier technique without a playbook fails the test).

They guide a human. Nothing runs automatically; containment still goes through an approved response (`execute_soc_response`).

Status: unit-gated. NOT done: the one rehearsal on a real authorized asset, the independent read-only Auditor role (needs a migration and a new permission), app-layer telemetry. NOT live-probed.
