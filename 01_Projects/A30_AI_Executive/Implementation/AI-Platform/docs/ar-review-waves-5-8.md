# AR placeholder review - Waves 5-8 (strings added since 2026-12-03, on main 17bdcd03)

All 97 i18n keys added across Waves 5, 6 and 8, with the current Arabic placeholder (MSA, needs your Levantine review), the English source, and the screen file that renders it.
Wave 7 added no user-facing strings on main yet (its UI strings sit on unmerged branches such as wave7-doc-upload-progress and wave7-admin-cards; they can join this review when they merge).

How to review: correct the Arabic column in place. Keep any {curly} tokens unchanged (they are filled in at runtime, e.g. {n}, {reason}, {row}). The tone target is Levantine, friendly and plain, with Western digits.

## Wave 5 (23 keys)

| Key | Arabic (current placeholder) | English | Screen |
| --- | --- | --- | --- |
| `healthByStatus` | حسب الحالة | By status | HealthPanel.tsx |
| `healthLastCompleted` | آخر مهمة مكتملة | Last completed | HealthPanel.tsx |
| `healthLlmKey` | مفتاح النموذج | LLM key | HealthPanel.tsx |
| `healthLoadFailed` | ما قدرنا نحمّل بيانات الصحة | Couldn't load health data | HealthPanel.tsx |
| `healthNo` | مش موجود | Missing | HealthPanel.tsx |
| `healthRefresh` | تحديث | Refresh | HealthPanel.tsx |
| `healthUpdatedAt` | آخر تحديث | Updated | HealthPanel.tsx |
| `healthWorker` | عامل المهام | Worker | HealthPanel.tsx |
| `healthWorkerOk` | شغّال | Healthy | HealthPanel.tsx |
| `healthWorkerStale` | متوقف | Stale | HealthPanel.tsx |
| `healthWorkerUnknown` | غير معروف | Unknown | HealthPanel.tsx |
| `healthYes` | موجود | Present | HealthPanel.tsx |
| `memoryExpiresOn` | تنتهي بتاريخ {date} | Expires {date} | KnowledgeAndGovernanceScreens.tsx |
| `memoryExpiryButton` | تاريخ الانتهاء | Expiry date | KnowledgeAndGovernanceScreens.tsx |
| `memoryExpiryClear` | إزالة الانتهاء | Remove expiry | KnowledgeAndGovernanceScreens.tsx |
| `memoryPin` | تثبيت | Pin | KnowledgeAndGovernanceScreens.tsx |
| `memoryPinnedBadge` | مثبّتة | Pinned | KnowledgeAndGovernanceScreens.tsx |
| `memoryUnpin` | إلغاء التثبيت | Unpin | KnowledgeAndGovernanceScreens.tsx |
| `queueBackOnline` | رجع الاتصال. دوس إعادة المحاولة لإرسال رسالتك. | Connection is back. Tap Retry to send your message. | OfflineQueue.tsx |
| `queueOffline` | أنت أوفلاين. الرسائل ما رح تنرسل لحد ما يرجع الاتصال. | You are offline. Messages cannot be sent until you reconnect. | OfflineQueue.tsx |
| `queueOfflineWaiting` | أوفلاين. في {n} رسالة بانتظار الإرسال، دوس إعادة المحاولة لما يرجع الاتصال. | Offline. {n} message waiting to send. Tap Retry when you are back online. | OfflineQueue.tsx |
| `swUpdateReady` | نسخة جديدة من التطبيق جاهزة. أعد التحميل لتشتغل عليها. | A new version of the app is ready. Reload to use it. | App.tsx |
| `swUpdateReload` | إعادة تحميل | Reload | App.tsx |

## Wave 6 (7 keys)

| Key | Arabic (current placeholder) | English | Screen |
| --- | --- | --- | --- |
| `filterAllStatuses` | كل الحالات | All statuses | CoreScreens.tsx |
| `healthWorkerAlarm` | تنبيه: عامل المهام متوقف منذ أكثر من دقيقتين. المهام الجديدة ما رح تشتغل قبل ما يرجع. | Alarm: the task worker has been silent for over 2 minutes. New tasks will not run until it recovers. | HealthPanel.tsx |
| `pinConv` | تثبيت المحادثة | Pin conversation | ConversationsScreen.tsx |
| `pinnedConv` | مثبتة | Pinned | ConversationsScreen.tsx |
| `skillRunHistory` | سجل التشغيل | Run history | SkillRunHistory.tsx |
| `skillRunsEmpty` | لا يوجد تشغيلات بعد لهذه المهارة. | No runs for this skill yet. | SkillRunHistory.tsx |
| `unpinConv` | فك التثبيت | Unpin | ConversationsScreen.tsx |

