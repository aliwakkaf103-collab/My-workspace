# ConversationsScreen

Developer page for `apps/web/src/screens/ConversationsScreen.tsx`
(1,711 lines at base `64bee44`). The screen is the chat UI: the
conversation list and, inside one conversation, the message thread with
its composer. It is the main screen Ali talks to A30 through.

## What the screen shows

`ConversationsScreen` (`ConversationsScreen.tsx`, exported function
`ConversationsScreen`) renders two views, switched by its `view` state
(`"chat" | "list"`):

- **List view** — the conversation list for one project. Each row shows
  the title, a preview of the last message (or a saved draft, prefixed
  with `draftPrefix`), a relative time (`relativeTime` from
  `CoreScreens`), an unread-count badge (capped at `9+`), and a pin
  marker (`📌`, labelled `pinnedConv`) when pinned. Rows are sorted
  pinned-first by `sortPinnedFirst` (`conversationsMemo`). A row menu
  (`rowMenu`) offers pin/unpin (`pinConv` / `unpinConv`), rename
  (`renameConv`) and delete (`delete`, behind a `ConfirmDialog` with
  `confirmSensitiveTitle` / `confirmDeleteMsg`). An empty list shows
  `EmptyState` with `noConversations`; while loading it shows
  `SkeletonList`. The `+ newChat` button starts a new chat.
- **Chat view** — the message thread for the selected conversation plus
  the composer. The header shows the conversation title (the title
  itself is the back control — no separate "back" word, per the
  2026-12-05 note in the code), a rename pencil, copy/download
  transcript buttons (`copyTranscript`, `downloadTranscript`), server
  export buttons (`exportConvMd`, `exportConvJson`), and a phone-only
  overflow menu (`convMoreActions`) holding in-conversation search,
  rename and a `share` submenu (copy, download, MD export, JSON
  export, `makeSkill`). A `makeSkill` button also sits in its own row
  when `onMakeSkill` is provided.
- **Messages** — bubbles with a sender label (`senderYou` /
  `senderA30`), auto-linked URLs (`Linkified`), day dividers
  (`dayLabel`: `dayToday` / `dayYesterday`, otherwise weekday + date),
  an unread divider (`unreadMessages`), a 24-hour clock under each
  bubble (`bubbleTime`; tapping it toggles the full date+time via
  `toggleFullTime` / `bubbleFullTime`), and per-bubble actions
  (`MessageActions`: copy `copyMessage`, retry `retrySend` and dismiss
  `dismissFailed` for failed sends). Bubbles over 600 characters
  (`LONG_MSG_CHARS`) collapse with `showMore` / `showLess`. Agent
  messages get a TTS play button (`TtsPlayButton`) and, when the
  message carries grounding sources, a collapsible sources list
  (`MessageSources`, `sourcesLabel`, `sourceDoc` / `sourceMemory`).
  While sending, a typing indicator (`typingDots`) and, after 12 s, a
  `WakingHint` show. A failed send parks as a retryable bubble
  (`sendFailed`, `FailedSendActions`).
- **Composer** — attach button (`AttachButton`), voice recorder
  (`VoiceRecorderButton`; a voice-filled draft marks the send as
  voice, so the reply autoplays TTS), a textarea (auto-grows to 5
  lines / 122 px, Enter sends, Shift+Enter newline, `messagePlaceholder`
  / `composerHint`), and a send button (`send`). Pasted or dropped
  files become attachments (`AttachmentChips`, `dropFilesHint`);
  images are capped at `MAX_IMAGES_PER_MESSAGE` and
  `MAX_IMAGE_BYTES` (see `attachmentsApi`). Drafts autosave per
  conversation (`readDraft` / `writeDraft` / `removeDraft` from
  `../drafts`, `DRAFT_AUTOSAVE_MS`) and are restored on return.
- **Search** — two searches. The list search is server-side, debounced
  by `SEARCH_DEBOUNCE_MS` (250 ms per `conversationsMemo.test.ts`),
  hitting `GET /conversations/search` and showing hits with highlighted
  snippets (`Highlighted`, `findMarks` from `searchMarks`); when the
  server used its AI fallback the `searchExpanded` badge shows. The
  in-conversation search filters the loaded bubbles client-side
  (`filterMessages`, `searchInConv`, `searchMatches`).
