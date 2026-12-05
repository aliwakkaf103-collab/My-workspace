# Arabic wording audit - Waves 6/7/8 (read-only, 2026-12-04)

Scope: every user-facing Arabic string on the Wave 6/7/8 screens, checked for
dialect and wording consistency. Nothing in the product strings was changed;
this is a findings list for the owner's review. Related existing docs:
`docs/AR_REVIEW.md` (key-level review list) and `docs/ar-review-waves-5-8.md`
(97 Wave 5/6/8 keys pending the owner's wording pass).

Established tone target (from the reviewed strings, e.g. `offlineBanner`
"ما في اتصال بالإنترنت. رح تتحدّث البيانات أول ما يرجع الاتصال." and
`queueOffline` "أنت أوفلاين. الرسائل ما رح تنرسل لحد ما يرجع الاتصال."):
Levantine, friendly and plain, Western digits.

## A. Mixed register inside a single string (highest priority)

These strings switch between MSA and Levantine mid-sentence:

1. `healthWorkerAlarm` (Wave 6, HealthPanel) - MSA first half, Levantine second:
   "تنبيه: عامل المهام متوقف منذ أكثر من دقيقتين. المهام الجديدة ما رح تشتغل قبل ما يرجع."
   Also "عامل المهام" is an awkward calque for "task worker" (the reviewed
   `healthWorker` uses it too - pick one rendering and reuse it).
2. `personaToneHint` (Wave 7, P14) - MSA then Levantine:
   "اسحب لضبط نبرة ردود المساعد. ما بتغيّر شخصية المساعد نفسها."
3. `uploadingFile` (Wave 7) - Levantine progressive + MSA passive hybrid:
   "عم يتم رفع {name}". Levantine would be "عم ينرفع {name}"; full MSA would be
   "جارٍ رفع {name}". Current form reads as neither.

## B. MSA placeholder blocks vs the Levantine target

The whole Wave 8 block (~67 keys, `w8*`) is MSA placeholder text (marked as
such in translations.ts), while the reviewed app voice is Levantine. Examples
side by side in the same UI:

- `w8NotFoundBody` "هذا العنوان غير موجود. تحقق من الرابط أو ارجع إلى التطبيق."
  vs reviewed style: "هالرابط مش موجود. تأكد منه أو ارجع للتطبيق."
- `w8OnbTitle` "ابدأ من هنا" / `w8OnbTask` "أنشئ مهمة" (MSA imperatives) vs
  reviewed `emptyTasks` "اكتب طلبك فوق وخلّي المنصة تخطّط وتنفّذ."
- `w8Print` "طباعة هذه الصفحة" vs Levantine "اطبع هالصفحة".
- `w8CaptureSaved` "تم الحفظ في الذاكرة." vs reviewed `budgetSaved` "انحفظت حدود الميزانية."
- `skillRunsEmpty` (Wave 6) "لا يوجد تشغيلات بعد لهذه المهارة." vs Levantine
  "ما في تشغيلات لهالمهارة لسا."
- `approvalBulkApprove` / `approvalBulkReject` / `approvalSelectAll`
  (used by the W27 memory bulk bar): "الموافقة على المحدد"، "رفض المحدد"،
  "تحديد كل المعلقة" - MSA, and "المعلقة" needs a hamza (المعلّقة) if kept.
- `tablePrev` / `tableNext` / `tablePageOf` (subscriber table pager): "السابق"،
  "التالي"، "صفحة {page} من {pages}" - MSA; acceptable for pagination but
  inconsistent if the target voice is Levantine everywhere.

Recommendation: convert the placeholder blocks during the existing
ar-review-waves-5-8 pass rather than piecemeal edits, so the register stays
uniform per screen.

## C. Duplicate copy with divergent wording

- `w8StatusFrozen` "مغلقة للتطوير. تسجيل الدخول متوقف حاليًا." says the same
  thing as the reviewed `freezeNotice` "المنصة مغلقة مؤقتًا لأعمال التطوير
  والتحسين، وستعود قريبًا بإذن الله. شكرًا لصبركم." Two wordings for one
  state; align them (the reviewed one is friendlier and on-voice).

## D. Server-side strings bypass i18n entirely

- P03 daily digest (`apps/api/app/digest_api.py`) hardcodes English:
  title "Daily digest", body "{n} tasks completed today, {n} approvals pending."
  Arabic users receive an English notification in an Arabic UI. Not a
  translations.ts issue - the strings are generated server-side and need their
  own localization plan (or a per-user locale branch).

## E. Grammar / calque nits in the MSA placeholders

1. `w8CiHelp`: "الصف الأول عنوان يحتوي عمود الاسم" - missing على:
   "يحتوي على عمود الاسم".
2. `w8RiHelp`: "استخدمه إذا توقف البحث عن إيجاد مستند" - awkward; suggest
   "إذا لم يعد البحث يجد مستندًا". ("تضمين" for embeddings is a calque but
   defensible technical usage.)
3. `w8CaptureRejected`: "يبدو كمحتوى غير مفيد أو مكرر." - calque; suggest
   "يبدو أنه محتوى غير مفيد أو مكرر."
4. `w8CiReasonLimit`: "تم بلوغ حد جهات الاتصال" - calque; suggest
   "وصلت لحد جهات الاتصال" (Levantine) or "بلوغ حد جهات الاتصال" without تم.
5. `w8StatusUnreachable`: "قد تكون في طور الإقلاع" - "إقلاع" (booting) is a
   calque; understandable, but "يمكن عم تقلع" / "يمكن لسا عم تشتغل" is more
   on-voice.
6. `w8ErrorBody`: "واجهت الصفحة خطأ غير متوقع" - fine in Levantine reading;
   if kept MSA it wants tanwin (خطأً).

## Summary

- 3 keys mix registers mid-string (section A) - fix regardless of the final
  register decision.
- The Wave 8 MSA placeholder block + approval*/table* keys (B) and the
  freezeNotice duplication (C) resolve naturally inside the already-planned
  ar-review-waves-5-8 pass, whose tone target is Levantine.
- The digest's hardcoded English (D) is the only finding that needs a code
  change, not a wording pass.
- No product strings were modified by this audit.

## Review notes (2026-12-05)

Status of each candidate above, checked 2026-12-05 against live
`apps/web/src/i18n/translations.ts` (main tip; verified identical for every
key below at base commit 68c3855) and, for section D,
`apps/api/app/digest_api.py`. `arCopy.test.ts` was read first: tanwin is
tanwin-then-alef (ًا, never اً) and `sfStep2` has no "(manifest)". Statuses:
applied / partially applied / open. Original findings above are unchanged.

### A. Mixed register inside a single string (highest priority)

1. `healthWorkerAlarm` — **partially applied**. The calque is fixed:
   "عامل المهام" is now "منفّذ المهام", matching reviewed `healthWorker`
   ("منفّذ المهام", guarded by `arCopy.test.ts`). Current value:
   "تنبيه: منفّذ المهام متوقف منذ أكثر من دقيقتين. المهام الجديدة ما رح
   تشتغل قبل ما يرجع." The register mix remains: the first half is still
   MSA ("متوقف منذ أكثر من دقيقتين") while the second half is Levantine.
2. `personaToneHint` — **applied**. Now "اسحب لتضبط نبرة ردود المساعد. ما
   بتغيّر شخصية المساعد نفسها." (Levantine imperative "لتضبط" replaces
   the MSA "لضبط").