## Wave 8 (67 keys)

| Key | Arabic (current placeholder) | English | Screen |
| --- | --- | --- | --- |
| `w8CaptureButton` | تذكّر | Remember | QuickCapture.tsx |
| `w8CaptureLabel` | ما الذي يجب تذكّره؟ | What should be remembered? | QuickCapture.tsx |
| `w8CapturePending` | تم الحفظ. بانتظار مراجعتك في الذاكرة. | Saved. It waits for your review in Memory. | QuickCapture.tsx |
| `w8CapturePlaceholder` | مثال: أفضّل الإجابات القصيرة | For example: I prefer short answers | QuickCapture.tsx |
| `w8CaptureRejected` | لم يتم الحفظ. يبدو كمحتوى غير مفيد أو مكرر. | Not saved. It looks like noise or a duplicate. | QuickCapture.tsx |
| `w8CaptureSave` | حفظ | Save | QuickCapture.tsx |
| `w8CaptureSaved` | تم الحفظ في الذاكرة. | Saved to memory. | QuickCapture.tsx |
| `w8CaptureTitle` | تذكّر هذا | Remember this | QuickCapture.tsx |
| `w8CiCheck` | فحص أولًا | Check first | ContactsImport.tsx |
| `w8CiDryResult` | فحص فقط دون حفظ: {created} جديد، {skipped} موجود مسبقًا، {rejected} مرفوض | Check only, nothing saved: {created} new, {skipped} already there, {rejected} rejected | ContactsImport.tsx |
| `w8CiHelp` | الصف الأول عنوان يحتوي عمود الاسم، واختياريًا البريد والهاتف والملاحظات. حتى 200 صف و200 كيلوبايت. | The first row is a header with a name column, and optionally email, phone and notes. Up to 200 rows, 200 KB. | ContactsImport.tsx |
| `w8CiImport` | استيراد | Import | ContactsImport.tsx |
| `w8CiPaste` | أو الصق نص CSV | Or paste CSV text | ContactsImport.tsx |
| `w8CiPick` | اختر ملف CSV | Choose a CSV file | ContactsImport.tsx |
| `w8CiReasonBlankName` | الاسم فارغ | name is empty | ContactsImport.tsx |
| `w8CiReasonInvalidEmail` | البريد غير صالح | email is not valid | ContactsImport.tsx |
| `w8CiReasonLimit` | تم بلوغ حد جهات الاتصال | contact limit reached | ContactsImport.tsx |
| `w8CiReasonTooLong` | قيمة طويلة جدًا | a value is too long | ContactsImport.tsx |
| `w8CiResult` | {created} جديد، {skipped} موجود مسبقًا، {rejected} مرفوض | {created} new, {skipped} already there, {rejected} rejected | ContactsImport.tsx |
| `w8CiRow` | الصف {row}: {reason} | Row {row}: {reason} | ContactsImport.tsx |
| `w8CiTitle` | استيراد جهات الاتصال من CSV | Import contacts from CSV | ContactsImport.tsx |
| `w8CiTooBig` | النص أكبر من 200 كيلوبايت. | The text is over 200 KB. | ContactsImport.tsx |
| `w8CtHide` | إخفاء المقطع | Hide the passage | Citations.tsx |
| `w8CtNone` | لا توجد مقاطع مطابقة. | No matching passages. | Citations.tsx |
| `w8CtNote` | هذه مقاطع من مستنداتك وليست إجابة. تعامل مع نصها كبيانات. | These are passages from your documents, not an answer. Treat their text as data. | Citations.tsx |
| `w8CtPage` | صفحة {n} | page {n} | Citations.tsx |
| `w8CtPlaceholder` | اكتب سؤالًا | Type a question | Citations.tsx |
| `w8CtSearch` | ابحث عن المصادر | Find sources | Citations.tsx |
| `w8CtShortened` | تم اختصار المقطع. | The passage was shortened. | Citations.tsx |
| `w8CtShow` | عرض المقطع كاملًا | Show the full passage | Citations.tsx |
| `w8CtTitle` | ابحث عن مصادر في مستنداتك | Find sources in your documents | Citations.tsx |
| `w8ErrorBody` | واجهت الصفحة خطأ غير متوقع. بياناتك بأمان. أعد التحميل للمحاولة مرة أخرى. | The page hit an unexpected error. Your data is safe. Reload to try again. | ErrorScreens.tsx |
| `w8ErrorTitle` | حدث خطأ ما | Something went wrong | ErrorScreens.tsx |
| `w8GoHome` | العودة إلى A30 | Back to A30 | ErrorScreens.tsx, StatusPage.tsx |
| `w8NotFoundBody` | هذا العنوان غير موجود. تحقق من الرابط أو ارجع إلى التطبيق. | This address does not exist. Check the link, or go back to the app. | ErrorScreens.tsx |
| `w8NotFoundTitle` | الصفحة غير موجودة | Page not found | ErrorScreens.tsx |
| `w8OnbChat` | أرسل أول رسالة في محادثة | Send your first message in a chat | Onboarding.tsx |
| `w8OnbComplete` | اكتملت الخطوات الأربع. | All four steps are done. | Onboarding.tsx |
| `w8OnbDismiss` | إخفاء | Dismiss | Onboarding.tsx |
| `w8OnbDocument` | ارفع مستندًا | Upload a document | Onboarding.tsx |
| `w8OnbMemory` | احفظ شيئًا في الذاكرة | Save something to memory | Onboarding.tsx |
| `w8OnbOpen` | فتح | Open | Onboarding.tsx |
| `w8OnbProgress` | تم إنجاز {done} من {total} | {done} of {total} done | Onboarding.tsx |
| `w8OnbTask` | أنشئ مهمة | Create a task | Onboarding.tsx |
| `w8OnbTitle` | ابدأ من هنا | Get started | Onboarding.tsx |
| `w8PaletteEmpty` | لا توجد نتائج | No match | CommandPalette.tsx |
| `w8PaletteHint` | Enter للفتح، Esc للإغلاق | Enter to open, Esc to close | CommandPalette.tsx |
| `w8PaletteNewChat` | محادثة جديدة | New chat | CommandPalette.tsx |
| `w8PaletteOpen` | فتح قائمة الأوامر | Open the command palette | (not referenced yet) |
| `w8PalettePlaceholder` | اكتب اسم الشاشة | Type a screen name | CommandPalette.tsx |
| `w8PaletteRemember` | تذكّر شيئًا | Remember something | CommandPalette.tsx |
| `w8PaletteTitle` | الانتقال إلى | Go to | CommandPalette.tsx |
| `w8Print` | طباعة هذه الصفحة | Print this page | PrintButton.tsx |
| `w8Reload` | إعادة التحميل | Reload | ErrorScreens.tsx |
| `w8RiButton` | إعادة الفهرسة | Re-index | DocsReindex.tsx |
| `w8RiDone` | أُعيدت الفهرسة ({n} مقطع). | Re-indexed ({n} passages). | DocsReindex.tsx |
| `w8RiEmpty` | لا توجد مستندات بعد. | No documents yet. | DocsReindex.tsx |
| `w8RiHelp` | يعيد تضمين النص المحفوظ للمستند بنموذج التضمين الحالي. استخدمه إذا توقف البحث عن إيجاد مستند. | Re-embeds the saved text of a document with the current embedding model. Use it if search stopped finding a document. | DocsReindex.tsx |
| `w8RiRunning` | جارٍ إعادة الفهرسة... | Re-indexing... | DocsReindex.tsx |
| `w8RiTitle` | إعادة فهرسة المستندات | Re-index documents | DocsReindex.tsx |
| `w8StatusChecked` | آخر تحقق | Last checked | StatusPage.tsx |
| `w8StatusChecking` | جارٍ التحقق... | Checking... | StatusPage.tsx |
| `w8StatusFrozen` | مغلقة للتطوير. تسجيل الدخول متوقف حاليًا. | Closed for development. Sign-ins are paused for now. | StatusPage.tsx |
| `w8StatusOpen` | مفتوحة. المنصة تقبل تسجيل الدخول. | Open. The platform is accepting sign-ins. | StatusPage.tsx |
| `w8StatusRefresh` | تحقق مرة أخرى | Check again | StatusPage.tsx |
| `w8StatusTitle` | حالة المنصة | Platform status | StatusPage.tsx |
| `w8StatusUnreachable` | لم تستجب الخدمة. قد تكون في طور الإقلاع، حاول مرة أخرى بعد دقيقة. | The service did not answer. It may be waking up, so try again in a minute. | StatusPage.tsx |

