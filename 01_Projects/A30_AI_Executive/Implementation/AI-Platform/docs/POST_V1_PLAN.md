# Post-v1 plan: the owner's full vision in ordered milestones

> **Date written:** 2026-12-04. **Author:** builder B2, for the owner and the lead.
> **Scope rule:** free tier only, no paid resources. Every library listed is free and open-source unless marked "free service" (a hosted free quota, not a library). Estimates are one builder's working days with the current builder + lead review setup; each milestone still needs the full gate and a live probe before it counts as done. Nothing here starts without the owner's pick.

## What v1 already has (so nothing below re-scopes it)

- Seven specialist agents in the worker catalog (research, coding, data_analysis, communication, knowledge, security_audit, planning_coordination) with bounded tool gateways, budgets and plan gates.
- Skill Foundry foundations: `skill_foundry_api`, skill versions with approval reset (migration 0025), a sandboxed `skill_runner` container, templates, and skill-from-conversation tests.
- Phone control: pairing codes, device tokens in EncryptedSharedPreferences, a foreground service polling commands, three safe executor kinds on the phone (open_app, notify, torch), 30 JVM tests green. Server allowlist gap documented in `docs/android-phone-control.md`.
- Memory classes with pinning, expiry, import and export; knowledge with per-project isolation.
- Budget caps, actual-usage accounting, budget warnings, audit events, SOC tables (migration 0007), Trivy + pip-audit + gitleaks in CI.
- Voice: TTS endpoint built (one live call pending quota recovery, finish-line item 10).
- Gmail sign-in codes; a calendar read-only spike (`docs/CALENDAR_READONLY_SPIKE.md`).

## The milestones

Ordered so the owner gets a working phone experience first, then a smarter and more proactive system, then hardening. Each milestone lists its outcome, libraries that could speed it up, main risks, and an honest effort range.

### M1 — Phone control works end to end on the owner's Galaxy A30

- **Outcome:** pair the phone with a code from the website, run `device.open_app`, `device.notify` and `device.torch` from the web, see the result come back. The server allowlist gap is already closed (`device_command_policy.py` lists all three kinds; see `docs/android-phone-control.md`) — the remaining M1 work is proving it end to end on the owner's device.
- **Libraries:** none new. WorkManager (AndroidX, Apache-2.0, already in the app) covers offline queue and retry; EncryptedSharedPreferences already stores the token.
- **Risks:** Android 10+ background-launch limits (the design already falls back to a tap-to-open notification); battery savers killing the 15 s polling service on a Galaxy A30; needs the owner's device time for testing.
- **Effort:** 3–5 days, most of it device testing with the owner.

### M2 — Google sign-in inside the Android app

- **Outcome:** the Google button works in the app's WebView instead of being hidden (today the flow lands in the system browser, v1 decision 2026-12-04). Uses a custom tab and a deep link back into the app, wiring the unused `WebPolicy.isExternalAuth`.
- **Libraries:** AppAuth-Android (Apache-2.0, mature, maintained by the OpenID Foundation, ~3.2k stars, verified 2026-12-04) handles the OAuth redirect dance; AndroidX browser (Apache-2.0, mature) provides the custom tab. Both fit the existing Kotlin app.
- **Risks:** Google OAuth client needs the app's redirect URI registered; session handoff from custom tab back to the WebView is the fiddly part; a wrong handoff silently loses the login.
- **Effort:** 3–5 days.

### M3 — Transactional email really sends

- **Outcome:** password-reset and login-code emails reach an inbox (today they fail closed with 503; finish-line adjacent, unblocks real account recovery).
- **Libraries/services:** Python stdlib `smtplib` is enough for sending. Resend free tier (free service: 3,000 emails/month, 100/day as recorded in `ROADMAP.md` on 2026-12-01; re-verify the quota at setup) is the recommended sender. react-email (MIT, active) is optional if we want nicer HTML templates later.
- **Risks:** needs a sending domain the owner controls, plus DNS records (SPF/DKIM); free-tier sending from a shared domain lands in spam; this is console/DNS work, not code, so it needs the owner's accounts.
- **Effort:** 2–4 days, mostly setup with the owner.

