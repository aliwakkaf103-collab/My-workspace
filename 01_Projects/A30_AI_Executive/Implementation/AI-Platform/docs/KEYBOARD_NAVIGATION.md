# Keyboard navigation (W10)

## Sidebar (`SidebarNav`)
- Every item is a native `<button>`; all are Tab stops (no roving tabindex), so Tab / Shift+Tab walk the items in DOM order.
- ArrowDown / ArrowUp move focus to the next / previous item and wrap at the ends. Home / End jump to the first / last item.
- Enter or Space activates the focused item (native button behaviour). Ctrl/Alt/Meta + arrows are ignored.
- Mobile drawer: focus is trapped while open, Tab wraps, focus returns to the menu button on close (`useFocusTrap`).
- Logic: `nextNavIndex` in `apps/web/src/components/keys.ts`; tests: `apps/web/tests/unit/sidebar-keyboard-nav.test.tsx`.

## Command palette (قائمة الأوامر)
- Open with Ctrl+K (Cmd+K on macOS) on any screen; the same shortcut toggles it closed. There is no visible opener button — the palette is keyboard-only. The string `w8PaletteOpen` ("افتح قائمة الأوامر") exists in `translations.ts` but no component renders it.
- While a chat search box has focus, Ctrl/Cmd+K stays with chat search; Ctrl/Cmd+Shift+K always opens the palette.
- Type to filter commands by their visible label (case-insensitive substring match); an empty query shows every command. The dialog is labelled with the palette title (`w8PaletteTitle`, "روح على") and shows the hint `w8PaletteHint` ("Enter للفتح، Esc للإغلاق").
- ArrowDown / ArrowUp move the active command and wrap at the ends. Enter runs the active command; Esc closes the palette. Typing a query resets the active item to the first match.
- Focus is trapped while open and moves to the input; on close it returns to the element that had focus when the palette opened (`useFocusTrap`). During IME composition, Enter confirms the candidate text instead of running a command; Esc still closes the palette even mid-composition, because `useFocusTrap` has no composition guard (unlike `isEscapeDismiss` in `keys.ts`).
- Logic: `isPaletteKey` and `CommandPalette` in `apps/web/src/wave8/CommandPalette.tsx` (Wave 8).

## Data tables
- Tables are native `<table>` with `<th scope="col">`; they are not a grid widget. Arrow keys are not intercepted, so they scroll the `.table-wrap` container as the browser does.
- Tab moves through the interactive controls inside rows (buttons, links) in DOM order. Table cells themselves are not tab stops.

## Review notes (2026-12-05)

Second pass, claims checked against code at main `3211453d`:

- Sidebar buttons / no roving tabindex — confirmed: `SidebarNav` renders native `<button class="nav-item">` items and `onNavKeyDown` queries `button.nav-item`; no `tabIndex` is set (`apps/web/src/components/chrome.tsx`, `SidebarNav`).
- Sidebar arrows wrap, Home/End jump, Ctrl/Alt/Meta ignored — confirmed: `nextNavIndex` in `apps/web/src/components/keys.ts` (modulo wrap; returns `null` on modified presses; `Home` → 0, `End` → count − 1). Tests in `apps/web/tests/unit/sidebar-keyboard-nav.test.tsx`.
- Mobile drawer focus trap and return — confirmed: `useFocusTrap(open, () => asideRef.current, onClose, ".drawer-head .icon-btn")` in `chrome.tsx`; `useFocusTrap` in `apps/web/src/components/focus.ts` moves focus into the container on open, wraps Tab via `nextTrapTarget`, and restores focus to the opener on close (falling back to `#main-content`).
- Palette Ctrl/Cmd+K toggle — confirmed: `setOpen((v) => !v)` in the window keydown handler in `apps/web/src/wave8/CommandPalette.tsx`; `isPaletteKey` requires Ctrl or Meta, key "k", no Alt.
- Palette chat-search exception — confirmed: `isPaletteKey` returns false when the event target is inside `[data-chat-search]` unless Shift is held; `data-chat-search="true"` is set on the chat search boxes in `apps/web/src/screens/ConversationsScreen.tsx` (lines 1417, 1575).
- Palette filter — confirmed: `filterCommands` in `CommandPalette.tsx` is a case-insensitive substring match on the visible label; an empty query returns every command.
- Palette strings — confirmed in `apps/web/src/i18n/translations.ts`: `w8PaletteTitle` "روح على", `w8PaletteHint` "Enter للفتح، Esc للإغلاق". Fixed in this pass: `w8PaletteOpen` ("افتح قائمة الأوامر") is defined in `translations.ts` but referenced by no component — there is no opener button; the palette is keyboard-only. The doc now says so instead of calling it "the opener label".
- Palette focus return — corrected in this pass: `useFocusTrap` returns focus to whatever element was focused when the palette opened, not to a dedicated opener button.
- Palette IME behaviour — confirmed for Enter (`onKeyDown` returns early when `isComposing` or `keyCode === 229`); corrected in this pass: Esc still closes the palette mid-composition, because the Escape branch in `useFocusTrap` (`apps/web/src/components/focus.ts`) checks only `event.key === "Escape"` and has no composition guard, unlike `isEscapeDismiss` in `keys.ts`, which is meant to let Esc cancel the candidate list only.
- Palette arrows / Enter / query reset — confirmed: ArrowDown/ArrowUp use modulo wrap over the filtered rows, Enter runs `choose(index)`, and `onChange` calls `setActive(0)` (`CommandPalette.tsx`).
- Tables — confirmed: native `<table>` with `<th scope="col">` in `apps/web/src/screens/KnowledgeAndGovernanceScreens.tsx` and `apps/web/src/screens/DeviceCommandsPanel.tsx`; `.table-wrap` has `overflow-x: auto` (`apps/web/src/styles/global.css`); no keydown handler intercepts arrow keys on tables and no `tabIndex` is set on table cells.
- Paths — corrected in this pass: the Logic lines used `src/...` and `tests/...` shorthand; the repo-relative paths are `apps/web/src/...` and `apps/web/tests/unit/sidebar-keyboard-nav.test.tsx`.
