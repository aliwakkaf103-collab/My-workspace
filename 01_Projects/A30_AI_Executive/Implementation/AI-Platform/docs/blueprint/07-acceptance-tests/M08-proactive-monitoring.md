# Acceptance tests M08: proactive monitoring

Source: `04-sections/M08-proactive-monitoring/HANDOFF.md`, "Acceptance criteria" 1 to 12. `run_monitors` already takes injected `fetch` and `now` (`monitors.py`), so no test needs the network.

| # | Criterion | Proof | Test file | How it is checked |
|---|---|---|---|---|
| 1 | `A30_MONITORS_ENABLED` off: nothing runs | unit | Existing: `tests/unit/test_monitors_m8.py`, `test_monitors_dry_run_m8.py` | Run untouched; add a case that the flag off means zero fetches. |
| 2 | Quiet window sets `payload.quiet = true` and reports silenced; overnight window and DST day | unit | Existing: `tests/unit/test_quiet_hours_m8.py` (must stay green). Proposed: DST-day case added there | Inject `now` on a DST change day for the user's timezone. |
| 3 | Muted type gets nothing; unknown type or no row means ON | unit | Existing: `tests/unit/test_notification_prefs_monitors_m8.py` | Cases for muted, unknown type, no row (`notification_enabled`). |
| 4 | Site monitor notifies at most once per URL per 6-hour bucket; per-tenant monitor cap | unit | Proposed: `tests/unit/test_monitor_targets_m8.py` | Two passes in one bucket gives one notification; cap and minimum interval enforced. |
| 5 | Private, loopback, link-local, metadata addresses, non-http schemes and userinfo URLs rejected at creation and at fetch | unit | Proposed: same file | Table: valid https, http, ftp, file, localhost, 127.0.0.1, 10.x, 169.254.169.254, userinfo URL, over-long URL. Fake resolver, and a case where DNS answers a private IP at fetch time. |
| 6 | Snooze: nothing created until the time passes; never crosses users or tenants | unit | Proposed: `tests/unit/test_snooze_m8.py` | Injected `now` before, at and after the snooze; two users and two tenants. |
| 7 | Relevance reports new types without code change; `suggest_mute` never mutes | unit | Proposed: case in `test_notification_prefs_monitors_m8.py` | `compute_relevance` groups by type; assert no preference row is written by `suggest_mute`. |
| 8 | Digest (if built): one notification per user per type per UTC day, inside quiet rules | unit | Proposed: `tests/unit/test_digest_m8.py` | Run the digest twice on one UTC day, expect one row. Skip the file if the digest is not built. |
| 9 | One outbound request per distinct URL per pass | unit | Proposed: fan-out test | Counting fake `fetch`; two tenants watch one URL, expect one call. |
| 10 | No secrets, tokens or stack traces in alert text | unit | Proposed: case in `test_monitors_m8.py` | Feed a failing fetch carrying a secret-shaped string; assert `contains_secret` (`apps/api/app/log_redaction.py`) is false on the stored text. |
| 11 | Cross-tenant tests for `monitors` and snoozes | unit + db | Proposed: authz matrix (owner, member, other tenant); RLS lane | Migration test in the style of `test_migration_0037_agent_registry.py`. |
| 12 | Live: one real site alert created, shown, silenced in quiet hours, unsilenced after | live | none | Lead's probe. Report "untested" if not run. |

Not verified: the contents of the existing M8 tests were not re-read for this page.
