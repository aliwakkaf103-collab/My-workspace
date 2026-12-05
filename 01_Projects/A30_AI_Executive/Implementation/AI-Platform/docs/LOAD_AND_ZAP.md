# Load test and ZAP baseline (M12 partial)

Staging or local only. Both tools refuse the production hosts (`tests/load/target_guard.py`).

## Load test (locust, MIT)
`pip install locust` (not in requirements.txt), start the API locally, then:

    locust -f tests/load/locustfile.py --headless -u 10 -r 5 -t 25s --host http://127.0.0.1:8000

Profile: unauthenticated GETs on /api/v1/livez, /api/v1/readyz, /api/v1/public/status, /api/v1/auth/session-state. No accounts, no writes, no model calls.
Local proof 2026-12-04 (SQLite, one uvicorn worker): 127 requests, 0 failures, median 4 ms, p99 66 ms. This is a harness check, not a capacity number for the free Render tier.

## ZAP baseline (OWASP ZAP, Apache-2.0)
Actions, "A30 ZAP baseline (staging or local only)" (`.github/workflows/a30-zap-baseline.yml` at the repo root), manual run with a staging URL. Passive scan, report uploaded as an artifact, findings do not fail the run (`-I`). Not yet run: it needs a staging service, which does not exist yet (M12 staging environment is still open).

## Review notes (2026-12-05)

- Verified live against `tests/load/target_guard.py`: it refuses `ai-platform-0f4e.onrender.com` and `a30-ai-platform-api.onrender.com`; the locust profile (`tests/load/locustfile.py`) and the ZAP workflow both call it, so "both tools refuse the production hosts" is correct.
- Verified live against `tests/load/locustfile.py`: all four endpoints are unauthenticated GETs under `/api/v1/` — the profile line now spells the full paths. No accounts, no writes, no model calls.
- Verified live: `locust` is not in `requirements.txt`.
- Verified live against `.github/workflows/a30-zap-baseline.yml` (repo root): manual run (`workflow_dispatch`) with a staging-URL input, passive baseline scan (`zap-baseline.py -t <target> -r report.html -J report.json -I`), report uploaded as artifact `zap-baseline-report`; `-I` means findings do not fail the run. The workflow name and file path are now spelled out in full.
- Open item: the doc's locust command uses `-r 5 -t 25s`, but the docstring in `tests/load/locustfile.py` documents `-r 2 -t 60s`. Both are valid locust flags; the command was left as written because the 2026-12-04 proof numbers may belong to that run. Lead to confirm which flags the proof run used, or align the doc to the locustfile's canonical command.
- The 2026-12-04 proof numbers (127 requests, 0 failures, median 4 ms, p99 66 ms) were left as written: no run log was found live to check them against.
- No Arabic wording in this file; `apps/web/src/i18n/arCopy.test.ts` was read first per the batch rules (tanwin-then-alef ًا, sfStep2 has no "(manifest)") and no Arabic change was needed.
- Base commit per task brief: 68c3855. Files fetched live from `main` on 2026-12-05.

- Second pass (2026-12-05, task 195, branch `muse/p3-load-and-zap`, base `3211453d`): re-verified live against `main` — no wrong statements found, no body text changed in this pass.
- Re-verified live against `tests/load/target_guard.py`: `PRODUCTION_HOSTS` still lists exactly `ai-platform-0f4e.onrender.com` and `a30-ai-platform-api.onrender.com`, and `assert_safe_target` raises on either. The locustfile's `_guard` listener and the ZAP workflow's "Refuse production hosts" step both call it, so "both tools refuse the production hosts" is still correct.
- Re-verified live against `tests/load/locustfile.py` and the live API: all four profile endpoints are unauthenticated GETs, and unauthenticated GETs to `https://a30-ai-platform-api.onrender.com/api/v1/livez`, `/readyz`, `/public/status`, `/auth/session-state` all returned HTTP 200 on 2026-12-05.
- Re-verified live: `locust` is still not in `requirements.txt` (the locustfile docstring says so too).
- Re-verified live against `.github/workflows/a30-zap-baseline.yml`: workflow name, manual `workflow_dispatch` with required staging-URL `target` input, `zap-baseline.py -t "$TARGET" -r report.html -J report.json -I`, artifact `zap-baseline-report` (`if: always()`), 20-minute timeout — all match the doc.
- Open, carried forward from the first pass: the doc's locust command uses `-r 5 -t 25s` but the locustfile docstring documents `-r 2 -t 60s`; the 2026-12-04 proof numbers (127 requests, 0 failures, median 4 ms, p99 66 ms) still have no run log live to check against; "no staging service exists yet" could not be independently re-verified (no staging host found; the workflow still requires a staging URL input).
- Correction: the first-pass note's "Base commit per task brief: 68c3855" was the batch-4 brief's value, not a verified live HEAD. Live `main` HEAD at this pass is `3211453d`, verified on the commits page 2026-12-05.
