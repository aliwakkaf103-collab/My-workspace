# Free-tier limits and monitoring

Rule: nothing paid. Sources: `render.yaml`, `release/V0_1_KNOWN_LIMITS.md`, `AI_STATE.md`, `DISASTER_RECOVERY.md`. Re-check live values before relying on them.

| Service | Plan | Limit that matters | What to watch |
|---|---|---|---|
| Render API (web service) | free, region virginia | sleeps when idle; first request 10-45 s; the API and the worker share one service | `/api/v1/readyz`, Render Logs |
| Render static web | free | cold request can take 3-15 s | page loads |
| Render Postgres (old) | free | suspended 2026-12-24, deleted soon after; production does not use it | nothing after migration |
| Render Key Value (Redis) | free, persistence off | volatile | treat as cache only |
| Neon Postgres (production data) | free | account cap 360000 s per month; checked on 2026-12-31 per KNOWN_LIMITS | monthly usage in the Neon console |
| Gemini API | free tier, flash-lite models | quota; over it, users see a fallback message; TTS returned 429 last time | fallback messages in chat |
| GitHub Actions | free minutes (public repo) | artifacts kept 14 days; smoke artifacts 1 day | run results |

## Monitoring that exists
- `a30-uptime-monitor.yml` runs daily against the live API (cron `23 5 * * *`).
- `/admin/health` card (owner): deployed commit, tasks 24 h, messages, outbox, worker status, model-key presence.
- Android smoke workflow on an emulator against production with a qa account.
- Automatic alerts (stuck tasks, site down, backup) are OFF: `A30_MONITORS_ENABLED` is not set.

## Not monitored
Neon monthly usage, Gemini quota, Render sleep frequency, backup freshness. These are manual checks today.