3. `uploadingFile` — **applied**. Now "جارٍ رفع {name}" — the full-MSA
   option from the finding, guarded by `arCopy.test.ts`
   (`uploadingFile` contains "جارٍ رفع").

### B. MSA placeholder blocks vs the Levantine target

- `w8NotFoundBody` — **applied**. Now "هالعنوان مش موجود. تأكد من الرابط
  أو ارجع للتطبيق." — the exact Levantine wording suggested.
- `w8OnbTitle` — **applied**. Now "ابدأ من هون" (Levantine "هون").
- `w8OnbTask` — **open**. Unchanged: "أنشئ مهمة" (still the MSA
  imperative).
- `w8Print` — **applied**. Now "اطبع هالصفحة" — the exact wording
  suggested.
- `w8CaptureSaved` — **applied**. Now "انحفظ بالذاكرة." (Levantine).
- `skillRunsEmpty` — **partially applied**. Grammar fixed: now "لا توجد
  تشغيلات بعد لهذه المهارة." (feminine agreement, guarded by
  `arCopy.test.ts`), but the register is still MSA, not the suggested
  Levantine "ما في تشغيلات لهالمهارة لسا."
- `approvalBulkApprove` — **open**. Unchanged: "الموافقة على المحدد".
- `approvalBulkReject` — **open**. Unchanged: "رفض المحدد".
- `approvalSelectAll` — **partially applied**. Hamza fixed: now "تحديد كل
  المعلّقة" (was "المعلقة"), but still MSA.
