# 01 Phases and dependencies

Phase order comes from `docs/POST_V1_PLAN.md` ("Ordered so the owner gets a working phone experience first, then a smarter and more proactive system, then hardening"). Dependencies below were checked against the section HANDOFFs and the code they cite; the evidence is named per row.

## Phases

| Phase | Milestones | Goal | Plan effort (days) |
|---|---|---|---|
| A. Phone experience | M01, M02, M03, M04 | Phone control proven, in-app Google sign-in, real email, voice | 11 to 20 |
| B. Smarter | M05, M06, M07 | Web research, skill lifecycle, agent registry | 20 to 33 |
| C. Proactive and useful | M08, M09, M10, M11 | Monitors, Telegram, security roles, money sense | 19 to 33 |
| D. Hardening | M12 | Staging lab, ZAP, load test | 6 to 10 |

Plan total 56 to 96 days (`docs/POST_V1_PLAN.md`, summary). Phases are an order of preference, not a lock: the matrix in [06-independence-matrix.md](06-independence-matrix.md) shows which milestones can run in parallel. M10 has no HANDOFF on this base; its dependencies are unverified.

## Dependencies

"Hard" means the later work is unsafe or impossible without the earlier work. "Soft" means it can start against a stub.

| From | To | Kind | Evidence |
|---|---|---|---|
| M05 `safe_fetch` (SSRF-safe fetch helper) | M08 user-defined site monitors (gap 5) | Hard for that gap only | M08 HANDOFF gap 5 says `default_fetch` in `apps/api/app/services/monitors.py` checks only the URL scheme and is safe today because URLs are operator-set; M05 HANDOFF item 3 proposes the helper. The rest of M08 does not need it. |
| M08 notification path | M07 supervisor escalation (item 3) | Soft | M07 HANDOFF item 3 creates an in-app notification. The `notifications` table and creators already exist (`apps/api/app/services/monitors.py`, `budget_warnings.py`, `gmail_token_maintenance.py`, `digest_api.py` write to it by grep), so M07 can insert rows without waiting for M08. |
| M02 or M09 push channel | M08 held-for-later quiet notifications (gap 3) | Optional | M08 HANDOFF gap 3: no push channel today, marked unverified there. |
| M01 proven on the owner's phone | Shizuku-based deeper phone control | Hard, parked | `docs/POST_V1_PLAN.md`, owner decisions: Shizuku "parked until M1 is proven". |
| M01 | M02 | Soft | Plan summary: "M1 helpful, not required". Different files: M02 owns `WebPolicy.kt`, `WebHost.kt`, `oauth/`; M01 must not touch them (M01 HANDOFF). |
| Google TTS quota recovery | M04 live proof | Hard for live proof | `docs/OPEN_ITEMS.md` item 8; plan M4 risks. |
| Owner's domain and DNS | M03 live mail | Hard for live proof | Plan M3 risks; M03 HANDOFF scope. Code cascade `gmail -> smtp -> log` already exists (`apps/api/app/services/transactional_mail.py`, `_send_with_channels`). |
| Owner's Telegram bot | M09 live proof | Hard for live proof | Plan owner decisions: "M9: Telegram at all". |
| Staging environment (M12) | ZAP and locust runs | Hard | M12 HANDOFF scope items 3 and 4; production guard `tests/load/target_guard.py`. |
| Migration numbers from the lead | M05, M06, M07, M08, M09 and optionally M11, M12 | Sequencing | Each HANDOFF proposes an additive migration after head `0039_perf_indexes`; data-models.md section 2 says the lead assigns numbers and keeps one head. |

## Code-import check (is "alone" true in code?)

- The worker imports the API package: `apps/worker/worker/main.py` imports `app.config`, `app.db`, `app.helpers`, `app.services.budget`, `app.services.planner` (and other worker modules import `app.db`, `app.helpers`). So a change to `app.helpers` or `app.db` in one milestone affects the worker. Milestones touching only API route modules (for example M09, M11) do not touch worker code.
- Route modules such as `apps/api/app/agent_registry.py`, `cost_forecast.py`, `device_pairing.py`, `skill_foundry_api.py` import only `app.db`, `app.deps` or `domain`, `app.envelope`, `app.helpers` and similar shared base modules, not each other. No import between two milestone modules was found among the ones sampled (M01, M06, M07, M08, M11 files). Not all files were checked.
- `apps/api/app/main.py` is imported by every route registration; it is the main coupling point (see 06).

## Not verified

- The import check sampled the files named above, not the whole tree.
- Whether M10 depends on M07 (auditor role) or M08 (telemetry): no M10 HANDOFF exists on this base.
- Whether the free tier fits a staging service and a second always-on service: stated as unverified in the M12 HANDOFF.