### M4 — Voice loop: speak to it, hear it answer

- **Outcome:** hold to talk in the app, get a spoken answer; the one live TTS call (finish-line item 10) is proven first.
- **Libraries:** Android's built-in SpeechRecognizer and TextToSpeech (no library, free, on-device, Arabic-capable on most phones) for the wrapper; the Web Speech API (free, browser-native) on the web. Keep the existing Google TTS endpoint as the high-quality path. Whisper.cpp (MIT, active) is the fallback for on-device STT if the built-in Arabic recognition disappoints, but a 4 GB Galaxy A30 only fits the tiny models, so quality will suffer; try built-ins first. Avoid Coqui TTS: the company shut down and the repo is unmaintained (its own discussion #3489, verified 2026-12-04).
- **Risks:** Arabic recognition quality varies by device; Google TTS quota is the known blocker; on-device STT models are heavy for the A30.
- **Effort:** 3–6 days.

### M5 — Real research: web search with sources and citations

- **Outcome:** the research agent answers with fresh sources, citations and contradiction notes instead of only tenant knowledge.
- **Libraries/services:** SearXNG (AGPL-3.0, active) is the strongest free meta-search engine and self-hostable, but the AGPL license and one more always-on service are real costs on a free tier. Lighter path: Brave Search API free quota or Tavily free quota (free services, official APIs, monthly caps). The `ddgs` Python library (MIT) scrapes DuckDuckGo unofficially; fine for a spike, fragile for production.
- **Risks:** free quotas cap daily research volume; scraping breaks without notice; AGPL obligations if SearXNG is modified and offered as a service; answer quality depends on fetch reliability.
- **Effort:** 4–7 days.

### M6 — Skill Foundry: the owner turns a conversation into a reusable, approved skill

- **Outcome:** from a chat, A30 drafts a skill, scans it, runs it in the sandbox, shows evidence, and activates it only after the owner approves; signed versions with rollback. Builds on the existing foundry API and `skill_runner`.
- **Libraries:** bandit (Apache-2.0, mature) for Python static checks; semgrep OSS (LGPL-2.1, mature) for broader pattern scans; pip-audit (Apache-2.0, already in CI) for skill dependencies; cosign (Apache-2.0, CNCF graduated) for signing approved artifacts; RestrictedPython (ZPL-2.1, mature) as an optional extra guard inside the sandbox. All fit the existing Python worker and CI.
- **Risks:** sandbox escapes are the worst case, so the sandbox stays the isolated container, not RestrictedPython alone; scan tools miss things, so approval stays human; signing key storage on a free tier.
- **Effort:** 8–13 days.

### M7 — Multi-agent: persistent registry, supervised handoffs, evaluations

- **Outcome:** agents become registry rows with versions, permissions, evaluations and approval-gated activation (the design in `AGENTS_AND_SKILLS.md`), instead of only the static worker catalog. Structured agent messages with task/correlation IDs; a supervisor that catches timeouts, low confidence and repeated failures.
- **Libraries:** none needed; this is PostgreSQL tables plus the existing worker. Temporal (MIT, mature) was considered for durable orchestration and rejected for now: it is another heavy service to host on a free tier and the current outbox + worker already cover the need.
- **Risks:** scope creep (the design allows self-created agents; keep activation approval-gated and human); state complexity multiplies test surface; conflicts between agents need the Auditor escalation path to be real, not documented-only.
- **Effort:** 8–13 days.

### M8 — Proactive monitoring: it notices, it nags politely, it stays quiet at night

- **Outcome:** scheduled monitors of explicitly authorized sources (budget, tasks stuck, backups failing, site down), with quiet periods, relevance measurement and per-user notification controls.
- **Libraries:** APScheduler (MIT, mature) if the worker's existing loop gets cramped, though the current cron-style wakes probably suffice. GlitchTip (MIT, active, Sentry-compatible, lighter than self-hosted Sentry) for error tracking. Uptime Kuma (MIT, active) for simple uptime watches. Prometheus (Apache-2.0) only if metrics outgrow the current counters; Grafana is AGPL-3.0, so dashboards stay in-app.
- **Risks:** alert fatigue kills the feature, so relevance measurement ships in the same milestone, not later; each always-on watcher spends free-tier compute; error tracking holds personal data, so retention settings matter.
- **Effort:** 5–9 days.

