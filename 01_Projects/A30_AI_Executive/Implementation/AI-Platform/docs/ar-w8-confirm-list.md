# Wave 8 Arabic: confirm list (49 keys)

Prepared for the owner. Source of truth for every key: `docs/ar-w8-levantine-review.md` (current wording, proposal, English). Nothing is applied yet.

**How to confirm:** reply `approve all`, or `approve all except <keys>`. Then run `python3 scripts/apply_ar_w8_review.py --skip <keys> --apply`. It only rewrites a key whose current text is unchanged, keeps `{tokens}`, and leaves the English block alone. With all 49 applied, tsc, 86 vitest files and the tests still pass (checked 2026-12-04).

## 5 wording choices worth a look

| Key | Proposed now | Alternative | Why |
| --- | --- | --- | --- |
| `w8StatusFrozen` | مسكّرة للتطوير. تسجيل الدخول متوقف حاليًا. | مغلقة للتطوير. تسجيل الدخول متوقف حاليًا. | The existing freeze notice (`freezeNotice`) says مغلقة. Pick one word for both. |
| `w8StatusUnreachable` | الخدمة ما ردّت. يمكن عم تشتغل، جرّب مرة تانية بعد دقيقة. | الخدمة ما ردّت. يمكن عم تفيق، جرّب مرة تانية بعد دقيقة. | 'تشتغل' can read as 'working'. 'تفيق' says 'waking up', which is what a free-tier cold start is. |
| `w8CiHelp` | ... وإذا بدك الإيميل والهاتف والملاحظات ... | ... وإذا بدك البريد الإلكتروني والهاتف والملاحظات ... | The auth screens say البريد الإلكتروني; this and `w8CiReasonInvalidEmail` say الإيميل. Pick one. |
| `w8CaptureRejected` | ما انحفظ. بيبين محتوى مش مفيد أو مكرر. | ما انحفظ. شكله محتوى مش مفيد أو مكرر. | 'شكله' is more natural spoken Levantine than 'بيبين'. |
| `w8GoHome` | ارجع لـ A30 | العودة إلى A30 (unchanged) | The proposal turns the noun phrase into a command, like the other buttons. |

Everything else follows one pattern, so a single yes covers it: مش for غير, ما في for لا توجد, شو for ماذا, هاد/هالـ for هذا, عم + verb, بدك, لسا, كتير, تانية, هون, ابعت, لحد.

## The other 44 keys (proposed wording only)

| Key | Proposed |
| --- | --- |
| `w8NotFoundTitle` | الصفحة مش موجودة |
| `w8NotFoundBody` | هالعنوان مش موجود. تأكد من الرابط أو ارجع للتطبيق. |
| `w8ErrorTitle` | صار في خطأ |
| `w8ErrorBody` | الصفحة واجهت خطأ مش متوقع. بياناتك بأمان. أعد التحميل وجرّب مرة تانية. |
| `w8Reload` | إعادة تحميل |
| `w8StatusOpen` | مفتوحة. المنصة بتقبل تسجيل الدخول. |
| `w8StatusChecking` | عم نتحقق... |
| `w8StatusRefresh` | تحقق مرة تانية |
| `w8PaletteTitle` | روح على |
| `w8PaletteEmpty` | ما في نتائج |
| `w8PaletteRemember` | تذكّر شي |
| `w8PaletteOpen` | افتح قائمة الأوامر |
| `w8CaptureTitle` | تذكّر هاد |
| `w8CaptureLabel` | شو بدك أتذكّر؟ |
| `w8CapturePlaceholder` | مثلًا: بفضّل الأجوبة القصيرة |
| `w8CaptureSaved` | انحفظ بالذاكرة. |
| `w8CapturePending` | انحفظ. بانتظار مراجعتك بالذاكرة. |
| `w8OnbTitle` | ابدأ من هون |
| `w8OnbProgress` | خلّصت {done} من {total} |
| `w8OnbChat` | ابعت أول رسالة بمحادثة |
| `w8OnbMemory` | احفظ شي بالذاكرة |
| `w8OnbDocument` | ارفع مستند |
| `w8OnbOpen` | افتح |
| `w8OnbComplete` | خلصت الخطوات الأربعة. |
| `w8CiPick` | اختار ملف CSV |
| `w8CiCheck` | افحص أول |
| `w8CiResult` | {created} جديد، {skipped} موجود من قبل، {rejected} مرفوض |
| `w8CiDryResult` | فحص بس بدون حفظ: {created} جديد، {skipped} موجود من قبل، {rejected} مرفوض |
| `w8CiReasonBlankName` | الاسم فاضي |
| `w8CiReasonInvalidEmail` | الإيميل مش صحيح |
| `w8CiReasonTooLong` | في قيمة طويلة كتير |
| `w8CiReasonLimit` | وصلت للحد الأقصى لجهات الاتصال |
| `w8RiHelp` | بيعيد تضمين النص المحفوظ للمستند بنموذج التضمين الحالي. استخدمه إذا البحث ما عاد يلاقي مستند. |
| `w8RiRunning` | عم نعيد الفهرسة... |
| `w8RiDone` | خلصت إعادة الفهرسة ({n} مقطع). |
| `w8RiEmpty` | ما في مستندات لسا. |
| `w8CtTitle` | دوّر على مصادر بمستنداتك |
| `w8CtNote` | هدول مقاطع من مستنداتك مش جواب. تعامل مع نصها كبيانات. |
| `w8CtPlaceholder` | اكتب سؤال |
| `w8CtSearch` | دوّر على المصادر |
| `w8CtNone` | ما في مقاطع مطابقة. |
| `w8CtShow` | اعرض المقطع كامل |
| `w8CtShortened` | المقطع انختصر. |
| `w8Print` | اطبع هالصفحة |

