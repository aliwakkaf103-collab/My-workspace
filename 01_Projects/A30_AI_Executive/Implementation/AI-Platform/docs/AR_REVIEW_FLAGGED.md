# AR_REVIEW first pass: 594 strings -> 26 proposed changes (2026-12-04, B2)

## Applied 2026-12-05 — branch muse/arabic-review (Muse, Task 1)
All 26 proposals applied as proposed, except: sfStep1, sfStep2 and sfStep3 were already live with the proposed wording (no code change). 23 translations.ts lines changed. Tanwin in the affected strings uses the tanwin-then-alef form (ًا): فورًا, أبدًا, أصلًا. The 27 flagged-but-correct rows were left unchanged. See muse-arabic-review-handoff.md. Lead to verify (git apply --check, tsc/vitest) before merging. Nothing merged to main by Muse.

Method: all 594 rows in AR_REVIEW.md checked mechanically (Arabic-Indic digits, ASCII
punctuation inside Arabic, placeholder parity with the English, double spaces,
untranslated rows) plus tone checks (MSA markers in a Levantine-tone app, mixed tone in
one string, future-tense سي where the rest of the file uses رح). 53 rows flagged; 27 of
them are correct as-is (listed at the bottom with why). What remains for the owner: the 26
rows below, ordered by most-seen screens first. Approve the proposal or write your own
wording; row numbers match AR_REVIEW.md.

Tone targets used: Levantine (مش، رح، هلق، بدك)، Western digits, placeholders untouched.

## Notifications & global chrome (most seen)

| Row | Key | Current | Issue | Proposed |
|---|---|---|---|---|
| 41 | notifBellUnread | الإشعارات ({n} غير مقروءة) | MSA غير | الإشعارات ({n} مش مقروءة) |
| 470 | unreadLabel | رسائل غير مقروءة | MSA غير | رسائل مش مقروءة |
| 471 | unreadMessages | رسائل غير مقروءة | MSA غير | رسائل مش مقروءة |
| 516 | unreadNotifSr | إشعار غير مقروء. | MSA غير | إشعار مش مقروء. |

## Tasks

| Row | Key | Current | Issue | Proposed |
|---|---|---|---|---|
| 433 | confirmCancelTaskMsg | متأكد من إلغاء هذه المهمة؟ لا يمكن التراجع عن الإلغاء. | MSA هذه / لا يمكن | متأكد من إلغاء هالمهمة؟ ما في تراجع عن الإلغاء. |

## Approvals

| Row | Key | Current | Issue | Proposed |
|---|---|---|---|---|
| 443 | approvalBulkConfirmMsg | سيتم تطبيق قرارك على كل الطلبات المحددة. هل تريد المتابعة؟ | MSA سيتم / هل تريد | قرارك رح ينطبّق على كل الطلبات المحددة. بدك تكمل؟ |

## Devices

| Row | Key | Current | Issue | Proposed |
|---|---|---|---|---|
| 103 | deviceCommandApproveMsg | إرسال هذا الأمر إلى الجهاز؟ سيتم تنفيذه على الهاتف. | MSA سيتم | نبعت هالأمر للجهاز؟ رح ينفّذ على الهاتف. |
| 104 | deviceCommandRejectMsg | رفض هذا الأمر؟ لن يصل إلى الجهاز أبدًا. | MSA لن + أبدًا tanwin | ترفض هالأمر؟ ما رح يوصل للجهاز أبدًا. |
| 112 | confirmRevokeDeviceMsg | سيتوقف هذا الجهاز عن استلام الأوامر فورا. هل تريد المتابعة؟ | MSA سيتوقف / هل تريد، فورا tanwin | هالجهاز رح يتوقف عن استلام الأوامر فورًا. بدك تكمل؟ |

## Integrations

| Row | Key | Current | Issue | Proposed |
|---|---|---|---|---|
| 202 | confirmDisconnectIntegrationMsg | هل أنت متأكد من قطع هذا التكامل؟ سيتوقف عن العمل فورًا. | MSA سيتوقف، فورًا tanwin | متأكد من قطع هالتكامل؟ رح يتوقف عن الشغل فورًا. |

## Profile & subscriber

| Row | Key | Current | Issue | Proposed |
|---|---|---|---|---|
| 213 | notifPrefsHint | اختر أنواع الإشعارات التي تريد استلامها. | MSA التي تريد استلامها | اختار أنواع الإشعارات اللي بدك توصلك. |
| 247 | subProfileMfaOff | التحقق بخطوتين غير مفعّل | MSA غير | التحقق بخطوتين مش مفعّل |
| 258 | subExportHonestScope | يُجمَّع التصدير في المتصفح من البيانات التي يمكنك الاطلاع عليها أصلًا؛ لا توجد حاليًا عملية تصدير خلفية منفصلة. | heavy MSA (يُجمَّع / أصلًا / حاليًا) | التصدير بينجم بمتصفحك من بيانات بتشوفها أصلًا؛ لسا ما في تصدير منفصل من السيرفر. |

