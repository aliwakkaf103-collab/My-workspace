# Stubs for M08 proactive monitoring

Base `origin/main` `2b65507a`. See [README](README.md) for what a stub is. Section: [M08 HANDOFF](../04-sections/M08-proactive-monitoring/HANDOFF.md).

| Missing dependency | Stub | Replaced by | Tested in |
|---|---|---|---|
| HTTP for site checks | pass a fake callable as the `fetch` argument of `check_sites` (it already accepts `fetch: Callable[[str], int]`), returning fixed status codes | `default_fetch` in production | `tests/unit/test_monitors_api_m8.py` (proposed) |
| Private-address rejection (`FETCH_BLOCKED`, from M05's safe fetch) | a small local function in the M08 module that rejects loopback, link-local and private ranges | M05's `safe_fetch.py` when it lands | `tests/unit/test_monitor_target_guard_m8.py` (proposed) |
| New permission `monitor:write` | an owner-role check inside the route | the permission the lead adds | route test in `test_monitors_api_m8.py` (proposed) |
| Time | pass `now` (`check_sites` takes it) | the system clock | snooze and bucket tests |
| Notification delivery | read the `notifications` table in the test | nothing; in-app rows are the real channel | existing `test_monitors_m8.py` style |

## Not verified

Whether `default_fetch` is the only HTTP path in `monitors.py` was not checked. The M5 helper's final name and signature are not known yet.