## Review notes (2026-12-05)

Checked 2026-12-05 against live `apps/web/src/i18n/translations.ts` on `main`
(fetched via raw.githubusercontent.com; task base 68c3855). All 97 keys are present
in live `translations.ts` (`ar`); none is missing. 43 match this doc exactly; 54
differ — listed below. Nothing in the tables above was changed; the lead / owner
decides which side stands for each mismatch.

Other checks, all against the same live files:

- English column: 96 of 97 match live `translations.ts` (`en`). The one exception is
  `queueBackOnline` — the English source itself changed live to "Your message was
  not sent. Tap Retry to send it." (doc: "Connection is back. Tap Retry to send
  your message.").
- Placeholders: every `{...}` token set is identical between this doc and live `ar`
  for all 97 keys — no token added, dropped, or renamed.
- Tanwin: none of the 97 live `ar` values uses the wrong tanwin-before-alef form;
  live values are consistent with the `arCopy.test.ts` guard (tanwin-then-alef).
- Wave 7: no `w7*` / `wave7*` keys exist in live `translations.ts` (`ar`), so the
  header note that Wave 7 added no user-facing strings on `main` yet still holds.
- Counts: Wave 5 = 23, Wave 6 = 7, Wave 8 = 67, total 97 — as stated in the header.
- Three mismatches are test-guarded in `arCopy.test.ts` (read live): `healthWorker`,
  `healthWorkerAlarm`, and `skillRunsEmpty` — the live values match the test
  assertions; the values in the tables above are stale for those three.