## Invites (admin)

| Row | Key | Current | Issue | Proposed |
|---|---|---|---|---|
| 42 | emptyInvites | ما في دعوات حاليًا. | mixed tone (ما في + حاليًا) | ما في دعوات هلق. |
| 384 | confirmRevokeInviteMsg | هل أنت متأكد من إلغاء رمز الدعوة هذا؟ لن يتمكن أحد من استخدامه بعد الآن. | MSA لن يتمكن / بعد الآن | متأكد من إلغاء رمز الدعوة؟ ما حدا رح يقدر يستعمله بعد هلق. |

## Attachments

| Row | Key | Current | Issue | Proposed |
|---|---|---|---|---|
| 503 | attachmentUnsupported | هذا النوع من الملفات غير مدعوم | MSA هذا / غير | هالنوع من الملفات مش مدعوم |

## Skill foundry

| Row | Key | Current | Issue | Proposed |
|---|---|---|---|---|
| 454 | sfDroppedTools | أُزيلت أدوات غير مسموحة: {tools} | MSA أُزيلت / غير | انشالت أدوات مش مسموحة: {tools} |
| 527 | sfStep1 | ١. صف المهارة | Arabic-Indic digit | 1. صف المهارة |
| 528 | sfStep2 | ٢. راجع ملف التعريف (manifest) | Arabic-Indic digit | 2. راجع ملف التعريف (manifest) |
| 529 | sfStep3 | ٣. تشغيل تجريبي واختبار ونشر | Arabic-Indic digit | 3. تشغيل تجريبي واختبار ونشر |
| 545 | sfTested | نجح الاختبار. يمكنك النشر الآن. | MSA يمكنك / الآن | نجح الاختبار. فيك تنشر هلق. |
| 547 | sfRolledBack | تمت استعادة الإصدار {from}. وهو الآن فعّال كإصدار {n}. | MSA تمت / الآن | رجّعنا الإصدار {from}. وهو هلق الفعّال كإصدار {n}. |
| 549 | sfPlanOk | سيعمل | MSA س-future | رح يشتغل |
| 553 | sfAdapterOff | تشغيل المهارات معطّل على هذا الخادم، لذا سيُرفض التشغيل الفعلي حاليًا. | MSA سيُرفض / حاليًا | تشغيل المهارات معطّل عهالسيرفر، فالتشغيل الفعلي رح ينرفض هلق. |
| 555 | sfStepUnknown | أداة غير معروفة | MSA غير | أداة مش معروفة |
| 558 | sfEgressDenied | الوصول إلى {host} غير مدرج في قائمة الوصول الشبكي المسموح. | MSA غير مدرج | الوصول لـ{host} مش موجود بقائمة الشبكة المسموحة. |

## Flagged but correct as-is (27 rows, no action)

Latin tokens that should stay Latin on purpose:
- MITRE (proper noun): 283, 284, 315, 316, 379, 380
- Keyboard keys Enter / Shift+Enter: 477
- File/format names: Markdown 483; TXT, MD, CSV, PDF, DOCX 514; JSON 577; key names
  permissions / allowed_tools / {items} placeholders 578-581, 582, 584-591 (sfErr* family)
- Environment names production/staging: 135
- URL parameter ?qa={mode}: 65
- Action-name example auth.login: 348
- {status} placeholder: 341

## Notes for whoever applies the edits

- sfStep1-3: the digit fix also has an RTL display angle - "1." at the start of an RTL
  line renders on the right; that is what the EN layout does too, so no markup change.
- If the owner rejects the Levantine direction on any row, keep the current MSA: it is
  grammatically fine, just inconsistent with the app's voice.

## Review notes (2026-12-05)

Checked 2026-12-05 by Muse (branch `muse/ar-review-status`, task 33, batch 4) against the
`ar` block of `apps/web/src/i18n/translations.ts` at base commit 68c3855; `arCopy.test.ts`
read first. Table rows above left as written; corrections to the header's claims are
recorded here, not by rewriting the header.

### The 26 proposals, verified against live ar

- 21 applied exactly as proposed: notifBellUnread, unreadLabel, unreadMessages,
  unreadNotifSr, confirmCancelTaskMsg, approvalBulkConfirmMsg, deviceCommandApproveMsg,
  notifPrefsHint, subProfileMfaOff, emptyInvites, confirmRevokeInviteMsg,
  attachmentUnsupported, sfDroppedTools, sfStep1, sfStep3, sfTested, sfRolledBack,
  sfPlanOk, sfAdapterOff, sfStepUnknown, sfEgressDenied.
