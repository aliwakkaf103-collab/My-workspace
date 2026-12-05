# 08 Stubs, M01 to M12

Base `origin/main` at `2b65507a3a1febcaf3ae8772537aabebe252d107`. Paths are relative to `01_Projects/A30_AI_Executive/Implementation/AI-Platform/`. Two sets of pages were written separately and share these rules:

- M01 to M06: stub specs as markdown test skeletons (file path, test names, what each asserts, and the fakes or injection points that keep it off the network). Files: [M01](M01-phone-control.md), [M02](M02-google-signin-android.md), [M03](M03-transactional-email.md), [M04](M04-voice-loop.md), [M05](M05-web-research.md), [M06](M06-skill-foundry.md). Each has: Existing tests to keep green, New test stubs, Fakes and injection points, Not stubbable, Not verified.
- M07 to M12: dependency fakes (a test double or fixed fake that lets a builder finish a milestone before the thing it depends on exists). Files: [M07](M07-multi-agent.md), [M08](M08-proactive-monitoring.md), [M09](M09-telegram-channel.md), [M10](M10-security-team.md), [M11](M11-money-sense.md), [M12](M12-lab-and-hardening.md). Each is a short table: what is missing, the stub, what replaces it, where it is tested.

Section contracts are in [../04-sections/](../04-sections/). The two sets read "stub" slightly differently; a builder should use whichever the page for their milestone defines.

## Rules for every stub

1. A stub lives in tests or behind a flag that is off by default. Production code never imports a stub.
2. A stub test fails before the change and passes after it.
3. No test reaches the network, a real clock or a real provider. Inject the sender, the fetcher, the clock. Use `MockModelProvider` (`packages/providers/providers/__init__.py`, deterministic, zero cost) for any model call.
4. No secret, token or personal address in a fixture. Generate throwaway keys inside the test. Synthetic values only (AGENTS_AND_SKILLS section 8).
5. Every stub names what replaces it and which section provides that. When the real thing lands, the stub and its test are deleted in the same patch.
6. "New" names are proposals taken from each milestone's "Tests first" and "Acceptance criteria" in `04-sections/<milestone>/HANDOFF.md`; the builder may rename and the lead confirms.
7. Criteria that need a device or the owner's accounts stay `untested` until that evidence exists. Label every claim live, emulator, code-only, stub or untested.

## Not verified

Stub shapes are proposals derived from the section files and the cited code. No stub was written as code or run.
