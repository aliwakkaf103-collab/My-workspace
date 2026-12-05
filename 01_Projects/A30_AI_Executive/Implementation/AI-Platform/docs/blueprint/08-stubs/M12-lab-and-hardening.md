# Stubs for M12 lab and hardening

Base `origin/main` `2b65507a`. See [README](README.md) for what a stub is. Section: [M12 HANDOFF](../04-sections/M12-lab-and-release-hardening/HANDOFF.md).

| Missing dependency | Stub | Replaced by | Tested in |
|---|---|---|---|
| Staging API | local API on `http://127.0.0.1:8000` with SQLite, as in `docs/LOAD_AND_ZAP.md` | the real staging service (does not exist yet) | locust run and `scripts/postdeploy_smoke.py` against the local URL |
| Production guard | none; use the real `assert_safe_target` in `tests/load/target_guard.py` | nothing | a unit test with the two production hosts and a local URL |
| ZAP scan | none; it is a manual GitHub Actions run and needs a reachable URL | a staging URL | not testable locally |
| Neon branch | SQLite for logic tests; the PostgreSQL workflow for RLS | a Neon branch | `a30-postgres-tests.yml` |
| Synthetic data | rows made by the test | nothing; no production copy is allowed | n/a |

## Not verified

No staging service exists, so any run against a "staging" URL is a stub until one is created. Free-tier limits for staging were not checked.