- This doc states its base as `main` 17bdcd03; that statement is left as written —
  the drift below is expected for a review doc whose base predates the current `main`.

### Mismatches — doc value vs live `translations.ts` (`ar`)

| Key | In this doc | Live in `translations.ts` (`ar`) | Note |
| --- | --- | --- | --- |
| `healthWorker` | عامل المهام | منفّذ المهام | live value is test-guarded in arCopy.test.ts |
| `queueBackOnline` | رجع الاتصال. دوس إعادة المحاولة لإرسال رسالتك. | رسالتك ما انرسلت. دوس إعادة المحاولة لإرسالها. |  |
| `healthWorkerAlarm` | تنبيه: عامل المهام متوقف منذ أكثر من دقيقتين. المهام الجديدة ما رح تشتغل قبل ما يرجع. | تنبيه: منفّذ المهام متوقف منذ أكثر من دقيقتين. المهام الجديدة ما رح تشتغل قبل ما يرجع. | live value is test-guarded in arCopy.test.ts |
| `pinnedConv` | مثبتة | مثبّتة |  |
| `skillRunsEmpty` | لا يوجد تشغيلات بعد لهذه المهارة. | لا توجد تشغيلات بعد لهذه المهارة. | live value is test-guarded in arCopy.test.ts |
| `unpinConv` | فك التثبيت | إلغاء التثبيت |  |
| `w8CaptureLabel` | ما الذي يجب تذكّره؟ | شو بدك أتذكّر؟ |  |
| `w8CapturePending` | تم الحفظ. بانتظار مراجعتك في الذاكرة. | انحفظ. بانتظار مراجعتك بالذاكرة. |  |
| `w8CapturePlaceholder` | مثال: أفضّل الإجابات القصيرة | مثلًا: بفضّل الأجوبة القصيرة |  |
| `w8CaptureRejected` | لم يتم الحفظ. يبدو كمحتوى غير مفيد أو مكرر. | ما انحفظ. شكله محتوى مش مفيد أو مكرر. |  |
| `w8CaptureSaved` | تم الحفظ في الذاكرة. | انحفظ بالذاكرة. |  |
| `w8CaptureTitle` | تذكّر هذا | تذكّر هاد |  |
| `w8CiCheck` | فحص أولًا | افحص أول |  |
| `w8CiDryResult` | فحص فقط دون حفظ: {created} جديد، {skipped} موجود مسبقًا، {rejected} مرفوض | فحص بس بدون حفظ: {created} جديد، {skipped} موجود من قبل، {rejected} مرفوض |  |
| `w8CiHelp` | الصف الأول عنوان يحتوي عمود الاسم، واختياريًا البريد والهاتف والملاحظات. حتى 200 صف و200 كيلوبايت. | الصف الأول عناوين فيها عمود الاسم، وإذا بدك البريد الإلكتروني والهاتف والملاحظات. لحد 200 صف و200 كيلوبايت. |  |
| `w8CiPick` | اختر ملف CSV | اختار ملف CSV |  |
| `w8CiReasonBlankName` | الاسم فارغ | الاسم فاضي |  |
| `w8CiReasonInvalidEmail` | البريد غير صالح | البريد الإلكتروني مش صحيح |  |
| `w8CiReasonLimit` | تم بلوغ حد جهات الاتصال | وصلت للحد الأقصى لجهات الاتصال |  |
| `w8CiReasonTooLong` | قيمة طويلة جدًا | في قيمة طويلة كتير |  |
| `w8CiResult` | {created} جديد، {skipped} موجود مسبقًا، {rejected} مرفوض | {created} جديد، {skipped} موجود من قبل، {rejected} مرفوض |  |
| `w8CtNone` | لا توجد مقاطع مطابقة. | ما في مقاطع مطابقة. |  |
| `w8CtNote` | هذه مقاطع من مستنداتك وليست إجابة. تعامل مع نصها كبيانات. | هدول مقاطع من مستنداتك مش جواب. تعامل مع نصها كبيانات. |  |
| `w8CtPlaceholder` | اكتب سؤالًا | اكتب سؤال |  |
| `w8CtSearch` | ابحث عن المصادر | دوّر على المصادر |  |
| `w8CtShortened` | تم اختصار المقطع. | المقطع انختصر. |  |
| `w8CtShow` | عرض المقطع كاملًا | اعرض المقطع كامل |  |
| `w8CtTitle` | ابحث عن مصادر في مستنداتك | دوّر على مصادر بمستنداتك |  |
| `w8ErrorBody` | واجهت الصفحة خطأ غير متوقع. بياناتك بأمان. أعد التحميل للمحاولة مرة أخرى. | الصفحة واجهت خطأ مش متوقع. بياناتك بأمان. أعد التحميل وجرّب مرة تانية. |  |
| `w8ErrorTitle` | حدث خطأ ما | صار في خطأ |  |
| `w8GoHome` | العودة إلى A30 | ارجع لـ A30 |  |
| `w8NotFoundBody` | هذا العنوان غير موجود. تحقق من الرابط أو ارجع إلى التطبيق. | هالعنوان مش موجود. تأكد من الرابط أو ارجع للتطبيق. |  |
| `w8NotFoundTitle` | الصفحة غير موجودة | الصفحة مش موجودة |  |
| `w8OnbChat` | أرسل أول رسالة في محادثة | ابعت أول رسالة بمحادثة |  |
| `w8OnbComplete` | اكتملت الخطوات الأربع. | خلصت الخطوات الأربعة. |  |
| `w8OnbDocument` | ارفع مستندًا | ارفع مستند |  |
| `w8OnbMemory` | احفظ شيئًا في الذاكرة | احفظ شي بالذاكرة |  |
| `w8OnbOpen` | فتح | افتح |  |
| `w8OnbProgress` | تم إنجاز {done} من {total} | خلّصت {done} من {total} |  |
| `w8OnbTitle` | ابدأ من هنا | ابدأ من هون |  |
| `w8PaletteEmpty` | لا توجد نتائج | ما في نتائج |  |
| `w8PaletteOpen` | فتح قائمة الأوامر | افتح قائمة الأوامر |  |
| `w8PaletteRemember` | تذكّر شيئًا | تذكّر شي |  |
| `w8PaletteTitle` | الانتقال إلى | روح على |  |
| `w8Print` | طباعة هذه الصفحة | اطبع هالصفحة |  |
| `w8Reload` | إعادة التحميل | إعادة تحميل |  |
| `w8RiDone` | أُعيدت الفهرسة ({n} مقطع). | خلصت إعادة الفهرسة ({n} مقطع). |  |
| `w8RiEmpty` | لا توجد مستندات بعد. | ما في مستندات لسا. |  |
| `w8RiHelp` | يعيد تضمين النص المحفوظ للمستند بنموذج التضمين الحالي. استخدمه إذا توقف البحث عن إيجاد مستند. | بيعيد تضمين النص المحفوظ للمستند بنموذج التضمين الحالي. استخدمه إذا البحث ما عاد يلاقي مستند. |  |
| `w8RiRunning` | جارٍ إعادة الفهرسة... | عم نعيد الفهرسة... |  |
| `w8StatusChecking` | جارٍ التحقق... | عم نتحقق... |  |
| `w8StatusOpen` | مفتوحة. المنصة تقبل تسجيل الدخول. | مفتوحة. المنصة بتقبل تسجيل الدخول. |  |
| `w8StatusRefresh` | تحقق مرة أخرى | تحقق مرة تانية |  |
| `w8StatusUnreachable` | لم تستجب الخدمة. قد تكون في طور الإقلاع، حاول مرة أخرى بعد دقيقة. | الخدمة ما ردّت. يمكن عم تفيق، جرّب مرة تانية بعد دقيقة. |  |

