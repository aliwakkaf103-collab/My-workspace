# Rendered AR/EN and empty/error/offline pass (mocked API, 2026-12-04)

Harness: `tools/probes/mock-render.mjs`. It answers every /api/v1 call itself with Playwright, so it needs no login, no credentials and never reaches prod.
Run: `(cd apps/web && npx vite build --outDir /tmp/mockdist)`, serve `/tmp/mockdist` on port 4173, then
`QA_BASE_URL=http://127.0.0.1:4173 [WIDTHS=390] node tools/probes/mock-render.mjs empty|error|offline`.
Per screen it records horizontal overflow, html dir/lang, Latin words in Arabic text, and a screenshot (390 px). Mock data is empty lists and a minimal user, so populated-row layouts are NOT covered.

## Results (branch b7/ar-rtl-audit)
| Mode | Width | Languages | Result |
|---|---|---|---|
| empty (all 18 sidebar screens) | 390 and 1280 | AR, EN | 0 horizontal overflow, dir=rtl on every AR screen, dir=ltr on EN. No page errors |
| error (every API call 500) | 390 | AR, EN | FOUND: boot showed the plain login form with no message (a 5xx on /me dropped a signed-in user to login). Fixed: now shows the "Can't reach the server / Try again" card. Checked after fix |
| offline (after boot) | 390 | AR, EN | offline banner shows, screens show "Could not load this screen ... Retry" card, 0 overflow |

Eyeballed screenshots: AR Tasks, Memory, SOC, Budgets (empty), AR+EN boot retry, AR Memory offline, EN My Space offline. No RTL layout bug seen. Not eyeballed: the other 14 screens (automated checks only).

## Visible items, not changed
- Header at 390 px shows a truncated project selector ("لا توجد ..." / "No pr...") next to a clipped "0..." / "A..." chip. Mock has no projects, so confirm on real data.
- Latin in Arabic screens: DOCX (documents), MITRE ATT&CK and env var names LOCKDOWN_ALLOWED_EMAILS (SOC). Technical identifiers, left as is.
- AR "Planner" in the task prompt placeholder: wording decision for Ali.

## Not covered
Populated rows, long Arabic names wrapping inside table cards, Chrome 83 flex-gap spacing (see docs/AR_RTL_AUDIT_2026-12-04.md), real-device checks, dark theme.
