# AR Empty States Audit

Audit of every `empty*` / `*Empty` Arabic string in
`apps/web/src/i18n/translations.ts` (live `main`, commit `8410fbe2`),
checked for one voice per screen under the decided rule:

- **Main app voice: Levantine** (`ما في … لسا`).
- **Subscriber panels: MSA** (`لا توجد / لا يوجد … بعد`).
- One Arabic term per concept; tanwin-then-alef (`ًا`), never `اً`;
  `sfStep2` deliberately has no `(manifest)` (see `arCopy.test.ts`).

Scope: 38 Arabic keys matching `empty*` / `*Empty` (ar side, lines 33–959).
`w8CiReasonBlankName` (`"name is empty"`, en side only) is not an
empty-state string and is out of scope. No `اً` occurs anywhere in
`translations.ts` (0 matches), so the tanwin rule already holds.

## Result

| Group | Keys | Voice | Verdict |
|---|---|---|---|
| Main app, dashboard/home | `emptyTasks`, `emptyUsage`, `emptyAudit`, `emptyActivity`, `emptyChart`, `emptyInstances`, `emptyAgentCatalog`, `emptyMemory`, `emptyNotifications`, `emptyInvites`, `emptyDevices`, `emptyAssets`, `emptyIncidents` (13) | Levantine | ✅ consistent, no change |
| Main app, tools/docs/Wave 8 | `emptyTools`, `emptyDocuments`, `w8PaletteEmpty`, `w8RiEmpty` (4) | Levantine | ✅ consistent, no change |
| Subscriber panels | `subTasksEmpty`, `subBudgetEmpty`, `subMemoryEmpty`, `contactsEmpty`, `subDocsEmpty`, `subIntegrationsEmpty`, `subNotificationsEmpty`, `subUsageEmpty`, `subAgentsEmpty` (9) | MSA | ✅ consistent, no change |
| Subscriber notifications relevance | `relevanceEmpty` (1) | Levantine ❌ | 🔧 **FIXED — see below** |
| Main-app admin panels (budget / integrations / rules / audit / email log) | `budgetAgentsEmpty`, `integrationsEmpty`, `rulesEmpty`, `auditLogEmpty`, `emailLogEmpty` (5) | MSA | ⚠️ open — see below |
| Device commands | `deviceCommandEmpty` (1) | MSA | ⚠️ open — see below |
| Generic fallback | `emptyState` (1) | MSA | ⚠️ open — see below |
| Skill factory / skill runs | `skillsEmpty`, `skillsEmptyHint`, `skillRunsEmpty` (3) | MSA | ⚠️ open — see below |
| Attachment error | `attachmentEmpty` — `الملف فارغ` (1) | neutral (no dialect marker) | ✅ no change |

## Fix applied (1 key)

- `relevanceEmpty` (line 324): `ما في إشعارات كافية للقياس لسا.`
  → `لا توجد إشعارات كافية للقياس بعد.`
- Why it is a clear fix: the string is rendered only in
  `apps/web/src/subscriber/NotificationRelevancePanel.tsx:32`, which is
  used by `apps/web/src/subscriber/SubscriberNotificationsCenter.tsx:135`
  — a subscriber panel, so the decided voice is MSA. Its sibling empty
  string on the same screen family, `subNotificationsEmpty`, is MSA
  (`لا توجد إشعارات.`). The old string appears nowhere else in the
  fetched files (no static copy in `src/wave8/errorScreenCopy.ts`).
  `notificationRelevance.test.tsx` references
  `TRANSLATIONS.ar.relevanceEmpty` dynamically, so the value change is
  test-safe; no test asserts the old wording.

## Open questions for the lead (not patched — patching the empty string alone would break intra-screen consistency)

1. **Admin panels are uniformly MSA.** `budgetAgentsEmpty`,
   `integrationsEmpty`, `rulesEmpty`, `auditLogEmpty`, `emailLogEmpty`
   sit in blocks whose neighbours are also MSA (`لا توجد حوادث.`,
   `لا توجد محاولات مسجلة منذ إقلاع الخادم.`, `غير متصل`). Either the
   whole admin blocks convert to Levantine, or admin/formal screens
   keep MSA as an accepted exception. Same for `deviceCommandEmpty`:
   the whole device-command block is MSA (`تمت إضافة الأمر إلى قائمة
   الانتظار.`, `لا يوجد إذن لعرض أوامر الجهاز.`).
2. **`emptyState`** (`لا توجد بيانات لعرضها حاليًا.`) is a generic
   fallback; its screen could not be determined from
   `translations.ts` alone. Needs the lead to say where it renders
   before any voice decision.
3. **Skill factory is mixed.** `skillsEmpty` / `skillsEmptyHint`
   (MSA) sit beside Levantine strings (`sfTested: نجح الاختبار. فيك
   تنشر هلق.`, `sfDroppedTools: انشالت أدوات مش مسموحة`). A
   block-level voice decision is needed; `skillRunsEmpty` must NOT
   change regardless — `arCopy.test.ts` asserts its exact value
   (`لا توجد تشغيلات بعد لهذه المهارة.`, gender agreement).
4. **The relevance / notification-prefs block itself mixes voices.**
   `relevanceHint` and `notifPrefsHint` (`اختار أنواع الإشعارات اللي
   بدك توصلك.`) are Levantine, as is `confirmDisconnectIntegrationMsg`
   in the subscriber integrations panel. These are non-empty strings,
   out of this task's scope; a block-level MSA pass for subscriber
   panels is a follow-up, not part of this patch.

## Adjacent observations (out of scope, not patched)

- `noPendingApprovals` (line 61, main dashboard) is MSA
  (`لا توجد موافقات معلقة`) among Levantine empty strings.
- `noResults` / `noConversations` (lines 725, 733) are MSA in
  main-app docs/chat areas. Same question as (1): convert the
  surrounding blocks, or accept MSA for these screens.

## Verification

- `translations.ts` and `arCopy.test.ts` fetched live (HTTP 200) from
  `raw.githubusercontent.com` at `main`/`8410fbe2` before any change;
  `docs/AR_EMPTY_STATES.md` returned HTTP 404, so it is created new
  by this patch.
- `arCopy.test.ts` read first; no test asserts `relevanceEmpty`'s
  wording. No build/test run (per task rules — the lead verifies).