### M9 — A second chat channel: Telegram first, WhatsApp honestly out of scope

- **Outcome:** the owner can talk to A30 from Telegram, linked to his account, under the communication policy.
- **Libraries:** aiogram (MIT, active) is the clean async fit for the FastAPI stack; python-telegram-bot (LGPL-3.0, mature) is the alternative. The Telegram Bot API is official and free. WhatsApp has no free official API for personal-assistant use; the Business Cloud API targets businesses, so WhatsApp stays out until the owner decides otherwise.
- **Risks:** linking a Telegram account to the A30 account without weakening auth; message history becomes another private-data store; platform terms change.
- **Effort:** 4–7 days.

### M10 — Security team: independent auditor, incident playbooks, scoped telemetry

- **Outcome:** the Security Auditor role can independently inspect Cyber Defense evidence (acceptance requirement in `AGENTS_AND_SKILLS.md`), incident response playbooks exist and are rehearsed once, and security telemetry covers the app layer.
- **Libraries:** Trivy (Apache-2.0, already in CI) extended to scheduled image scans; osquery (dual Apache-2.0 / GPL-2.0, mature) only if a real host needs telemetry; Wazuh (GPL-2.0, mature) is the full free SIEM but far too heavy for the free tier, so it is listed and rejected for now. Most of this milestone is our own audit tables and playbooks, not new software.
- **Risks:** a SIEM on free hosting would eat the whole budget, which is why it is rejected up front; the auditor role is only meaningful if its independence is enforced in code; playbooks untested are paperwork, so one rehearsal is part of done.
- **Effort:** 6–10 days.

### M11 — Money sense: forecasts and opportunity scoring on existing data

- **Outcome:** cost forecasts from the existing usage and budget tables, plus a simple scoring sheet for business opportunities under the governance rules in `BUSINESS_AND_RESOURCE_GOVERNANCE.md`.
- **Libraries:** none new; SQL plus the existing charts. Prophet (MIT, mature) is the optional forecasting library if trends get sophisticated, but plain moving averages are honest at this data volume.
- **Risks:** forecasts on tiny data look precise and are not, so every number ships with its basis shown; opportunity scoring must stay advisory under the approval rules.
- **Effort:** 4–7 days.

### M12 — Self-Development Lab and release hardening

- **Outcome:** a non-production environment (a Neon branch plus a staging Render service on free tiers) for experiments, with promotion only through test evidence and approval; then OWASP ZAP baseline scan and a load test against staging, not prod.
- **Libraries:** OWASP ZAP (Apache-2.0, mature) for the baseline security scan; locust (MIT, mature) for load tests. (k6 is fine technically but AGPL-3.0; locust keeps the license stack simple.)
- **Risks:** load testing the free production tier would hurt the real service, so staging only; a second always-on environment spends free-tier quotas; experiment data must stay synthetic per the Lab rules in `AGENTS_AND_SKILLS.md`.
- **Effort:** 6–10 days.

## Summary

| # | Milestone | Effort (days) | Key dependency |
|---|---|---|---|
| M1 | Phone control end to end | 3–5 | the owner's device time |
| M2 | In-app Google sign-in | 3–5 | M1 helpful, not required |
| M3 | Transactional email | 2–4 | the owner's domain + DNS |
| M4 | Voice loop | 3–6 | Google TTS quota |
| M5 | Web research with citations | 4–7 | pick search source |
| M6 | Skill Foundry full lifecycle | 8–13 | sandbox stays tight |
| M7 | Multi-agent registry | 8–13 | none new |
| M8 | Proactive monitoring | 5–9 | notification controls |
| M9 | Telegram channel | 4–7 | the owner's Telegram |
| M10 | Security team roles | 6–10 | auditor independence |
| M11 | Money sense | 4–7 | usage data volume |
| M12 | Lab + hardening | 6–10 | staging on free tier |