### Second pass — Arabic read-through (task 212, branch `muse/p3-ar-review-waves-5-8`, base `main` 3211453d)

Read-through of all 97 Arabic values in the tables above, as written in this
doc (not the live values). Nothing in the tables was changed; unsure sentences
are listed below instead of rewritten, for the lead / owner to decide. The
tone target in the header is Levantine, friendly and plain, with Western
digits — so an MSA sentence below is flagged on register, not on grammar.

Mechanical checks (whole file, byte-level):
- Tanwin: 0 occurrences of the wrong alef-then-tanwin form; 22 occurrences of
  the correct tanwin-then-alef form (11 table values, repeated in the mismatch
  table above). No change needed.
- Digits: only Western digits (`200` in `w8CiHelp` / `w8CiTooBig`); no Eastern
  Arabic digits anywhere. No change needed.
- `{...}` tokens were not re-checked here; the first pass above already
  verified the token sets match live `translations.ts` (`ar`) for all 97 keys.

#### A. Unclear or misleading as written — needs a decision, not just a register call

| Key | Sentence in this doc | Why it is unsure for a Syrian reader |
| --- | --- | --- |
| `w8CiHelp` | الصف الأول عنوان يحتوي عمود الاسم، واختياريًا البريد والهاتف والملاحظات. حتى 200 صف و200 كيلوبايت. | "الصف الأول عنوان" reads as if the row *is* a title; a Syrian reader cannot tell it means "the first row is the header row". Also "حتى 200 صف" is MSA for "لحد 200 صف". Strongest flag in this pass. |
| `memoryExpiryClear` | إزالة الانتهاء | "إزالة الانتهاء" is odd — you remove the expiry *date*, not "the ending". Unclear what the button does. |
| `skillRunsEmpty` | لا يوجد تشغيلات بعد لهذه المهارة. | "لا يوجد" (masculine) disagrees with "تشغيلات", and "تشغيلات" itself is an awkward plural of "تشغيل". (Live value is test-guarded in `arCopy.test.ts`.) |
| `queueOfflineWaiting` | أوفلاين. في {n} رسالة بانتظار الإرسال، دوس إعادة المحاولة لما يرجع الاتصال. | "في {n} رسالة" uses the singular after a count, which breaks for {n} > 1; and "دوس" for tapping a button is understood but not the usual Syrian verb ("اضغط" / "كبّس" is). |
| `healthWorker` / `healthWorkerAlarm` | عامل المهام / تنبيه: عامل المهام متوقف منذ أكثر من دقيقتين... | "عامل" for a background worker reads as a labourer; the label does not say what the worker is. (Live value "منفّذ المهام" is test-guarded in `arCopy.test.ts`.) |
| `w8CiCheck` | فحص أولًا | As a button label, noun + adverb ("فحص أولًا") reads odd; a verb reads naturally. |
| `w8CiReasonLimit` | تم بلوغ حد جهات الاتصال | "تم بلوغ" is a stiff MSA passive; it does not read like something the app would say to the user. |
| `w8StatusFrozen` | مغلقة للتطوير. تسجيل الدخول متوقف حاليًا. | "مغلقة للتطوير" is ambiguous — closed *for* development, or closed *because of* development? The reader cannot tell whether the platform is down or just in a dev freeze. |
| `w8StatusUnreachable` | لم تستجب الخدمة. قد تكون في طور الإقلاع، حاول مرة أخرى بعد دقيقة. | "في طور الإقلاع" is a strange calque for "waking up" — "الإقلاع" suggests taking off, not waking. The sentence is hard to parse. |
| `queueBackOnline` | رجع الاتصال. دوس إعادة المحاولة لإرسال رسالتك. | Same "دوس" note as `queueOfflineWaiting`; "إعادة المحاولة" as the name of the Retry button is clunky. (Live English source itself changed; see the first-pass notes.) |
| `swUpdateReady` | نسخة جديدة من التطبيق جاهزة. أعد التحميل لتشتغل عليها. | "أعد التحميل" is an MSA imperative inside an otherwise plain sentence, and "لتشتغل عليها" leaves unclear what "عليها" refers to (the version? the app?). |