- 4 applied with the tanwin form corrected to tanwin-then-alef (ًا), as the header's own
  tanwin sentence already says — the Proposed column still prints the old اً form:
  deviceCommandRejectMsg (أبداً → أبدًا), confirmRevokeDeviceMsg (فوراً → فورًا),
  confirmDisconnectIntegrationMsg (فوراً → فورًا), subExportHonestScope (أصلاً → أصلًا).
- 1 not applied as proposed: sfStep2 — the proposal printed "2. راجع ملف التعريف (manifest)"
  but live is "2. راجع ملف التعريف" with no "(manifest)"; arCopy.test.ts forbids Latin in
  sfStep2. The header's "sfStep1, sfStep2 and sfStep3 were already live with the proposed
  wording" is therefore not accurate for sfStep2 (sfStep1 and sfStep3 do match the proposal
  exactly). AR_REVIEW.md row 528 already records the live wording without "(manifest)".

### The 27 flagged-but-correct rows, verified against live ar

- 25 still match live exactly — left unchanged, as the header says.
- 2 have since changed, so "left unchanged" no longer holds for them:
  - Row 341 incidentMarkAs: wording changed from "وضع كـ {status}" to "تعيين كـ {status}"
    (consistency pass, asserted by arCopy.test.ts); the {status} placeholder itself is
    unchanged, which was the flagged item.
  - Row 586 sfErrDOCKER_SOCKET: changed from "لا يمكن تفعيل الوصول إلى Docker socket."
    to "لا يمكن تفعيل الوصول إلى مقبس Docker." (Task 1, muse/arabic-review;
    arCopy.test.ts allows only the Docker brand in Latin here). The flagged Latin word
    "socket" is gone.

Counts check out: 26 proposal rows, 27 flagged-but-correct rows, 53 flagged rows total,
594 strings — all consistent with AR_REVIEW.md.

### Second pass (2026-12-05) — Muse, task 183, batch 7, branch `muse/p3-ar-review-flagged`

Checked 2026-12-05 by Muse against the live file at base commit 3211453d; the
live `ar` block of `apps/web/src/i18n/translations.ts` at the same HEAD was read
for the two unsure sentences below. No table rows rewritten: both unsure
sentences are live UI strings, so they are listed here, not changed. Register
kept as written (Levantine stays Levantine, MSA stays MSA).

Confirmed still good, no change:
- Western digits in every Proposed cell (sfStep1-3: "1." / "2." / "3.").
  Arabic-Indic digits survive only in the Current column of rows 527-529, where
  they document the old live wording — correct as a historical record.
- Tanwin is the tanwin-then-alef form (ًا) in every Proposed cell and in the
  header's own examples (فورًا, أبدًا, أصلًا). The old اً form no longer appears
  in any table cell.
- The other 24 Proposed strings read naturally for a Syrian reader (مش، رح،
  هلق، بدك، عهالسيرفر، انشالت) and keep the Levantine register.
- The task-33 note on sfStep2 still holds: live is "2. راجع ملف التعريف" with
  no "(manifest)".

Unsure sentences — listed, not rewritten (both are live in translations.ts):
- Row 258, subExportHonestScope: "التصدير بينجم بمتصفحك من بيانات بتشوفها
  أصلًا؛ لسا ما في تصدير منفصل من السيرفر." — "بينجم" does not read as natural
  Syrian; the Levantine passive of "يجمع" would be "بينجمع". Likely a dropped
  ع, but that is a guess — owner/lead to confirm before any edit.
- Row 547, sfRolledBack: "رجّعنا الإصدار {from}. وهو هلق الفعّال كإصدار {n}."
  — "وهو هلق الفعّال كإصدار {n}" reads stiff; "وهو هلق الإصدار الفعّال" would
  read more smoothly, but reordering a live string is a judgement call —
  owner/lead to decide.

Stale note from the task-33 pass (recorded here, that note not rewritten):
- Task 33 recorded that "the Proposed column still prints the old اً form" for
  deviceCommandRejectMsg, confirmRevokeDeviceMsg, confirmDisconnectIntegrationMsg
  and subExportHonestScope. At this HEAD all four Proposed cells print the
  correct ًا form (verified code point by code point: tanwin U+064B then alef
  U+0627). The old اً form survives only as a quotation inside the task-33 note
  itself. The lead evidently corrected the four cells when applying/merging; the
  live strings match the corrected form.
