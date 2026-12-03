# Keyboard navigation (W10)

## Sidebar (`SidebarNav`)
- Every item is a native `<button>`; all are Tab stops (no roving tabindex), so Tab / Shift+Tab walk the items in DOM order.
- ArrowDown / ArrowUp move focus to the next / previous item and wrap at the ends. Home / End jump to the first / last item.
- Enter or Space activates the focused item (native button behaviour). Ctrl/Alt/Meta + arrows are ignored.
- Mobile drawer: focus is trapped while open, Tab wraps, focus returns to the menu button on close (`useFocusTrap`).
- Logic: `nextNavIndex` in `src/components/keys.ts`; tests: `tests/unit/sidebar-keyboard-nav.test.tsx`.

## Data tables
- Tables are native `<table>` with `<th scope="col">`; they are not a grid widget. Arrow keys are not intercepted, so they scroll the `.table-wrap` container as the browser does.
- Tab moves through the interactive controls inside rows (buttons, links) in DOM order. Table cells themselves are not tab stops.