- `tablePrev` / `tableNext` / `tablePageOf` — **open**. Unchanged:
  "السابق" / "التالي" / "صفحة {page} من {pages}". (The audit itself
  notes MSA is acceptable for pagination.)

Note: the audit's "~67 keys" count for the `w8*` block checks out — 67
`w8*` keys in the `ar` block of `translations.ts`.

### C. Duplicate copy with divergent wording

- `w8StatusFrozen` — **open**. Unchanged: "مغلقة للتطوير. تسجيل الدخول
  متوقف حاليًا." The duplication with reviewed `freezeNotice` ("المنصة
  مغلقة مؤقتًا لأعمال التطوير والتحسين، وستعود قريبًا بإذن الله. شكرًا
  لصبركم.") is still present; no alignment has happened.

### D. Server-side strings bypass i18n entirely

- Daily digest — **applied**. `apps/api/app/digest_api.py` now has a
  per-user locale branch: it reads `pref_lang` from `user_settings`
  (W29) and selects from `_DIGEST_STRINGS`, with an Arabic entry:
  title "ملخص اليوم", body "خلصت {tasks} مهمة اليوم، وفي {approvals}
  موافقة بانتظارك." English stays the default and is byte-identical to
  the pre-i18n strings. Caveat, from the code comment itself: the Arabic
  wording is a "Levantine-voice placeholder pending Ali's review"
  (docs/AR_WAVE678_WORDING.md), so the copy still awaits the owner's
  wording pass.

### E. Grammar / calque nits in the MSA placeholders

1. `w8CiHelp` — **applied**. The MSA sentence is gone; rewritten in
   Levantine: "الصف الأول عناوين فيها عمود الاسم، وإذا بدك البريد
   الإلكتروني والهاتف والملاحظات. لحد 200 صف و200 كيلوبايت."
2. `w8RiHelp` — **applied**. Rewritten in Levantine: "بيعيد تضمين النص
   المحفوظ للمستند بنموذج التضمين الحالي. استخدمه إذا البحث ما عاد
   يلاقي مستند." ("تضمين" for embeddings kept, as the finding allows.)
3. `w8CaptureRejected` — **applied**. Rewritten in Levantine: "ما انحفظ.
   شكله محتوى مش مفيد أو مكرر." (the "يبدو كـ" calque is gone).
4. `w8CiReasonLimit` — **applied**. Now "وصلت للحد الأقصى لجهات
   الاتصال" — the Levantine "وصلت" replaces "تم بلوغ".
5. `w8StatusUnreachable` — **applied**. Rewritten in Levantine:
   "الخدمة ما ردّت. يمكن عم تفيق، جرّب مرة تانية بعد دقيقة." (the
   "إقلاع" calque is gone).
6. `w8ErrorBody` — **applied**. Now Levantine: "الصفحة واجهت خطأ مش
   متوقع. بياناتك بأمان. أعد التحميل وجرّب مرة تانية." — no tanwin
   needed in the Levantine reading.

### Tally (21 items)

- Applied: 13 — A2, A3; B `w8NotFoundBody`, `w8OnbTitle`, `w8Print`,
  `w8CaptureSaved`; D digest; E1–E6.
- Partially applied: 3 — A1 (`healthWorkerAlarm`, calque fixed, register
  still mixed), B `skillRunsEmpty` (grammar fixed, still MSA), B
  `approvalSelectAll` (hamza fixed, still MSA).
- Open: 5 — B `w8OnbTask`, `approvalBulkApprove`, `approvalBulkReject`,
  `tablePrev`/`tableNext`/`tablePageOf`; C `w8StatusFrozen` duplication.

### Verification (2026-12-05)

- `docs/AR_WAVE678_WORDING.md`, `apps/web/src/i18n/translations.ts`,
  `apps/web/src/i18n/arCopy.test.ts`, and
  `apps/api/app/digest_api.py` all fetched live (HTTP 200) from
  `raw.githubusercontent.com/aliwakkaf103-collab/My-workspace/main/...`.
- Every status above was set by comparing the quoted string in the
  finding with the live value in `translations.ts` (ar block); no value
  was taken from memory. The `w8*` count (67) was counted from the live
  file. The digest status was checked against the live `digest_api.py`,
  including the `pref_lang` lookup and the `_DIGEST_STRINGS` table.
