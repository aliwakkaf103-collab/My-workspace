# 07 Acceptance tests, M07 to M12

One file per milestone. Each turns the numbered "Acceptance criteria" of that milestone's `HANDOFF.md` into a checkable row: how it is proven, which test file, which fakes. Base: `origin/main` at `2b65507a3a1febcaf3ae8772537aabebe252d107`. Paths are relative to `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`.

Files: [M07](M07-multi-agent.md), [M08](M08-proactive-monitoring.md), [M09](M09-telegram-channel.md), [M10](M10-security-team.md), [M11](M11-money-sense.md), [M12](M12-lab-and-release-hardening.md).

## Columns and words

- **Proof**: `unit` (pytest, no network, no DB), `db` (needs Postgres, the RLS lane in `docs/POSTGRES_CI.md`), `source` (reads repo files as text, same style as existing tests in `tests/unit/`), `live` (a probe against a running service, done by the lead), `owner` (needs the owner's account or device).
- **Existing** names a test file that is in the repo at the base SHA. **Proposed** names a file that does not exist yet; the builder may rename it, and the lead confirms.
- Criteria that only a live probe or the owner can prove are never reported as passed from unit tests. If the probe was not run, the patch notes say "untested".
- Each criterion row must have a test that fails before the change and passes after it. Rows marked `live` or `owner` are the exception and need recorded evidence instead.
- Every run uses the lead's gate. For a docs-only change that is `tests/unit/test_docs_b7.py` (`docs/BACKLOG_PROCESS.md` line 10, `CONTRIBUTING.md` line 20). Whether `scripts/pre_push_gate.sh` is the exact full gate is not verified; ask the lead.

## Rules that apply to every milestone

1. Inject the network and the clock (`fetch`, `now`, an HTTP sender). No test calls an outside service.
2. A feature flag that is off must leave behavior and existing tests unchanged. That is always criterion 1.
3. Cross-tenant: tenant A's rows are invisible to tenant B, tested through the API and, where a database is available, through RLS.
4. No secret, token or personal data in a fixture, a log line or a patch.