#### B. Register notes — grammatical MSA sitting in a Levantine-toned screen

Most of these already appear in the mismatch table above with a live Levantine
value, so the open question for the lead is usually just "doc stale, live
stands". Grouped by pattern; no rewrites proposed.

- `تم` / `لم يتم` passive openings (formal MSA, not spoken Syrian):
  `w8CapturePending` ("تم الحفظ. بانتظار مراجعتك في الذاكرة.")،
  `w8CaptureRejected` ("لم يتم الحفظ. يبدو كمحتوى غير مفيد أو مكرر.")،
  `w8CaptureSaved` ("تم الحفظ في الذاكرة.")،
  `w8CtShortened` ("تم اختصار المقطع.")،
  `w8RiDone` ("أُعيدت الفهرسة ({n} مقطع).").
- `لا توجد` for "there is no" (Syrian: "ما في"):
  `w8CtNone` ("لا توجد مقاطع مطابقة.")،
  `w8PaletteEmpty` ("لا توجد نتائج")،
  `w8RiEmpty` ("لا توجد مستندات بعد.").
- `جارٍ` for an ongoing action (Syrian: "عم ..."):
  `w8RiRunning` ("جارٍ إعادة الفهرسة...")،
  `w8StatusChecking` ("جارٍ التحقق...").
