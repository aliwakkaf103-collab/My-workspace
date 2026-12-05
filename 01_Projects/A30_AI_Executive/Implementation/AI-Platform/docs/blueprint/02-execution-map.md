# 02 Execution map

Per milestone: what kind of work it is, who has to be present, what a builder can finish alone, and what proof counts as done. Built from each `HANDOFF.md` ("scope", "acceptance criteria") and `docs/POST_V1_PLAN.md`. "Alone" means without the owner; the lead gates everything.

| M | Work type | Needs the owner | Builder can finish alone | Proof that counts | Plan effort (days) |
|---|---|---|---|---|---|
| M01 Phone control | Device test and fixes in pairing, polling service, executor | His Galaxy A30 in hand | Unit tests for `device_pairing.py` and `device_command_policy.py`; emulator runs | Real device run per command kind; evidence per kind recorded as live device, emulator, code-only or untested (M01 scope) | 3 to 5 |
| M02 Google sign-in in app | Android custom tab and deep link, web handoff | His phone; Google console to register a redirect URI | Kotlin unit tests (`WebPolicyTest.kt`), server nonce and ticket tests | Login completes inside the app on the phone | 3 to 5 |
| M03 Transactional email | Config, DNS, verification of existing cascade | His accounts and a sending domain | Tests for retry, templates, rate guard (listed in M03 HANDOFF) | A login code, a reset and a welcome mail reach a real inbox, channel recorded per mail | 2 to 4 |
| M04 Voice loop | Prove two existing endpoints, add hold-to-talk | Phone for Arabic quality; Google quota | Web and unit tests (`test_voice*.py`, `test_web_voice_*.py`) | One live transcribe and one live TTS call, then Arabic check on the phone | 3 to 6 |
| M05 Web research | New tools, provider interface, SSRF-safe fetch, quota table | Pick of search source (owner decision); API key for a free quota | All code against a stub provider; SSRF tests | Research answer with sources and conflicts; live search needs the key | 4 to 7 |
| M06 Skill Foundry | Evidence bundle, scan step, signed versions, approval contract | Approval decisions; signing key stored by the owner | Scan, signing and evidence modules with tests | Skill version with evidence and valid signature; activation only after human approval | 8 to 13 |
| M07 Multi-agent | Worker resolver, handoff rows, supervisor escalation, eval suites | Review of escalation behaviour | Resolver and handoff behind `A30_REGISTRY_AGENTS_ENABLED` (default off) | Registry agent run end to end in tests; flag off changes nothing | 8 to 13 |
| M08 Proactive monitoring | Monitor registry, snooze and digest, relevance UI | Optional watchers are the owner's pick | Table, routes, worker loop addition, tests | Monitors run on schedule in tests; no user URL fetch before the SSRF guard | 5 to 9 |
| M09 Telegram | New channel module, link flow, migration | His Telegram account and bot | Link flow and refusal path against a fake Telegram API | Linked chat gets a reply; unlinked chat gets the fixed refusal | 4 to 7 |
| M10 Security roles | Not covered: no HANDOFF on this base | Unknown | Unknown | Unknown | 6 to 10 |
| M11 Money sense | Forecast display with basis, advisory scoring sheet | Advisory only; owner reads the scores | Everything (reads `usage_records` and budget tables) | Every number shows its basis; scoring stays advisory | 4 to 7 |
| M12 Lab and hardening | Staging environment, ZAP, locust, production guards | Account access for Neon branch and Render staging | Guards and docs; scripts exist (`tests/load/`, `.github/workflows/a30-zap-baseline.yml`) | ZAP and locust reports from staging, never production | 6 to 10 |

## Reading the map

- A milestone with "his phone" or "his accounts" has a code part a builder can finish and a proof part only the owner can do. Report the two separately.
- Where the proof column says "live", a unit test is not a substitute. Report "unit-only" honestly (`docs/OPEN_ITEMS.md`, "Deployed but unit-only").
- Owner decisions before each milestone are listed in `docs/POST_V1_PLAN.md` ("Decisions that are the owner's").

## Not verified

- "Builder can finish alone" and "proof" come from the HANDOFFs; the M03, M04, M06 to M08 and M11 rows were not re-checked against acceptance sections line by line.
- Effort ranges are the plan's, not a fresh estimate.
