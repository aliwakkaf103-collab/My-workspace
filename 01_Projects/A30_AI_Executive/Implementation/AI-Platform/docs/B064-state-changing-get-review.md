# B064: State-changing GET review (code read, 2026-12-05)

Method: AST walk of every `@app.get` / `@router.get` handler under `apps/api/app` (71 GET
routes), scanning handler bodies for write SQL. Helper/dependency writes were reviewed
separately. Guard test: `tests/security/test_no_state_changing_gets_b064.py` pins this list.

## State-changing GET handlers (3, all accepted)

1. **`GET /api/v1/auth/google/callback` and `GET /api/v1/integrations/google/callback`** -
   OAuth redirect targets. The browser arrives by GET by protocol design, and completing the
   flow must persist state (user/connection rows, single-use state consumption). CSRF
   protection is the OAuth `state` parameter: validated, single-use (`used_at`), tamper-proof
   and challenge-bound (tests: `test_google_signin.py::test_03_bad_state_rejected`,
   `test_google_signin_nonce.py`). No change needed.
2. **`GET /api/v1/device/commands`** - device long-poll that marks queued commands
   `delivered`. This is RPC-over-GET, not a safe read: a retried or duplicated poll will not
   re-deliver commands (at-most-once). The loss is bounded: `expire_due_commands` sweeps
   delivered-but-never-completed commands to a failed/expired state
   (`test_device_command_policy_op13_14.py::test_delivered_command_expires_without_result`),
   and the endpoint requires a device token, so no browser prefetcher can trigger it.
   Recommendation (not implemented; lead's call): a POST poll or at-least-once delivery
   would be strictly safer, at the cost of device-side dedup.

## Writes on GET that are not handler state changes (accepted patterns)

- `get_device_context` touches `device_tokens.last_used_at` / `devices.last_seen_at` on
  every authenticated device call - a heartbeat, not user-visible state.
- `flush_usage` buffers usage metering on reads (accounting, not domain state).
- Earlier crude greps flag `GET /conversations/search`, `/conversations/{id}/export` and
  `/health/ready`; those writes belong to neighbouring functions, not the GET handlers.

## Verdict

No unsafe state-changing GETs outside the three documented exceptions. The new guard test
fails CI if a fourth appears without an explicit allowlist entry.