Total: roughly 56–96 working days of builder time, taken in this order, each landing only with a green gate and a live probe. M1–M4 (11–20 days) complete the phone experience; M5–M7 (20–33 days) deepen the brain; M8–M11 (19–33 days) make it proactive and useful; M12 (6–10 days) hardens.

## Engineering follow-ups found during the v1 push (do after Saturday's handover, 2026-12-05)

- Knowledge retrieval: v1 loads a tenant's chunks and scores them in Python. A bounded pgvector candidate path now exists for tenants above 2000 chunks (falls back to the full scan on error); its equivalence test has only run where the test role may SET session_replication_role, so run it once on a local PG16 with pgvector before relying on it. Full fix: HNSW ORDER BY in SQL (see PERF_COST.md).
- Pin the Python dependencies in a lock file. Today only `opentelemetry-api<1.46` is pinned because 1.46.0 broke fastapi 0.165.x at shutdown; every other requirement is open-ended, so a cache-cleared rebuild can pick up new majors.
- Self-service account deletion (DELETE /me with password re-entry) is built by the security front but held until after the handover; test the real purge on a throwaway Neon branch first. Privacy text must say deleted accounts persist in backups until rotation and audit rows are kept without content.
- Tables without row-level security by design (users, tenants, login codes, invites, mail deliveries, reset tokens) rely on app-level scoping. All 46 tenant-scoped tables have ENABLE and FORCE RLS with a policy.
- Old Android WebView (Chrome 83): vh units resolve to 0 there. Use the --vh shim for any new full-height layout, and keep the emulator smoke step "6a conversation layout" green.
- Bandit runs in CI with `-ll`; the 38 string-built SQL and urlopen findings were reviewed and justified inline with `# nosec`. Keep new dynamic SQL to fixed fragments plus bound parameters.

## Decisions that are the owner's, before each milestone starts

- M1/M2: how much device-testing time he can give, and whether the Google sign-in fix is worth it while email/password works.
- M3: which domain sends the mail (he needs to own or buy one; buying is money and outside free scope until he says so).
- M5: SearXNG self-host vs a free API quota.
- M9: Telegram at all.
- M10/M12: how much free-tier compute to spend on staging and watchers.
- Shizuku-based capabilities (deeper phone control) stay parked until M1 is proven on his device, per the roadmap's "device-specific proof first" rule.

## Explicitly not planned (from the vision, parked on purpose)

- Computer executor and physical-world adapters (roadmap marks them future).
- Unrestricted background UI control on the phone; the architecture forbids claiming it.
- Paid tiers of anything, including model providers beyond the free quotas.
- The full 25-engine build-out as separate services; the roadmap's scope control says capabilities land only with a user outcome, owner, tests and a rollback path.

## Review notes (2026-12-05)

