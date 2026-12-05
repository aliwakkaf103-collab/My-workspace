# App guide screenshot index / فهرس لقطات شرح الاستخدام

One row per app-guide section. Screenshots come from the Android emulator smoke run
(Pixel 5, WebView Chrome 83) against production, then are checked by eye before the
guide references them. Statuses: pending / captured / verified.

All rows are **pending** the first emulator run on the build that includes the new
drawer, the thread-header overflow menu and the update dialog (post-598ec2bf).

| Section id | Screen | File to capture | Status |
|---|---|---|---|
| start | (chrome) | docs/images/app-guide/start.png | pending |
| top_bar | (chrome) | docs/images/app-guide/top_bar.png | pending |
| bottom_bar | (chrome) | docs/images/app-guide/bottom_bar.png | pending |
| drawer | (chrome) | docs/images/app-guide/drawer.png | pending |
| dashboard | dashboard | docs/images/app-guide/dashboard.png | pending |
| chat | conversations | docs/images/app-guide/chat.png | pending |
| history | history | docs/images/app-guide/history.png | pending |
| tasks | tasks | docs/images/app-guide/tasks.png | pending |
| agents | agents | docs/images/app-guide/agents.png | pending |
| projects | projects | docs/images/app-guide/projects.png | pending |
| memory | memory | docs/images/app-guide/memory.png | pending |
| knowledge | knowledge | docs/images/app-guide/knowledge.png | pending |
| tools_approvals | toolsApprovals | docs/images/app-guide/tools_approvals.png | pending |
| budgets | budgets | docs/images/app-guide/budgets.png | pending |
| soc | soc | docs/images/app-guide/soc.png | pending |
| audit | audit | docs/images/app-guide/audit.png | pending |
| notifications | notifications | docs/images/app-guide/notifications.png | pending |
| my_space | mySpace | docs/images/app-guide/my_space.png | pending |
| admin | admin | docs/images/app-guide/admin.png | pending |
| account | account | docs/images/app-guide/account.png | pending |
| preferences | preferences | docs/images/app-guide/preferences.png | pending |
| quick_tools | (chrome) | docs/images/app-guide/quick_tools.png | pending |

Checks before marking a row verified:
- Arabic reads RTL with nothing cut off, on the emulator screen.
- The «قريبًا» badge shows where the guide says soon.
- New-UI rows: drawer expanded «المحادثات», «⋯» overflow menu open, «تحديث جديد» dialog (simulated build).

## Review notes (2026-12-05)

Checked 2026-12-05 against `main`: none of the 22 screenshot files named in
the table exists yet. Each was checked by a raw fetch of
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/docs/images/app-guide/<name>.png`
(all returned HTTP 404), and the `docs/images/app-guide/` directory itself
does not exist (HTTP 404 on its tree page); `docs/images/` currently holds
only `A30_Project_Map.png`. This matches the index: every row is still
`pending` the first emulator run, so no row can be marked captured or
verified until the screenshots are taken.

Missing files (all under `docs/images/app-guide/`, relative to
`01_Projects/A30_AI_Executive/Implementation/AI-Platform/`):

- `start.png`
- `top_bar.png`
- `bottom_bar.png`
- `drawer.png`
- `dashboard.png`
- `chat.png`
- `history.png`
- `tasks.png`
- `agents.png`
- `projects.png`
- `memory.png`
- `knowledge.png`
- `tools_approvals.png`
- `budgets.png`
- `soc.png`
- `audit.png`
- `notifications.png`
- `my_space.png`
- `admin.png`
- `account.png`
- `preferences.png`
- `quick_tools.png`
