# A30 blueprint: how the post-v1 milestones get built

Base: `origin/main` at the time of writing. Docs only. Source of the milestones: `docs/POST_V1_PLAN.md` (M1 to M12, written 2026-12-04). Open work and owner decisions: `docs/OPEN_ITEMS.md`. Long-range scope rules: `01_Projects/A30_AI_Executive/ROADMAP.md`.

The blueprint exists so several builders can work on separate milestones at once without colliding, and so the lead can gate each patch against a written contract.

## Layout

| Path | What it is |
|---|---|
| [00-ground-rules.md](00-ground-rules.md) | Rules every builder follows |
| [01-phases-and-dependencies.md](01-phases-and-dependencies.md) | Order of work and what really depends on what |
| [02-execution-map.md](02-execution-map.md) | Per milestone: type of work, who must be present, proof needed |
| [03-contracts/](03-contracts/) | Shared contracts: envelope and auth, data models, env names, error codes, events and queue, tenancy and roles |
| [04-sections/](04-sections/) | One `HANDOFF.md` per milestone, fixed headings |
| [05-delivery-protocol.md](05-delivery-protocol.md) | How a patch travels from builder to lead |
| [06-independence-matrix.md](06-independence-matrix.md) | Which milestones can be built alone, and the shared files that couple them |

## How to start a milestone

1. Read 00 and 05, then the contracts the HANDOFF links.
2. Read your milestone's `HANDOFF.md` top to bottom. Its "files it must not touch" list is binding.
3. Check 06 for shared files and for migration numbers the lead must assign.
4. Write the tests first, then the code, then run the gate (05).

## Status of the sections at the time of writing

`04-sections/` holds HANDOFFs for M01 to M12, including `M10-security-team`. M10 is a proposal on role design (`soc:audit` vs `soc:respond`) and says so in its own HANDOFF. `07-acceptance-tests/`, `08-stubs/` and `09-ownership` (with `09-ownership-m07-m12.md`) are also on main. Open: five ownership overlaps and the M05 to M09 migration numbers, which the lead assigns.

## Not verified

- Section HANDOFFs were read, not re-run. Claims inside them about code are theirs; this layer only cites them for ownership and ordering.
- Effort numbers are copied from `docs/POST_V1_PLAN.md`; nothing here re-estimates them.