- **Offline / errors** — `OfflineQueue` shows the queued failed send
  while offline (`useOnline`); load failures show `loadMessagesFailed`
  with a `retryLoad` button; API errors surface in a `StateBanner`
  (`dismissBanner`); no project selected shows `selectProjectFirst`.
- **Keyboard** — Ctrl/Cmd+K jumps to search (inside a chat search
  box), `n` starts a new chat outside text fields, Escape backs out
  of the chat to the list. Long-press (touch) or right-click opens a
  row menu or a bubble menu.

### Props

`projectId`, `conversations` (rows with `id`, `title`,
`last_message`, `last_message_at`, `created_at`, `unread_count`,
`pinned`, `last_message_sender`), `onReload`, `startView`
(`"chat" | "list"`, default `"chat"`), `resetKey`, `onViewChange`,
`openRequest` (`{ id, key }`, opens a conversation chosen elsewhere),
`onActiveChat`, `onNewChatRequest`, `onMakeSkill`, `loading`
(default `false`). The conversation list itself is fetched by the
parent — this screen never fetches the list; it only calls
`onReload()` after mutations.

### Exported helpers (unit-testable, in the same file)

`dayLabel`, `isPinned` (treats PG booleans and SQLite `0`/`1` the
same), `bubbleTime`, `bubbleTimeDir`, `bubbleFullTime`,
`MessageActions`, plus the internal `Linkified`, `Highlighted`,
`MessageSources`, `ConvOverflowMenu`.

## API calls

All calls go through `apiFetch` / `apiFetchBlob` from
`../api/client`; the conversation list is **not** fetched here. Base
URL and auth live in `../api/client` — not verified here.

- `POST /skills/from-conversation` — `makeSkill()`: body
  `{ conversation_id }`; the returned draft is handed to
  `setPendingDraft` and `onMakeSkill()` is called.
- `GET /conversations/search?q=…&project_id=…` — debounced list
  search; returns `{ items: SearchHit[], mode }` (`mode` is `"text"`
  or `"text+ai"`).
- `GET /conversations/{id}/messages?limit=100&tail=true[&before=…]`
  — `loadMessages()`: newest-first pages, up to 5 pages, merged
  oldest-first.
- `POST /conversations/{id}/read` — `markRead()`, best-effort; on
  success with `refresh` it calls `onReload()`.
- `POST /conversations` — `postMessage()`, create-on-first-message:
  body `{ project_id }`; no title is sent, the AI names it.
- `POST /conversations/{id}/messages` — `postMessage()`: body
  `{ content, attachments }`. A refresh failure after this call is
  not treated as a failed send, so Retry cannot post a duplicate.
- `GET /conversations/{id}/export?format=md|json` —
  `exportConversation()`, via `apiFetchBlob`; the file downloads as
  `conversation-<first-8-of-id>.md|json`. The code comment says the
  server exports the first 2000 messages, own tenant only.
- `POST /conversations/{id}/pin` — `togglePin()`: body `{ pinned }`.
- `PATCH /conversations/{id}` — `submitRename()`: body `{ title }`
  (trimmed, max 200 chars in the input).
- `DELETE /conversations/{id}` — `handleDelete()`; if the deleted
  conversation was open, the screen returns to a fresh draft.

Attachment uploads are not direct `apiFetch` calls in this file:
`uploadChatImage` and `uploadDocumentAttachment` from
`../attachments/attachmentsApi` — their endpoints were not read here
(see Review notes).

## Translation keys

The screen reads strings through `useI18n()` (`../i18n/I18nContext`)
and types them as `TranslationKey` from
`../i18n/translations`. Every key below was checked against
`apps/web/src/i18n/translations.ts` at base `64bee44` and exists in
both the `ar` and `en` tables (`TranslationKey` is
`keyof typeof TRANSLATIONS.ar`).

## Review notes (2026-12-05)

