# `scripts/coldstart_probe.py`

Measures the cold-start time of the free-tier API with two requests.

## What it does

Does a GET, then a second GET (`probe`, `coldstart_probe.py:43`), timing each (`timed_get`, `:25`). `classify` (`:33`) marks the first request cold when it took at least 8 s (`COLD_THRESHOLD_S`, `:22`) and more than twice the second. It reports the penalty in seconds. It is not a keepalive (`:10-11`).

## Usage

```
python scripts/coldstart_probe.py [URL] [--json]
```

## Arguments

- `URL` (optional): default `https://a30-ai-platform-api.onrender.com/api/v1/livez` (`:21`) — that Render default is suspended; pass `https://a30-ai-executive.pages.dev/api/v1/livez` today.
- `--json`: print indented JSON instead of a dict repr (`:52`).

## Exit codes

- `0`: both responses were HTTP 200 (`:53`).
- `1`: any other status. A network error or timeout (90 s per request, `:25`) raises and exits non-zero with a traceback.

## Reads

- Two unauthenticated GETs to the URL; reads the first 256 bytes of each (`:29`).

## Writes

Stdout only.

## Called by

- Manual. `docs/OPERATOR_RUNBOOK.md` lists it under the ready-made scripts.
- `docs/BACKLOG.md` item B124 proposes a weekly CI run (not wired).
- Test: `tests/unit/test_coldstart_probe_h03.py`.

Citations are `file:line` against this tree; line numbers drift, so search for the named function if one has moved.
