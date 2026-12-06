# M6 slice 1: signed skill versions

Every publish and rollback now stores a SHA-256 of the canonical manifest plus description (`skill_versions.manifest_hash`) and, when `A30_SKILL_SIGNING_KEY` is set, an Ed25519 signature and key id. Code: `apps/api/app/skill_signing.py`. Migration `0047_skill_version_signing` (additive columns). Tests: `tests/unit/test_skill_signing_m6.py`.

- No key configured: versions are stored unsigned. This is reported as `unsigned`, never as valid.
- Rollback refuses a stored version whose hash or signature no longer matches (409 CONFLICT, "integrity check").
- Execute of a published skill refuses when its latest signed version no longer matches the live manifest.
- `GET /api/v1/skills/{id}/history` items gain `manifest_hash` and `signed`.
- Generate a key: `python -c "import os,base64;print(base64.b64encode(os.urandom(32)).decode())"`, set it only in Railway variables.

Not built yet (rest of M6): evidence bundle shown to the approver, scanner entries in the test report, approver-not-creator rule. Status: unit-gated; NOT live-probed.
