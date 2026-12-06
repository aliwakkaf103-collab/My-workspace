# `scripts/live_probe_unauth.py`

Probes deployed routes without credentials and checks they answer as gated.

## What it does

Sends one request per entry in `ROUTES` (`live_probe_unauth.py:23-53`): method, path, empty JSON body for POST/PUT/PATCH (`hit`, `:56`). Protected routes should answer 401 before any handler runs, so nothing is written (`:3-6`). One route, `GET /api/v1/public/status`, should answer 200 (`:52`). It waits 0.4 s between requests (`:81`). It proves a route is deployed and gated, not that it works for a signed-in user.

## Usage

```
python3 scripts/live_probe_unauth.py https://a30-ai-platform-api.onrender.com [--json out.json]
```

## Arguments

- First positional (required): base URL; a trailing slash is stripped (`:69`). Omitting it raises `IndexError`.
- `--json PATH`: also write the result rows to PATH (`:82-83`).

## Exit codes

- `0`: every route returned an expected status (`:84`).
- `1`: at least one route did not.

## Reads

- The route list in the script (Waves 5-8) and the live responses.

## Writes

Stdout; the optional JSON file.

## Called by

- Manual. Results recorded in `../../../../../../../03_Archive/A30_AI_Executive/docs-history/PROBE_wave5_8_2026-12-04.md`.
- No unit test imports this script.

## Notes

The route list is a fixed snapshot. A route added later is not probed until it is added to `ROUTES`. Free-tier cold starts can time out the first request (60 s timeout, status 0).

Citations are `file:line` against this tree; line numbers drift, so search for the named function if one has moved.
