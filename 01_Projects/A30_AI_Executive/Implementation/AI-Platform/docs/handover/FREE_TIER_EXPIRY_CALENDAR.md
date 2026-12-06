# Free-tier expiry calendar — A30 AI Executive

Dates when free plans expire or reset, and short-lived tokens that expire.
Each row names the document it comes from. All dates are calendar dates;
times are UTC unless stated. Western digits throughout.

## One-off dates

| Date | What happens | Source |
|---|---|---|
| 2026-12-24 | Old Render Postgres suspended (`2026-12-24T14:15:50Z`). Production does not use it. | `docs/DISASTER_RECOVERY.md`, section 1; `docs/FREE_TIER_LIMITS_AND_MONITORING.md` |
| About 2027-01-07 | Old Render Postgres deleted (14 days after suspension). | `docs/DISASTER_RECOVERY.md`, status banner; `docs/FREE_TIER_LIMITS_AND_MONITORING.md` |
| 2026-12-31 | Neon usage check planned (not yet done at the time of writing). | `docs/release/V0_1_KNOWN_LIMITS.md`; `docs/FREE_TIER_LIMITS_AND_MONITORING.md` |
| 2027-02-28 | Android R8 mapping and APK artifacts from the PostHog verification run expire (GitHub Actions artifacts). | `docs/POSTHOG_INTEGRATION.md` |

## Monthly resets

| Cycle | What resets | Source |
|---|---|---|
| Every month | Neon free plan: 100 CU-hours per project per month. The free-tier table still says "account cap 360000 s per month" — the CU-hours wording is the corrected one from that file's review notes. | `docs/FREE_TIER_LIMITS_AND_MONITORING.md` |
| Every month | Render: 750 free instance hours per workspace per month. One always-on service uses about 720–744 hours a month, so the pool covers a single service. | `docs/FREE_TIER_LIMITS_AND_MONITORING.md` (review notes) |
| Every month | Gemini free-tier quota is per project and shown in AI Studio; Google states the limits are not guaranteed. No fixed monthly date is published. | `docs/FREE_TIER_LIMITS_AND_MONITORING.md` (review notes) |

## Recurring checks and jobs

| Cycle | What runs | Source |
|---|---|---|
| Daily, 05:23 UTC | Uptime monitor probes the Cloudflare Pages frontend, the Render API readiness endpoint, and the Pages-to-API proxy (cron `23 5 * * *`). | `.github/workflows/a30-uptime-monitor.yml` (repo root) |
| Daily | Credential sweep deletes long-expired token rows (see below). | `apps/worker/worker/main.py` (`A30_CREDENTIAL_SWEEP_INTERVAL_SECONDS` default 86400); `apps/api/app/services/credential_sweep.py` |
| Every 6 hours | Gmail token maintenance checks the owner's Gmail connection and warns before it dies. | `apps/worker/worker/main.py` (`A30_GMAIL_MAINTENANCE_INTERVAL_SECONDS` default 21600) |
| Every 6 hours | Retention sweep purges soft-deleted conversations. | `apps/worker/worker/main.py` (`A30_RETENTION_SWEEP_INTERVAL_SECONDS` default 21600) |
| Weekly | Encrypted Neon dump produced by the scheduled backup task (`scripts/neon_backup.py`). The weekday lives in the external Instinct backup task, not in this repo. | `docs/DISASTER_RECOVERY.md`, status banner; `docs/BACKUP_STATUS.md` |
| Weekly (proposed, not running) | Security digest, Monday 06:00 UTC — the schedule in `a30-weekly-digest.yml` is commented out; the workflow is manual-only today. | `.github/workflows/a30-weekly-digest.yml` (repo root) |

## Short-lived tokens and codes

| Lifetime | What | Source |
|---|---|---|
| 7 days | Google OAuth refresh tokens while the OAuth client is in Testing mode. After 7 days transactional mail silently stops until someone reconnects. Publishing the app to Production removes this expiry. | `docs/GOOGLE_OAUTH_PUBLISH_CHECKLIST.md` |
| 30 days | Session refresh tokens (access tokens live 15 minutes). | `apps/api/app/session_state_api.py` (comment at line 29) |
| 30 minutes | Password reset tokens. | `apps/api/app/main.py` (line 1441) |
| 10 minutes | Email sign-in codes. | `apps/api/app/main.py` (lines 605, 848) |
| 10 minutes | Device pairing codes (`CODE_TTL_SECONDS` 600). | `apps/api/app/device_pairing.py` (line 38) |
| 2 minutes | Google OAuth ticket used during sign-in. | `apps/api/app/main.py` (line 984) |
| 14 days after expiry | Expired credential rows (refresh tokens, OAuth states, idempotency records, email login codes, password reset tokens) are deleted by the daily sweep only once they are more than 14 days past expiry. | `apps/api/app/services/credential_sweep.py` (`MARGIN_DAYS` default 14) |

## Artifact retention (GitHub Actions)

| Retention | Artifact | Source |
|---|---|---|
| 1 day | Android smoke test artifacts. | `.github/workflows/a30-android-smoke.yml` (line 62, `retention-days: 1`) |
| 7 days | Weekly backup encrypted dump artifact; Android APK build artifact. | `.github/workflows/a30-weekly-backup.yml` (line 71); `.github/workflows/a30-android-apk.yml` (line 54) |
| 14 days | Android APK workflow's other artifact. | `.github/workflows/a30-android-apk.yml` (line 48) |
| 90 days | Source-validation workflow artifacts. | `.github/workflows/a30-source-validation.yml` (line 159) |
