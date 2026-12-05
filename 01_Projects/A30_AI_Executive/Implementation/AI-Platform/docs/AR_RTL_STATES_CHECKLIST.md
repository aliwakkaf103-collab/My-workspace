# Rendered AR/EN and empty/error/offline pass (mocked API, 2026-12-04)

Harness: `tools/probes/mock-render.mjs`. It answers every /api/v1 call itself with Playwright, so it needs no login, no credentials and never reaches prod.
Run: `(cd apps/web && npx vite build --outDir /tmp/mockdist)`, serve `/tmp/mockdist` on port 4173, then
`QA_BASE_URL=http://127.0.0.1:4173 [WIDTHS=390] node tools/probes/mock-render.mjs empty|error|offline`.
Per screen it records horizontal overflow, html dir/lang, Latin words in Arabic text, and a screenshot (390 px). Mock data is empty lists and a minimal user, so populated-row layouts are NOT covered.

The 18 sidebar screens (AR nav labels from `apps/web/src/i18n/translations.ts`, `nav*` keys): لوحة المعلومات، مساحتي، إدارة المشاريع، المحادثات، المهام والتخطيط، الوكلاء، الذاكرة طويلة الأمد، المستندات والمعرفة، الأدوات والموافقات، الميزانيات والتكلفة، سجل التدقيق، الإشعارات، الأجهزة والتكاملات، إعدادات الحساب، اللغة والمظهر، شرح استخدام التطبيق، المساعدة والدعم، الأمن الدفاعي (SOC).

## Results (branch b7/ar-rtl-audit)
| Mode | Width | Languages | Result |
|---|---|---|---|
| empty (all 18 sidebar screens) | 390 and 1280 | AR, EN | 0 horizontal overflow, dir=rtl on every AR screen, dir=ltr on EN. No page errors |
| error (every API call 500) | 390 | AR, EN | FOUND: boot showed the plain login form with no message (a 5xx on /me dropped a signed-in user to login). Fixed: now shows the boot-retry card — `offlineRetry` ("Unable to reach server. Check connection and retry." / "تعذر الاتصال بالخادم. تحقق من الشبكة وأعد المحاولة.") with `retryLoad` ("Try again" / "إعادة المحاولة"). Checked after fix |
| full (12 rows per list, long AR/EN names, 90-char unbroken emails) | 390 and 1280 (1280 before the CSS fix only) | AR, EN | FOUND: long unbroken strings were clipped at the card edge (Memory, Tasks, Projects, Documents). FOUND: brand "A30" in the 390 px header was ellipsized to "A..." while a long project name kept its width. Both fixed (see below). 0 overflow after |
| offline (after boot) | 390 | AR, EN | offline banner shows (`offlineBanner`: "ما في اتصال بالإنترنت. رح تتحدّث البيانات أول ما يرجع الاتصال."), screens show the load-failed card (`chunkLoadFailed`: "Could not load this screen. Check your connection and retry." / "تعذّر تحميل هالشاشة. تأكد من الإنترنت وأعد المحاولة."), 0 overflow |

Eyeballed screenshots: AR Tasks, Memory, SOC, Budgets (empty), AR+EN boot retry, AR Memory offline, EN My Space offline. No RTL layout bug seen. Not eyeballed: the other 14 screens (automated checks only).

## Visible items, not changed
- Header at 390 px shows a truncated project selector ("لا توجد ..." / "No pr...") next to a clipped "0..." / "A..." chip. Mock has no projects, so confirm on real data. The quoted strings are the start of `noProjects` ("لا توجد مشاريع بعد. أنشئ مشروعًا للبدء." / "No projects yet. Create a project to get started.").
- Latin in Arabic screens: DOCX (documents), MITRE ATT&CK and env var names LOCKDOWN_ALLOWED_EMAILS (SOC). Technical identifiers, left as is.
- AR task prompt placeholder: decided, no longer open. `promptPlaceholder` in AR is "اكتب أمرًا باللغة الطبيعية ليحلّله المخطّط..." — المخطّط, no Latin "Planner" — and `apps/web/src/i18n/arCopy.test.ts` guards it (fails if "Planner" reappears).
- Open wording question for the lead (not changed here): the AR boot-retry string `offlineRetry` ("تعذر الاتصال بالخادم. تحقق من الشبكة وأعد المحاولة.") reads MSA, while the offline banner `offlineBanner` on the same screens is Levantine ("ما في اتصال..."). Main app voice is Levantine; confirm whether `offlineRetry` should be reworded to match, or left as is.

## Not covered
Populated rows, long Arabic names wrapping inside table cards, Chrome 83 flex-gap spacing (see docs/AR_RTL_AUDIT_2026-12-04.md), real-device checks, dark theme, and loading/boot states (`loadingSession` "جاري التحقق من الجلسة...", `loadingData` "جاري تحميل البيانات...") — no mode in this pass exercises the loading state, so its RTL rendering at 390 px is unverified.