- Translation keys used by this screen (71, all present in
  `translations.ts` at base `64bee44`):
  `attachmentEmpty`, `attachmentTooLarge`, `attachmentTooManyImages`,
  `attachmentUnsupported`, `back`, `cancel`, `clearSearch`,
  `composerHint`, `confirm`, `confirmDeleteMsg`,
  `confirmSensitiveTitle`, `convMoreActions`, `copiedMsg`,
  `copyFailedMsg`, `copyMessage`, `copyTranscript`, `dayToday`,
  `dayYesterday`, `delete`, `dismissBanner`, `dismissFailed`,
  `downloadTranscript`, `draftBadge`, `draftPrefix`, `dropFilesHint`,
  `exportConvJson`, `exportConvMd`, `exportFailed`,
  `loadMessagesFailed`, `loadingData`, `makeSkill`, `makeSkillBusy`,
  `messageActions`, `messageLog`, `messagePlaceholder`, `newChat`,
  `newMessagesBelow`, `noConversations`, `noResults`, `pinConv`,
  `pinnedConv`, `renameConv`, `retryLoad`, `retrySend`, `rowMenu`,
  `save`, `scrollToLatest`, `searchConvs`, `searchExpanded`,
  `searchInConv`, `searchMatches`, `selectProjectFirst`, `send`,
  `sendFailed`, `senderA30`, `senderYou`, `share`, `showLess`,
  `showMore`, `sourceDoc`, `sourceMemory`, `sourcesLabel`,
  `startChatHint`, `toggleFullTime`, `typingDots`, `unpinConv`,
  `unreadLabel`, `unreadMessages`, `youPrefix`.
  Spot-checked values: `send` is "إرسال" / "Send", `newChat` is
  "محادثة جديدة" / "New chat", `messagePlaceholder` is
  "اكتب رسالتك هنا..." / "Type your message...". Note
  `attachmentEmpty` is only reached through the ternary in
  `addAttachmentFiles` (`precheck === "empty" ? "attachmentEmpty" :
  "attachmentTooLarge"`), not a direct `t("attachmentEmpty")` call.
- Tests covering this screen (from the `apps/web/src/screens/`
  directory listing at base `64bee44`; no dedicated
  `ConversationsScreen.test.tsx` exists):
  - `conversationsA11y.test.tsx` — imports the screen as raw source;
    checks every `type="search"` input carries an `aria-label` and
    that rename inputs keep accessible names.
  - `conversationsMemo.test.ts` — imports the screen as raw source;
    checks the search debounce is 250 ms and used via the constant,
    that the list sort and filtered messages are memoized, and that
    the screen has no focus/visibility/pageshow listener.
  - `messageActions.test.tsx` — renders the exported `MessageActions`
    component (jsdom) and counts `useI18n` renders.
  - `offlineQueueB083.test.tsx` — renders `ConversationsScreen`
    itself (`startView="chat"`, empty conversations).
  - `convTitleTruncateB006.test.ts` — reads the screen file from
    disk and checks title truncation.
  - `webQuickWinsB7.test.tsx` — imports the screen as raw source.
  - `lazyScreens.test.ts` — asserts `ConversationsScreen` is among
    the lazily loaded screen modules.
  - `searchMarks.test.ts` and `chunkSplit.test.ts` cover helpers the
    screen uses (`findMarks`, chunking) but do not import the screen.
  - Test results were not run here; nothing above claims the tests
    pass.
- Not verified: the API base URL and auth (in `../api/client`, not
  read); the endpoints used by `uploadChatImage` /
  `uploadDocumentAttachment` (`../attachments/attachmentsApi`, not
  read); the server side of every endpoint above (request/response
  shapes are as the client code assumes them); whether the parent
  passes `onMakeSkill` / `onNewChatRequest` (both are optional
  callbacks); the exact Arabic/English wording of keys other than the
  three spot-checked above; test results (not run).
- Open items for the lead: none from this page — the screen matches
  its code at base `64bee44`. If the lead wants the page to also cover
  the parent wiring (where `ConversationsScreen` is mounted and where
  the conversation list is fetched), that is a follow-up task; it was
  out of scope here.