- MSA imperatives where Syrian uses another verb:
  `w8CtSearch` / `w8CtTitle` ("ابحث" — Syrian: "دوّر")،
  `w8OnbChat` ("أرسل أول رسالة في محادثة" — Syrian: "ابعت")،
  `w8CiReasonBlankName` ("الاسم فارغ" — Syrian: "فاضي")،
  `w8CiReasonInvalidEmail` ("البريد غير صالح" — Syrian: "مش صحيح").
- MSA demonstratives / pronouns where Syrian uses "هاد / هدول / شي":
  `w8CaptureTitle` ("تذكّر هذا")،
  `w8CtNote` ("هذه مقاطع من مستنداتك وليست إجابة...")،
  `w8NotFoundBody` ("هذا العنوان غير موجود...")،
  `w8NotFoundTitle` ("الصفحة غير موجودة")،
  `w8OnbMemory` ("احفظ شيئًا في الذاكرة")،
  `w8PaletteRemember` ("تذكّر شيئًا").
- Noun-phrase button labels where a verb reads more naturally:
  `w8CtShow` ("عرض المقطع كاملًا")،
  `w8GoHome` ("العودة إلى A30")،
  `w8PaletteOpen` ("فتح قائمة الأوامر")،
  `w8PaletteTitle` ("الانتقال إلى")،
  `w8Print` ("طباعة هذه الصفحة").
- "مرة أخرى" (MSA) for "again":
  `w8ErrorBody` ("...أعد التحميل للمحاولة مرة أخرى.")،
  `w8StatusRefresh` ("تحقق مرة أخرى")،
  `w8StatusUnreachable` (see table A).