## Fixes from the populated pass (apps/web/src/styles/global.css, placed before the W09 block, which must stay last)
1. `.main-content { overflow-wrap: anywhere }` so emails, URLs, identifiers and file names wrap inside cards (inherited, one rule). Buttons, selects, inputs and th keep normal breaking, because the first try split the "Search" button into two lines.
2. At 480 px and below `.topbar-brand` no longer shrinks, so "A30" stays whole and the project pill is the flexible part.
Mock artifacts not confirmed on real data: a literal "undefined" badge on Memory rows (the mock lacks the field the badge reads; worth checking that real rows always carry it), and a reversed ".pdf" tail on Arabic file names in Documents (standard bidi behaviour, not changed).
Harness: `mock-render.mjs full` also reports elements that escape the viewport.

## Dark theme and dialogs (mocked API)
- Dark theme (`THEME=night mock-render.mjs full`, 390 px, 18 screens AR+EN): 0 text elements under WCAG AA by script (4.5, or 3 for large text), same as day theme. Skipped by design: disabled controls and elements on gradient backgrounds (night primary buttons use a gold gradient with dark text, which the script cannot measure). Eyeballed AR Dashboard, Approvals, SOC and EN Notifications in night: readable, no clipped text.
- Dialogs (`tools/probes/mock-dialogs.mjs`, 390 px, AR+EN): drawer, command palette and shortcuts overlay all have role=dialog and aria-modal=true, take focus inside, keep 25 Tab presses inside, close on Escape. The drawer returns focus to the Menu button and opens from the right edge in AR (x=118, w=272 of 390), left edge in EN. The user menu is role=menu, closes on Escape and returns focus to its trigger. 38 of 38 checks pass.
- Not covered: confirm dialogs that need data rows (bulk approve, document delete), focus return for palette and shortcuts (not asserted), screen-reader announcements.
- Many "undefined" labels in the full-mode screenshots (Approvals rows, onboarding "done of 12") come from the mock not knowing the real field names; not treated as app bugs.

## Review notes (2026-12-05)

Links second pass (task 185, branch muse/p3-ar-rtl-states-checklist). Base: main 3211453d5c753d526fcda68ad92e732c86bda4cf. Every path named in this file was fetched live from main and exists; no plainly wrong path was found. Three bare file names were qualified in place with their repo-relative paths (unique matches): `global.css` -> `apps/web/src/styles/global.css`, `arCopy.test.ts` -> `apps/web/src/i18n/arCopy.test.ts`, `mock-dialogs.mjs` -> `tools/probes/mock-dialogs.mjs`.

Verified live (raw.githubusercontent.com, main):
- `tools/probes/mock-render.mjs` (110 lines) — supports modes empty/error/offline/full, `WIDTHS`, `THEME`, `QA_BASE_URL`; its header shows the same `vite build --outDir /tmp/mockdist` + port 4173 run lines as this file.
- `tools/probes/mock-dialogs.mjs` (58 lines) — asserts role=dialog + aria-modal=true, focus in/out, Tab containment, Escape close, RTL edge.
- `apps/web/src/i18n/translations.ts` (1974 lines) — keys `offlineRetry`, `retryLoad`, `offlineBanner`, `chunkLoadFailed`, `loadingSession`, `loadingData`, `noProjects`, `promptPlaceholder` each present twice (AR + EN). 24 unique `nav*` keys: the 18 sidebar screens plus `navChatHistory`, `navGroupKnowledge`, `navGroupMain`, `navGroupSystem`, `navGroupWork`, `navAria` (group labels / aria / history), so the "18 sidebar screens" count stands.
- `apps/web/src/styles/global.css` (2840 lines) — `.main-content { overflow-wrap: anywhere }` at line 2583 and the 480 px `.topbar-brand` no-shrink rule (`flex: 0 0 auto`, line 2596) are both before the W09 block (line 2787), as this file states.
- `docs/AR_RTL_AUDIT_2026-12-04.md` exists. `apps/web` exists (`package.json`, `vite.config.ts`, `src/main.tsx`, `src/App.tsx` all 200). No external URLs are named; `http://127.0.0.1:4173` is the local harness address and matches the harness header.

Open (for the lead, not changed here):
- W09 "must stay last" has drifted: in current main the W09 block (lines 2787-2836 of `apps/web/src/styles/global.css`) is followed by a `.hit44` tap-target rule with its comment at the end of the file (2840 lines), so W09 is no longer literally last. The two fixes from this file are still before W09; confirm whether the `.hit44` rule after W09 is intentional or the "keep this block last" instruction needs rewording.
- Quoted `offlineRetry` differs from live `apps/web/src/i18n/translations.ts` at base 51f45025 (AR line 208, EN line 1196): this file quotes AR "تعذر الاتصال بالخادم. تحقق من الشبكة وأعد المحاولة." / EN "Unable to reach server. Check connection and retry.", while live is AR "تعذّر الاتصال بالخادم. تحقّق من الشبكة وأعد المحاولة." / EN "Unable to reach the server. Check connection and retry." (shadda on تعذّر/تحقّق, "the" in EN). Not changed here: the quoted form may be what the string was at the 2026-12-04 pass (branch b7/ar-rtl-audit) and later fixed by a copy pass, or a transcription slip — confirm which before editing. The other seven quoted keys (`offlineBanner`, `chunkLoadFailed`, `loadingSession`, `loadingData`, `noProjects`, `promptPlaceholder`, `retryLoad`) match live exactly, and all 18 nav labels match the `nav*` AR values in `translations.ts` at this base.