The 18 keys that are already neutral stay as they are (list at the bottom of the review doc).

## Review notes (2026-12-05)

Status check against live `apps/web/src/i18n/translations.ts` (ar block), fetched from main 2026-12-05. No wording decisions made here; this only records what is in the code now.

- 43 of the 49 proposed keys are in `translations.ts` exactly as proposed in this list.
- 5 keys are in `translations.ts` with wording different from the proposal:
  - `w8StatusUnreachable` — live: الخدمة ما ردّت. يمكن عم تفيق، جرّب مرة تانية بعد دقيقة. (matches the alternative in the "5 wording choices" table above, not the proposed text)
  - `w8CaptureRejected` — live: ما انحفظ. شكله محتوى مش مفيد أو مكرر. (matches the alternative in the "5 wording choices" table above)
  - `w8CiReasonInvalidEmail` — live: البريد الإلكتروني مش صحيح (neither the current البريد غير صالح nor the proposed الإيميل مش صحيح; uses البريد الإلكتروني)
  - `w8CapturePlaceholder` — live: مثلًا: بفضّل الأجوبة القصيرة (same wording as proposed, with tanwin-then-alef ًا; the proposal as written in this file uses اً)
  - `w8CiHelp` — live: الصف الأول عناوين فيها عمود الاسم، وإذا بدك البريد الإلكتروني والهاتف والملاحظات. لحد 200 صف و200 كيلوبايت. (matches the Levantine proposal in the review doc except البريد الإلكتروني for الإيميل)
- 1 key is still the current MSA text in `translations.ts` (not applied):
  - `w8StatusFrozen` — live: مغلقة للتطوير. تسجيل الدخول متوقف حاليًا.
- The 18 already-neutral keys listed at the bottom of the review doc all match `translations.ts` exactly (verified live).
- Note: the proposed text in this file and in the review doc writes tanwin as اً in `w8StatusFrozen` (حالياً) and `w8CapturePlaceholder` (مثلاً); live `translations.ts` uses tanwin-then-alef (ًا) throughout, as required by `apps/web/src/i18n/arCopy.test.ts` (which fails any ar value containing اً). The proposed strings are left as written; no wording changed here.
- Source: live `translations.ts` (ar block, 67 `w8*` keys) and `arCopy.test.ts`, both fetched from main 2026-12-05.

### Second pass — Arabic read-through (2026-12-05, task 213)

Second-pass read-through only; no wording rewritten. All 49 proposed strings read naturally for a Syrian reader except the unsure sentences listed below. Register is consistently Levantine in the proposals; digits are Western throughout (no Arabic-Indic digits found, byte-checked); tanwin forms checked byte-level (see below).

- Tanwin correction to the note above: the proposal rows in this file use tanwin-then-alef ًا (line 11 `w8StatusFrozen` حاليًا, line 37 `w8CapturePlaceholder` مثلًا). The alef-then-tanwin اً forms appear only inside the review-note examples themselves (lines 79 and 84). So the statement above that "the proposed text in this file ... writes tanwin as اً" does not hold for the file at HEAD `3211453d` — the file was most likely fixed by the lead's tanwin sweep after the first-pass note was written. The earlier note is left as written; this entry corrects the record.
- Unsure sentences (listed, not rewritten — all are live UI strings in `translations.ts`, ar block):
  - `w8ErrorBody` — "أعد التحميل" — MSA imperative inside an otherwise Levantine sentence ("الصفحة واجهت خطأ مش متوقع. ... وجرّب مرة تانية"). Spoken Syrian would be "أعيد التحميل" or "حمّل من جديد". Live: `apps/web/src/i18n/translations.ts:890`.
  - `w8CapturePending` — "بانتظار مراجعتك بالذاكرة" — "بانتظار" is MSA register; spoken Syrian would be "ناطر مراجعتك" or "عم يستنى مراجعتك". Live: `translations.ts:911`.
  - `w8CiReasonLimit` — "وصلت للحد الأقصى لجهات الاتصال" — MSA nouns (الحد الأقصى / جهات الاتصال) read formal against the Levantine set, though "وصلت للحد الأقصى" is a common fixed phrase. Live: `translations.ts:936` (the live string adds a second sentence, "احذف بعض جهات الاتصال وحاول مرة تانية.", not shown in this file's table).
  - `w8RiHelp` — "بيعيد تضمين النص المحفوظ للمستند بنموذج التضمين الحالي" — "تضمين" is a technical MSA noun; the second sentence ("استخدمه إذا البحث ما عاد يلاقي مستند") reads naturally. Live: `translations.ts:938`.
  - `w8CtNote` — "تعامل مع نصها كبيانات" — "تعامل" reads MSA-formal next to Levantine "هدول ... مش جواب"; borderline. Live: `translations.ts:944`.
- No new verdict on the "5 wording choices" table: live `translations.ts` already uses the "تفيق" alternative for `w8StatusUnreachable` and the "شكله" alternative for `w8CaptureRejected`, as the first-pass note records (verified live: `w8StatusUnreachable` and `w8CaptureRejected` in `translations.ts`).
- Source for all live checks: `translations.ts` (ar block) fetched from main at HEAD `3211453d`, 2026-12-05.