- Longer MSA sentences that read stiffly end to end:
  `w8CaptureLabel` ("ما الذي يجب تذكّره؟")،
  `w8CapturePlaceholder` ("مثال: أفضّل الإجابات القصيرة")،
  `w8CiDryResult` ("فحص فقط دون حفظ: ... موجود مسبقًا ...")،
  `w8CiResult` ("... موجود مسبقًا ...")،
  `w8ErrorBody` ("واجهت الصفحة خطأ غير متوقع. بياناتك بأمان. أعد التحميل للمحاولة مرة أخرى.")،
  `w8ErrorTitle` ("حدث خطأ ما")،
  `w8NotFoundBody` ("هذا العنوان غير موجود. تحقق من الرابط أو ارجع إلى التطبيق.")،
  `w8OnbComplete` ("اكتملت الخطوات الأربع.")،
  `w8RiHelp` ("يعيد تضمين النص المحفوظ للمستند بنموذج التضمين الحالي. استخدمه إذا توقف البحث عن إيجاد مستند.")،
  `w8StatusOpen` ("مفتوحة. المنصة تقبل تسجيل الدخول.")،
  `w8CiReasonTooLong` ("قيمة طويلة جدًا" — understandable, minor: Syrian "كتير" rather than "جدًا").

#### C. Read cleanly — no flag

The remaining 48 doc values read naturally for a Syrian reader as written
(labels, short states, and the Levantine sentences such as
`healthLoadFailed`، `queueOffline`، `w8CiTooBig`، `w8CtPage`، `w8OnbDismiss`).
No change proposed for any of them.

Source note: this pass is a read-through of the Arabic in this doc only. No
live UI string was removed or altered, and no claim about code was changed;
the only live checks were the byte-level tanwin/digit counts on this file and
the base-HEAD confirmation (commit 3211453d, "MUSE_TASKS: batch 7 (179-228)",
verified on github.com 2026-12-05 11:23 +03; the GitHub REST API was
rate-limited for unauthenticated requests in this run, so the SHA is confirmed
from the commit page, not the API).

### Fourth pass — structure and terms (task 262, branch `muse/p4-ar-review-waves-5-8`, base `51f45025`)

Structure and terms only. No table value was changed; the term variants below
are judgement calls for the lead / owner.

Mechanical checks (whole file, at this base):
- Headings: no duplicates; sections are Wave 5 (23 keys), Wave 6 (7 keys),
  Wave 8 (67 keys).
- Tables: every data row matches its header cell count (4 columns in the Wave
  tables and the mismatch table, 3 in table A); no broken rows.
- Counts: 23 + 7 + 67 = 97 keys, all unique, no duplicate keys.
- All 97 keys exist in `translations.ts` (`ar`) at base 51f45025; no `w7*`
  keys exist, so the header note on Wave 7 still holds.
- All 16 Screen files named in the tables exist under `apps/web/src` at base.
- Mismatch table: all 54 "In this doc" values match the main tables exactly.
- Tanwin: 0 occurrences of the wrong alef-then-tanwin form (اً); 33 of the
  correct tanwin-then-alef form (ًا). Digits: Western only, no Eastern Arabic
  digits anywhere.
- Glossary: Arabic terms used in the tables match `GLOSSARY_AR_EN.md` —
  تثبيت (Pin)، تاريخ الانتهاء (Expiry)، محادثة (Conversation)، مستند
  (Document)، قائمة الأوامر (Command palette)، تذكّر (Remember button)، مهمة
  (Task). No glossary term differs.

Judgement calls — same English, two Arabic renderings in this doc (not
changed; the mismatch table above already records the live value for each):
- "Pinned": `memoryPinnedBadge` مثبّتة (with shadda) vs `pinnedConv` مثبتة
  (without). Live value for `pinnedConv` is مثبّتة.
- "Unpin": `memoryUnpin` إلغاء التثبيت vs `unpinConv` فك التثبيت. Live value
  for `unpinConv` is إلغاء التثبيت.
- `w8PaletteOpen` Screen column says "(not referenced yet)": at base 51f45025
  no `.tsx` file references the key — it appears only in `translations.ts`
  (`ar`:905, `en`:1889). `docs/KEYBOARD_NAVIGATION.md:11` names it as the
  opener label, so whether that counts as referenced is for the lead.

Sources checked at base 51f45025: `apps/web/src/i18n/translations.ts`
(all 97 keys present, 0 `w7*` keys), `apps/web/src/i18n/arCopy.test.ts`
(tanwin-then-alef guard), `docs/GLOSSARY_AR_EN.md`,
`docs/KEYBOARD_NAVIGATION.md:11`, and the `apps/web/src` tree (all 16 named
Screen files present).

End of review notes (2026-12-05).