- `translations.ts` at base commit 68c3855 was also fetched and
  compared: it differs from the main tip elsewhere, but is identical
  for all 21 keys checked here, so every status holds against the base
  commit too. `AR_WAVE678_WORDING.md` is byte-identical at 68c3855 and
  at the main tip.
- No product strings were modified by this task; only this notes
  section was added to the doc. No build or test run was done — the lead
  verifies.

### Second pass — Arabic read-through (2026-12-05)

Read-through of every Arabic sentence in this doc (original findings and
the 2026-12-05 review notes above), as a Syrian reader. Register kept as
written; no sentence was rewritten here — unsure sentences are listed
below for the owner/lead. Base: main HEAD `3211453d`.

Re-verification at the new HEAD: all 21 statuses were re-checked against
live `translations.ts` at `3211453d` and all still hold — the open and
partial items are unchanged (`w8OnbTask` "أنشئ مهمة",
`approvalBulkApprove` / `approvalBulkReject`, `tablePrev` / `tableNext` /
`tablePageOf`, `w8StatusFrozen`, `healthWorkerAlarm` still register-mixed,
`skillRunsEmpty` still MSA, `approvalSelectAll` still MSA). Two quoted
values have grown a second sentence since the notes were written; the
statuses are unaffected: `w8CaptureRejected` is now "ما انحفظ. شكله محتوى
مش مفيد أو مكرر. جرّب بجملة أوضح." and `w8CiReasonLimit` is now "وصلت
للحد الأقصى لجهات الاتصال. احذف بعض جهات الاتصال وحاول مرة تانية."
(`arCopy.test.ts` guards re-checked live: `skillRunsEmpty`,
`uploadingFile`, `healthWorker` / `healthWorkerAlarm` — all as noted.)

Digits and tanwin scan of this file: no Eastern Arabic digits anywhere;
tanwin is tanwin-then-alef throughout (حالًا, مؤقتًا, قريبًا, مستندًا).
The single alef-then-tanwin occurrence (line 102) is the intentional
"never اً" citation, not an error.

Reads naturally, no change: `w8NotFoundBody` "هالعنوان مش موجود. تأكد من
الرابط أو ارجع للتطبيق.", `w8OnbTitle` "ابدأ من هون", `w8Print` "اطبع
هالصفحة", `w8CaptureSaved` "انحفظ بالذاكرة.", `w8CaptureRejected` (first
sentence), `w8CiReasonLimit` (first sentence), `w8StatusUnreachable`
"الخدمة ما ردّت. يمكن عم تفيق، جرّب مرة تانية بعد دقيقة.",
`personaToneHint`, `w8RiHelp`, and `uploadingFile` "جارٍ رفع {name}"
(consistent MSA, as the finding chose).

Unsure sentences — listed, not rewritten:

1. `w8ErrorBody` (applied rewrite): "الصفحة واجهت خطأ مش متوقع.
   بياناتك بأمان. أعد التحميل وجرّب مرة تانية." — "أعد التحميل" is an
   MSA imperative inside an otherwise Levantine sentence; the register
   mix the finding warned about is reintroduced here. Levantine would
   say "أعيد التحميل" or "حدّث الصفحة". Owner/lead to decide.
2. `w8CiHelp` (applied rewrite): "الصف الأول عناوين فيها عمود الاسم،
   وإذا بدك البريد الإلكتروني والهاتف والملاحظات. لحد 200 صف و200
   كيلوبايت." — "الصف الأول عناوين" (plural predicate for a single row)
   reads off, and the "وإذا بدك…" clause dangles. Owner/lead to decide
   whether to smooth it.
3. Digest Arabic body (`digest_api.py`, `_DIGEST_STRINGS["ar"]`): "خلصت
   {tasks} مهمة اليوم، وفي {approvals} موافقة بانتظارك." — singular
   "مهمة" / "موافقة" with a variable count reads wrong for any count
   other than 1 (e.g. "خلصت 5 مهمة"). Needs a plural-aware form or a
   count-neutral phrasing. Owner/lead to decide; the code comment
   already marks this copy as pending Ali's review.