- Scope of this review: clarity pass on the post-v1 plan (branch `muse/post-v1-plan-review`). No milestone content was rewritten; facts, numbers and dates stand as written except the two arithmetic fixes below.
- M1 allowlist gap already closed (corrected in place): live `apps/api/app/device_command_policy.py` lists all three kinds (`device.open_app`, `device.notify`, `device.torch`) in COMMAND_ALLOWLIST, and `docs/android-phone-control.md` (updated 2026-12-03) records the server side as "Closed". The plan's parenthetical ("does not list the three kinds") was stale, so M1 now says the gap is already closed and the remaining work is proving it end to end on the owner's device.
- Effort arithmetic corrected in place (source: the milestone effort ranges in this file's own summary table): M1–M4 low sums to 11 days, not 12 (3+3+2+3); total high sums to 96 days, not 94 (5+5+4+6+7+13+13+9+7+10+7+10). M5–M7 (20–33), M8–M11 (19–33) and M12 (6–10) check out.
- Verified live against the repo on 2026-12-05 (file identical at base 68c3855 and current head 7adcab44): `docs/android-phone-control.md` and `docs/CALENDAR_READONLY_SPIKE.md` exist; the 30 JVM tests claim matches `docs/android-phone-control.md` (2026-12-03); the Resend quota (3,000/month, 100/day) matches `ROADMAP.md` (`01_Projects/A30_AI_Executive/ROADMAP.md`); `apps/api/app/skill_foundry_api.py` exists; `docs/PERF_COST.md` exists; the Security Auditor independence, Lab rules and escalation path cited for M7/M10/M12 match `AGENTS_AND_SKILLS.md` (`01_Projects/A30_AI_Executive/AGENTS_AND_SKILLS.md`); the Shizuku "device-specific proof first" rule matches `ROADMAP.md`.
- Not independently verified in this pass (GitHub API rate-limited, so the tree could not be listed, and the paths below were not located by direct fetch): the seven-agent worker catalog names; migration 0025 (skill versions approval reset) and migration 0007 (SOC tables); the pgvector candidate path for tenants above 2000 chunks; DELETE /me account deletion; the "46 tenant-scoped tables" RLS count; the `opentelemetry-api<1.46` pin and fastapi 0.165.x break; the Chrome 83 vh-units note; the Bandit `-ll` / 38-findings note; `WebPolicy.isExternalAuth` (M2) and the `skill_runner` container path. None of these were changed; confirm before relying on them.
- No milestone outcome is described as already done: M1–M12 are all framed as outcomes to reach, and "What v1 already has" is kept as the only done-state section. The one stale premise found was the M1 allowlist gap above, now fixed.
- No Arabic copy in this file; the tanwin-then-alef (ًا) and sfStep2 rules from `apps/web/src/i18n/arCopy.test.ts` (read before this review) do not apply here.
- Numbers-and-dates second pass (2026-12-05, task 164, branch `muse/nums-post-v1`): effort sums recomputed from the summary table and all check out — total 56–96 days (low 3+3+2+3+4+8+8+5+4+6+4+6 = 56; high 5+5+4+6+7+13+13+9+7+10+7+10 = 96); M1–M4 11–20, M5–M7 20–33, M8–M11 19–33, M12 6–10. No sum changed.
- Verified live 2026-12-05 against main at 3211453d: the 30 JVM tests and 15 s polling match `docs/android-phone-control.md` (updated 2026-12-03); the three phone executor kinds (`device.open_app`, `device.notify`, `device.torch`) match `apps/api/app/device_command_policy.py` (COMMAND_ALLOWLIST) and the same doc's review notes citing `SafeCommandExecutor.kt`; the Resend quota (3,000/month, 100/day) matches `ROADMAP.md` line 253, and `ROADMAP.md` itself is dated 2026-12-01, so the "recorded on 2026-12-01" attribution stands; the 25-engine build-out matches `ROADMAP.md`; finish-line item 10 (one live TTS call) matches `FINISH_LINE.md`; "Saturday's handover" is pinned in place to 2026-12-05 (2026-12-05 is a Saturday; the plan was written Friday 2026-12-04).
- Counts that conflict with other docs (listed, not changed): `AI_STATE.md` (update 2026-12-05 ~03:30, at `01_Projects/A30_AI_Executive/AI_STATE.md` — the `Implementation/AI-Platform/docs/AI_STATE.md` path 404s) says "Android: 41 JVM unit tests", while this plan and `docs/android-phone-control.md` say 30 — different scope (whole Android app vs phone-control doc) is the likely explanation, not confirmed; and `docs/android-phone-control.md` itself says "Executed kinds (exactly seven)" in its table while its own 2026-12-05 review notes say exactly three kinds execute on the device (`SafeCommandExecutor.kt`), the other four being server-accepted only. Confirm both before relying on either count.
- Not verified in this pass (left unchanged): AppAuth-Android "~3.2k stars, verified 2026-12-04" (GitHub API rate-limited; public search snapshots are stale and disagree, 1,922–2,287); Coqui TTS discussion #3489; migration 0025 and migration 0007; the "46 tenant-scoped tables" RLS count; the 38 Bandit findings; the 2000-chunk pgvector threshold; the `opentelemetry-api<1.46` / fastapi 0.165.x pin; the Chrome 83 vh-units note; the 503 fail-closed claim; `WebPolicy.isExternalAuth`; the `skill_runner` container path; and the seven specialist-agent catalog names (`AGENTS_AND_SKILLS.md` shows a different roster and a live four-preset catalog — Planner, Researcher, Writer, Reviewer — so the seven names were not confirmed against that doc).
