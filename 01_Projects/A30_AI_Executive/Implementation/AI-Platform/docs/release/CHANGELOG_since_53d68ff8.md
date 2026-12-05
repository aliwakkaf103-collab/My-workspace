# Changelog since 53d68ff8 (2026-12-05, newest first)

Source: `git log 53d68ff8..main`, main at 661cafbe. One line per user-visible change; CI-only commits are grouped at the end. Dates are commit times (+03).

## Web app
- 01:10 Soon badge sits inline beside the control, never over reply text (64cbccf2).
- 01:09 Chat rows nest under the "Chat history" drawer item with an inline "show more"; output actions are grouped under one "Share" entry in the thread menu (6df76303).
- 00:49 Forced, centered "new update" dialog; the app checks for a new build every time it is reopened (2f7507d6).
- 00:49 Chat header keeps only the title, the back control and one overflow menu; in-chat search moved into that menu (0d1b40e0).
- 00:46 Drawer and header titles align to the inline start in Arabic (0e8e1b6d).
- 00:41 Drawer has three rows, header merge, and chats get an automatic title after 5 messages (web and API, 40583978).
- 00:41 "قريبًا / Soon" markers on features that do not work end to end (listen to reply, print page, phone commands, skill gallery) (5d2a2f39).
- Earlier in this range: auto-update on new deploy, help and refresh buttons hidden on the phone top bar (53d68ff8); memory three-dots menu opens upward near the bottom bar (42a6fe6f); memory actions moved into an overflow menu and duplicate brand hidden on phone (dd5946f6).

## Tests and guards
- Arabic/English translation parity guard and a render test for the listen button label (d788cf34).
- Focus retry counter resets after exhaustion; malformed onboarding steps and skill-foundry items are tolerated (a39a1388).

## CI only (no app change)
- Android smoke now checks: nested chat-history drawer, thread overflow menu, simulated update dialog, scrolled drawer rows, RTL thread title, night-theme menu text contrast, memory menu selectors (c65eea56, 3afeb9c9, 8a2eccbc, 661cafbe and others). Smoke artifacts are kept 1 day because screenshots show qa account data.

Not in this list: anything not merged to main. The in-app "what's new" page (`apps/web/src/subscriber/changelog.ts`) still has only the 2026-12-03 entry.

## Review notes (2026-12-05)

- Typo/clarity fixes in this pass: "on main 661cafbe" -> "main at 661cafbe"; "Earlier in the window" -> "Earlier in this range"; "night-theme menu contrast" -> "night-theme menu text contrast" (matches commit c65eea56, "night-theme menu text contrast check"). No entries, commit ids or dates changed.
- Checked live: every entry's wording was compared with its commit title on GitHub (64cbccf2, 6df76303, 2f7507d6, 0d1b40e0, 0e8e1b6d, 40583978, 5d2a2f39, 53d68ff8, 42a6fe6f, dd5946f6, d788cf34, a39a1388, c65eea56, 3afeb9c9, 8a2eccbc, 661cafbe) — all 16 exist and match. The "kept 1 day because screenshots show qa account data" line matches commit c65eea56.
- Checked live: `apps/web/src/subscriber/changelog.ts` still has only the 2026-12-03 entry — the closing line is correct.
- Arabic: the only Arabic in this file is "قريبًا" (tanwin-then-alef ًا, correct per apps/web/src/i18n/arCopy.test.ts); no "اً" appears. No Arabic wording changed.
- Open: "header merge" / "Drawer has three rows" (00:41, 40583978) is vague but mirrors the commit title verbatim — lead to confirm plainer wording before rewording.
- Open: "Forced" (00:49, 2f7507d6) mirrors the commit title ("forced centered update modal"); not verified whether the dialog is non-dismissible — confirm before rewording to "non-dismissible".
- Open: entry times (01:10-00:41, +03) were not independently verified — GitHub API returned 403 rate-limited and the fetched commit pages exposed no parseable commit timestamps; times left unchanged.
- Open: "memory menu selectors" in the CI list is not tied to one named commit (covered by "and others"); left unchanged.
- Links second pass (2026-12-05, task 216): no URLs in this file; the only file path named is `apps/web/src/subscriber/changelog.ts` — fetched live from main, HTTP 200, still only the 2026-12-03 entry, so the closing line is correct. Range commits 53d68ff8 and 661cafbe and spot-checked 64cbccf2 resolve on GitHub (HTTP 200). `apps/web/src/i18n/arCopy.test.ts` (cited in the Arabic note) also exists on main (HTTP 200). No path was wrong; nothing undecidable.