4. `healthWorkerAlarm` — no new finding: the register mix noted as
   partially applied above is confirmed still present ("متوقف منذ أكثر
   من دقيقتين" MSA + "ما رح تشتغل قبل ما يرجع" Levantine).

No product strings were modified by this task; only this notes section
was added to the doc. No build or test run was done — the lead verifies.

### Fourth pass — structure and terms (2026-12-05)

Structure-and-terms pass only (duplicate/contradictory headings, broken
tables, terms vs `docs/GLOSSARY_AR_EN.md`). Base: batch-8 HEAD
`51f45025`. No facts or numbers were changed; no original finding was
rewritten. Every live value below was re-checked against
`apps/web/src/i18n/translations.ts` at `51f45025` (ar block).

Headings: sections A–E appear twice — once as `##` findings (lines 14–68)
and once as `###` status mirrors under Review notes (lines 105–164).
That is intentional mirroring, not duplication: the mirrors carry the
applied/open statuses, and their text now matches the findings headings
exactly. The one mechanical fix in this pass: the `### A` mirror had
dropped the "(highest priority)" qualifier from the `## A` heading; it
is restored so all five mirrors match. No heading contradicts another:
"## Summary" (3 register-mixing keys) agrees with the Tally, and the
Tally arithmetic checks out (13 applied + 3 partially applied + 5 open
= 21).

Tables: the file contains no markdown tables (no `|` lines), so there
are no broken tables to fix.

Terms vs glossary: every glossary Arabic term used in this file matches
the glossary — مستند (Document, 5 uses), مهمة (Task, 7), موافقة
(Approval, 5), مهارة (Skill, 4), ميزانية (Budget, 1, in quoted
`budgetSaved` "انحفظت حدود الميزانية."), قريبًا (Soon badge, 3, incl.
quoted `freezeNotice` "ستعود قريبًا"). No glossary term is used with a
different Arabic rendering anywhere in the file. The `w8*` count in the
notes also checks out at this base: 134 `w8*` lines in
`translations.ts`, 67 ar + 67 en.

Digits and tanwin re-scan: no Eastern Arabic digits anywhere; tanwin is
tanwin-then-alef throughout (14 occurrences of ًا). The alef-then-tanwin
string اً now occurs twice (lines 102 and 236) — both are the intentional
"never اً" citations, not errors. (The second-pass note counted one
because its own section added the second citation.)

Open/partial statuses re-verified unchanged at `51f45025`:
`w8OnbTask` "أنشئ مهمة" (`translations.ts:919`),
`approvalBulkApprove` "الموافقة على المحدد" (`:693`),
`approvalBulkReject` "رفض المحدد" (`:694`),
`tablePrev` / `tableNext` / `tablePageOf` "السابق" / "التالي" /
"صفحة {page} من {pages}" (`:966`–`:968`), `w8StatusFrozen`
"مغلقة للتطوير. تسجيل الدخول متوقف حاليًا." (`:894`) vs
`freezeNotice` (`:25`), `healthWorkerAlarm` still register-mixed
(`:957`), `skillRunsEmpty` "لا توجد تشغيلات بعد لهذه المهارة." (`:960`),
`approvalSelectAll` "تحديد كل المعلّقة" (`:691`).

Judgement calls — listed, not changed:

1. Bare "الذاكرة" in quoted `w8CaptureSaved` "انحفظ بالذاكرة."
   (`translations.ts:910`) vs glossary "عنصر ذاكرة" (Memory item) and
   live nav label `navMemory` "الذاكرة طويلة الأمد"
   (`translations.ts:399`). "الذاكرة" here is the generic feature word,
   not a memory item, and the string is a live quoted value — not a
   glossary deviation. Whether capture copy should say "الذاكرة طويلة
   الأمد" is for the owner/lead.
2. "منفّذ المهام" (`healthWorker` / `healthWorkerAlarm`) has no glossary
   entry, but it is the live label guarded by `arCopy.test.ts:91-92`
   and matches the doc — no change.
3. "تضمين" for embeddings (`w8RiHelp`, `translations.ts:938`) has no
   glossary entry; the original finding already allows it — no change.
4. The `w8StatusFrozen` / `freezeNotice` duplication (section C, open)
   is a wording-alignment decision for the owner/lead, not a mechanical
   fix — left as is.
5. None of the lead/owner-reserved items (P9 vs P9.1 verdict, ten vs
   50-domain matrix, traceability path prefix, root README items 1–7,
   endpoint-count drift) is mentioned in this file, so nothing here
   touches them.

No product strings were modified by this task; only this notes section
was added to the doc and the one heading qualifier restored. No build or
test run was done — the lead verifies.
