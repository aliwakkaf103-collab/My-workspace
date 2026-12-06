# Load test and ZAP baseline (M12 partial)

Staging or local only. Both tools refuse the production hosts (`tests/load/target_guard.py`).

## Load test (locust, MIT)
`pip install locust` (not in requirements.txt), start the API locally, then:

    locust -f tests/load/locustfile.py --headless -u 10 -r 5 -t 25s --host http://127.0.0.1:8000

Profile: unauthenticated GETs on /api/v1/livez, /api/v1/readyz, /api/v1/public/status, /api/v1/auth/session-state. No accounts, no writes, no model calls.
Local proof 2026-12-04 (SQLite, one uvicorn worker): 127 requests, 0 failures, median 4 ms, p99 66 ms. This is a harness check, not a capacity number for the free Render tier.

## ZAP baseline (OWASP ZAP, Apache-2.0)
Actions, "A30 ZAP baseline (staging or local only)" (`.github/workflows/a30-zap-baseline.yml` at the repo root), manual run with a staging URL. Passive scan, report uploaded as an artifact, findings do not fail the run (`-I`). Not yet run: it needs a staging service, which does not exist yet (M12 staging environment is still open).
