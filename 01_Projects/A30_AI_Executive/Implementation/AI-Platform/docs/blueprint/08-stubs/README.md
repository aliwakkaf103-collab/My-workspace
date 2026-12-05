# Stubs for M07 to M12

Base `origin/main` `2b65507a`. A stub here is a test double or a fixed fake that lets a builder finish and test a milestone before the thing it depends on exists. This page is an interpretation: the lead's structure did not define "08-stubs" in any file I could read, so I took it to mean dependency fakes. The lead should correct me if it meant something else. Nothing was run.

## Rules

1. A stub lives in tests or behind a flag that is off by default. Production code never imports a stub.
2. Every stub names what replaces it and which section provides that. When the real thing lands, the stub and its test are deleted in the same patch.
3. No network, no real keys, no production data. Synthetic values only (AGENTS_AND_SKILLS section 8).
4. Use what exists before writing a new fake: `MockModelProvider` (`packages/providers/providers/__init__.py`, deterministic, zero cost) for any model call.
5. A claim made with a stub is labelled "stub" in the report, never "live".

## Per milestone

| File | Milestone |
|---|---|
| [M07-multi-agent.md](M07-multi-agent.md) | multi-agent registry |
| [M08-proactive-monitoring.md](M08-proactive-monitoring.md) | monitoring |
| [M09-telegram-channel.md](M09-telegram-channel.md) | Telegram |
| [M10-security-team.md](M10-security-team.md) | security team roles |
| [M11-money-sense.md](M11-money-sense.md) | forecasts and scoring |
| [M12-lab-and-hardening.md](M12-lab-and-hardening.md) | lab and hardening |

Each stub file is a short table: what is missing, the stub, what replaces it, where it is tested. Section contracts are in [../04-sections/](../04-sections/).

## Not verified

Stub shapes are proposals derived from the section files and the cited code. No stub was written as code or run.
